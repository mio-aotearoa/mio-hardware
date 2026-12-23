#!/usr/bin/env python3
"""Route the one-side card board with a 0.1 mm grid maze router.

The card is soldered on one face, but all four copper layers are free to use.
This script reads `o2-co2-card.kicad_pcb`, connects every net with tracks and
through vias, and writes the segments and vias back into the board. It is a
tool, not a source of truth: run it once, then check and hand-tune in the GUI.

State of the work: the first runs connect most signal nets, but GND, +3V3 and a
few two-pad nets are still open, and the result still shows clearance and
shorting errors. Do not write its output into the board until that is fixed.
Use `--dry-run` to get the connection report only.

It needs numpy, which the system python here does not have:

    P=/nix/store/52b535nkd0vn9vvm5vvibb4q7hz9rz0n-python3-3.13.11-env/bin/python3.13
    PYTHONPATH=/nix/store/74lsy15mvdbsnn40jjr9w95y17mm8b0v-python3.13-numpy-2.3.5/lib/python3.13/site-packages \
        "$P" route_board.py --dry-run

    python3 route_board.py            # route and rewrite the board
    python3 route_board.py --dry-run  # route and report, leave the file alone

Rules it keeps:

* 0.1524 mm tracks, 0.6/0.3 mm vias, 0.1 mm clearance, 0.1 mm to the edge.
* A cell is usable for net N only when the nearest foreign copper on that
  layer is no closer than the clearance allows, so the router never relies on
  DRC to find a short.
* Diagonals may not cut a corner, and a via needs room on every layer.
"""

import argparse
import heapq
import math
import os
import sys
import uuid

import numpy as np

STEP = 0.1
TRACK_W = 0.1524
VIA_D = 0.6
VIA_DRILL = 0.3
CLEARANCE = 0.2  # the board's default net class clearance
EDGE_CLEARANCE = 0.1
VIA_COST = 12.0  # in grid steps of 0.1 mm

LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
LAYER_ID = {name: i for i, name in enumerate(LAYERS)}

TRACK_MARGIN = CLEARANCE + TRACK_W / 2  # track centre to foreign copper
VIA_MARGIN = CLEARANCE + VIA_D / 2  # via centre to foreign copper


# --- very small s-expression reader -------------------------------------


def tokenize(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in " \t\r\n":
            i += 1
        elif c in "()":
            yield c
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while j < n:
                if text[j] == "\\" and j + 1 < n:
                    buf.append(text[j + 1])
                    j += 2
                elif text[j] == '"':
                    break
                else:
                    buf.append(text[j])
                    j += 1
            yield ("str", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()"':
                j += 1
            yield ("atom", text[i:j])
            i = j


def parse(text):
    stack = [[]]
    for tok in tokenize(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(tok[1])
    return stack[0][0]


def find_all(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def value(node, key, idx=1, default=None):
    n = find(node, key)
    if n is None or len(n) <= idx:
        return default
    return n[idx]


# --- board model --------------------------------------------------------


class Pad:
    def __init__(self, ref, num, shape, x, y, w, h, rot, net, layers):
        self.ref = ref
        self.num = num
        self.shape = shape
        self.x, self.y = x, y
        self.w, self.h = w, h
        self.rot = rot
        self.net = net
        self.layers = layers

    def distance(self, xs, ys):
        """Distance from grid points to this pad's copper (0 inside)."""
        dx = xs - self.x
        dy = ys - self.y
        ca, sa = math.cos(self.rot), math.sin(self.rot)
        px = dx * ca + dy * sa
        py = -dx * sa + dy * ca
        if self.shape == "circle":
            return _hang(np.hypot(px, py) - self.w / 2)
        ex = _hang(np.abs(px) - self.w / 2)
        ey = _hang(np.abs(py) - self.h / 2)
        return np.hypot(ex, ey)

    def bbox(self, margin):
        r = math.hypot(self.w, self.h) / 2 + margin
        return (self.x - r, self.y - r, self.x + r, self.y + r)


class Segment:
    def __init__(self, x0, y0, x1, y1, layer, net):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.layer = layer
        self.net = net

    def distance(self, xs, ys):
        dx, dy = self.x1 - self.x0, self.y1 - self.y0
        ll = dx * dx + dy * dy
        if ll == 0:
            return np.hypot(xs - self.x0, ys - self.y0)
        t = ((xs - self.x0) * dx + (ys - self.y0) * dy) / ll
        t = np.clip(t, 0.0, 1.0)
        return np.hypot(xs - (self.x0 + t * dx), ys - (self.y0 + t * dy))

    def bbox(self, margin):
        return (
            min(self.x0, self.x1) - margin,
            min(self.y0, self.y1) - margin,
            max(self.x0, self.x1) + margin,
            max(self.y0, self.y1) + margin,
        )


class Via:
    def __init__(self, x, y, net):
        self.x, self.y, self.net = x, y, net

    def distance(self, xs, ys):
        return _hang(np.hypot(xs - self.x, ys - self.y) - VIA_D / 2)

    def bbox(self, margin):
        r = VIA_D / 2 + margin
        return (self.x - r, self.y - r, self.x + r, self.y + r)


def _hang(v):
    """Clip an array to its positive part."""
    return np.maximum(v, 0.0)


def _even_odd(poly, xs, ys):
    """Ray-cast point-in-polygon for a flat list of (x, y)."""
    inside = np.zeros(xs.shape, dtype=bool)
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        if y1 == y2:
            continue
        cond = (ys > min(y1, y2)) & (ys <= max(y1, y2))
        xt = x1 + (ys - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cond & (xs < xt)
    return inside


# --- the router ---------------------------------------------------------


class Router:
    def __init__(self, pads, edges, poly_parts):
        self.pads = pads
        self.edges = edges
        self.poly_parts = poly_parts
        xs = [p.x for p in pads] + [e[0] for e in edges] + [e[2] for e in edges]
        ys = [p.y for p in pads] + [e[1] for e in edges] + [e[3] for e in edges]
        margin = 1.0
        self.ox = (math.floor((min(xs) - margin) / STEP)) * STEP
        self.oy = (math.floor((min(ys) - margin) / STEP)) * STEP
        self.nx = int(math.ceil((max(xs) + margin - self.ox) / STEP)) + 1
        self.ny = int(math.ceil((max(ys) + margin - self.oy) / STEP)) + 1
        self.nxy = self.nx * self.ny
        self.total = self.nxy * len(LAYERS)
        self.near = np.zeros((len(LAYERS), self.ny, self.nx), dtype=np.int16)
        self.near_via = np.zeros_like(self.near)
        self.vias = []
        self.segments = []
        self._border()
        self._add_edges()
        self._add_pads()

    # -- grid helpers --

    def _slice(self, bbox, margin):
        i0 = max(0, int(math.floor((bbox[0] - self.ox) / STEP)) - 1)
        i1 = min(self.nx - 1, int(math.ceil((bbox[2] - self.ox) / STEP)) + 1)
        j0 = max(0, int(math.floor((bbox[1] - self.oy) / STEP)) - 1)
        j1 = min(self.ny - 1, int(math.ceil((bbox[3] - self.oy) / STEP)) + 1)
        if i0 > i1 or j0 > j1:
            return None
        xs = self.ox + np.arange(i0, i1 + 1) * STEP
        ys = self.oy + np.arange(j0, j1 + 1) * STEP
        return (slice(j0, j1 + 1), slice(i0, i1 + 1)), np.meshgrid(xs, ys)

    def _mark(self, arr, layers, dist, sl, grid, margin, net):
        mask = dist <= margin + 1e-9
        if not mask.any():
            return
        for layer in layers:
            sub = arr[layer][sl]
            sub[mask & (sub == 0)] = net
            sub[mask & (sub != net)] = -1

    def _border(self):
        self.near[:, 0, :] = -1
        self.near[:, -1, :] = -1
        self.near[:, :, 0] = -1
        self.near[:, :, -1] = -1
        self.near_via[:, 0, :] = -1
        self.near_via[:, -1, :] = -1
        self.near_via[:, :, 0] = -1
        self.near_via[:, :, -1] = -1

    def _add_edges(self):
        for x0, y0, x1, y1 in self.edges:
            seg = Segment(x0, y0, x1, y1, 0, -1)
            gm = self._slice(seg.bbox(VIA_D), VIA_D)
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = seg.distance(xs, ys)
            self._mark(self.near, range(len(LAYERS)), d, sl, xs, TRACK_MARGIN + EDGE_CLEARANCE - CLEARANCE, -1)
            self._mark(self.near_via, range(len(LAYERS)), d, sl, xs, VIA_MARGIN + EDGE_CLEARANCE - CLEARANCE, -1)

    def _add_pads(self):
        for pad in self.pads:
            layers = pad.layers
            net = pad.net_id
            gm = self._slice(pad.bbox(VIA_MARGIN), VIA_MARGIN)
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = pad.distance(xs, ys)
            self._mark(self.near, layers, d, sl, xs, TRACK_MARGIN, net)
            self._mark(self.near_via, layers, d, sl, xs, VIA_MARGIN, net)

    # -- routing --

    def free_mask(self, net):
        return (self.near == 0) | (self.near == net)

    def pad_cells(self, pad, free):
        """Grid cells inside this pad's copper that are free for its net."""
        gm = self._slice(pad.bbox(0.0), 0.0)
        if gm is None:
            return []
        sl, (xs, ys) = gm
        inside = pad.distance(xs, ys) <= 1e-9
        out = []
        for layer in pad.layers:
            f = free[layer][sl] & inside
            js, is_ = np.nonzero(f)
            for j, i in zip(js, is_):
                out.append(layer * self.nxy + (sl[0].start + j) * self.nx + (sl[1].start + i))
        if out:
            return out
        # Smaller than the grid: take the nearest free cell to the pad centre.
        ci = int(round((pad.x - self.ox) / STEP))
        cj = int(round((pad.y - self.oy) / STEP))
        best = None
        for layer in pad.layers:
            for dj in range(-3, 4):
                for di in range(-3, 4):
                    i, j = ci + di, cj + dj
                    if not (0 <= i < self.nx and 0 <= j < self.ny):
                        continue
                    if not free[layer][j, i]:
                        continue
                    d = di * di + dj * dj
                    if best is None or d < best[0]:
                        best = (d, layer * self.nxy + j * self.nx + i)
        return [] if best is None else [best[1]]

    def search(self, net, starts, targets, via_cost=VIA_COST):
        free = self.free_mask(net)
        flat_free = free.reshape(-1)
        flat_via = ((self.near_via == 0) | (self.near_via == net)).reshape(-1)
        nxy, nx = self.nxy, self.nx
        tset = set(targets)
        ti = [(t % nxy) % nx for t in targets]
        tj = [(t % nxy) // nx for t in targets]
        tlayer = [t // nxy for t in targets]

        def heur(node):
            i = (node % nxy) % nx
            j = (node % nxy) // nx
            best = 1e9
            for a, b, _l in zip(ti, tj, tlayer):
                dx = abs(i - a)
                dy = abs(j - b)
                h = max(dx, dy) + 0.4142 * min(dx, dy)
                if h < best:
                    best = h
            return best

        g = np.full(self.total, np.inf, dtype=np.float64)
        parent = np.full(self.total, -1, dtype=np.int32)
        heap = []
        for s in starts:
            if not flat_free[s]:
                continue
            g[s] = 0.0
            parent[s] = -2
            heapq.heappush(heap, (heur(s), 0.0, s))
        if not heap:
            return None
        steps = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                 (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142))
        pushed = 0
        while heap:
            _f, cost, node = heapq.heappop(heap)
            if cost > g[node] + 1e-9:
                continue
            if node in tset:
                return self._trace(parent, node, starts)
            layer = node // nxy
            rem = node % nxy
            j = rem // nx
            i = rem % nx
            base = layer * nxy
            for di, dj, c in steps:
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= self.nx or nj >= self.ny:
                    continue
                n = base + nj * nx + ni
                if not flat_free[n]:
                    continue
                if di and dj:
                    if not flat_free[base + j * nx + ni] or not flat_free[base + nj * nx + i]:
                        continue
                nc = cost + c
                if nc + 1e-9 < g[n]:
                    g[n] = nc
                    parent[n] = node
                    heapq.heappush(heap, (nc + heur(n), nc, n))
                    pushed += 1
                    if pushed > 4000000:
                        return None
            if via_cost and flat_via[node]:
                ok = True
                col = rem
                for other in range(len(LAYERS)):
                    if other == layer:
                        continue
                    n = other * nxy + col
                    if not flat_via[n] or not flat_free[n]:
                        ok = False
                        break
                if ok:
                    for other in range(len(LAYERS)):
                        if other == layer:
                            continue
                        n = other * nxy + col
                        nc = cost + via_cost
                        if nc + 1e-9 < g[n]:
                            g[n] = nc
                            parent[n] = node
                            heapq.heappush(heap, (nc + heur(n), nc, n))
                            pushed += 1
        return None

    def _trace(self, parent, node, starts):
        path = [node]
        start_set = set(starts)
        while node not in start_set:
            node = int(parent[node])
            if node < 0:
                break
            path.append(node)
        path.reverse()
        return path

    def nodes_to_shapes(self, path, net):
        """Turn a node path into segments and vias."""
        out_seg, out_via = [], []
        if not path:
            return out_seg, out_via
        nx, nxy = self.nx, self.nxy

        def coords(n):
            layer = n // nxy
            rem = n % nxy
            return layer, self.ox + (rem % nx) * STEP, self.oy + (rem // nx) * STEP

        run = [coords(path[0])]
        for n in path[1:]:
            c = coords(n)
            prev = run[-1]
            if c[0] != prev[0] or (round(c[1], 4) == round(prev[1], 4) and round(c[2], 4) == round(prev[2], 4)):
                if c[0] != prev[0]:
                    out_via.append(Via(prev[1], prev[2], net))
                self._flush(run, net, out_seg)
                run = [c]
            else:
                run.append(c)
        self._flush(run, net, out_seg)
        return out_seg, out_via

    def _flush(self, run, net, out):
        if len(run) < 2:
            return
        layer = run[0][0]
        # Drop collinear mid points.
        pts = [run[0]]
        for k in range(1, len(run) - 1):
            a, b, c = run[k - 1][1:], run[k][1:], run[k + 1][1:]
            d1 = (round(b[0] - a[0], 4), round(b[1] - a[1], 4))
            d2 = (round(c[0] - b[0], 4), round(c[1] - b[1], 4))
            if d1 != d2:
                pts.append(run[k])
        pts.append(run[-1])
        # Merge into the longest collinear runs.
        start = pts[0]
        for k in range(1, len(pts)):
            step = (round(pts[k][1] - pts[k - 1][1], 4), round(pts[k][2] - pts[k - 1][2], 4))
            nxt = pts[k + 1] if k + 1 < len(pts) else None
            if nxt is None or (round(nxt[1] - pts[k][1], 4), round(nxt[2] - pts[k][2], 4)) != step:
                out.append(Segment(start[1], start[2], pts[k][1], pts[k][2], layer, net))
                start = pts[k]

    def commit(self, shapes_seg, shapes_via, net):
        for seg in shapes_seg:
            self.segments.append(seg)
            gm = self._slice(seg.bbox(VIA_MARGIN + VIA_D), 0.0)
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = seg.distance(xs, ys)
            self._mark(self.near, [seg.layer], d, sl, xs, TRACK_MARGIN, net)
            self._mark(self.near_via, [seg.layer], d, sl, xs, VIA_MARGIN + TRACK_W / 2, net)
        for via in shapes_via:
            self.vias.append(via)
            gm = self._slice(via.bbox(VIA_D), 0.0)
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = via.distance(xs, ys)
            self._mark(self.near, range(len(LAYERS)), d, sl, xs, VIA_MARGIN, net)
            self._mark(self.near_via, range(len(LAYERS)), d, sl, xs, VIA_MARGIN + VIA_D / 2, net)

    def route_net(self, net, net_pads, via_cost=VIA_COST):
        free = self.free_mask(net)
        groups = []
        for pad in net_pads:
            cells = self.pad_cells(pad, free)
            if cells:
                groups.append(cells)
        if len(groups) < 2:
            return 0, len(groups)
        joined = list(groups[0])
        pending = groups[1:]
        done = 0
        while pending:
            free = self.free_mask(net)
            joined = [c for c in joined if free.reshape(-1)[c]] or joined
            # nearest pending group by pad centre distance
            best = None
            for idx, cells in enumerate(pending):
                d = min(abs(c % self.nxy % self.nx - j % self.nxy % self.nx)
                        + abs(c % self.nxy // self.nx - j % self.nxy // self.nx)
                        for c in joined for j in cells[:1])
                if best is None or d < best[0]:
                    best = (d, idx)
            _d, idx = best
            targets = [c for c in pending[idx] if free.reshape(-1)[c]]
            if not targets:
                targets = pending[idx]
            path = self.search(net, joined, targets, via_cost=via_cost)
            if path is None:
                return done, len(groups)
            segs, vias = self.nodes_to_shapes(path, net)
            self.commit(segs, vias, net)
            joined.extend(path)
            pending.pop(idx)
            done += 1
        return done, len(groups)


def collect(board):
    pads = []
    for fp in find_all(board, "footprint"):
        fx = float(value(fp, "at", 1))
        fy = float(value(fp, "at", 2))
        frot = float(value(fp, "at", 3, 0) or 0)
        ref = None
        for prop in find_all(fp, "property"):
            if prop[1] == "Reference":
                ref = prop[2]
        for pad in find_all(fp, "pad"):
            layers_txt = value(pad, "layers", 1, "")
            copper = [LAYER_ID[n] for n in LAYERS if n in layers_txt.split()]
            if not copper:
                continue
            at = find(pad, "at")
            px, py = float(at[1]), float(at[2])
            prot = float(at[3]) if len(at) > 3 else 0.0
            a = math.radians(frot)
            x = fx + px * math.cos(a) - py * math.sin(a)
            y = fy + px * math.sin(a) + py * math.cos(a)
            size = find(pad, "size")
            w, h = float(size[1]), float(size[2])
            pads.append(Pad(ref=ref, num=pad[1], shape=pad[3], x=x, y=y, w=w, h=h,
                            rot=math.radians(frot + prot), net=value(pad, "net", 1, None),
                            layers=copper))
    edges = []
    for key in ("gr_line", "gr_arc"):
        for g in find_all(board, key):
            if value(g, "layer", 1) != "Edge.Cuts":
                continue
            if key == "gr_line":
                s, e = find(g, "start"), find(g, "end")
                edges.append((float(s[1]), float(s[2]), float(e[1]), float(e[2])))
            else:
                s, m, e = find(g, "start"), find(g, "mid"), find(g, "end")
                pts = arc_points([float(s[1]), float(s[2])], [float(m[1]), float(m[2])],
                                 [float(e[1]), float(e[2])])
                for k in range(len(pts) - 1):
                    edges.append((pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]))
    return pads, edges


def arc_points(s, m, e, n=16):
    """Sample the arc through s, m, e."""
    ax, ay = s
    bx, by = m
    cx, cy = e
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return [s, e]
    ux = ((ax ** 2 + ay ** 2) * (by - cy) + (bx ** 2 + by ** 2) * (cy - ay) + (cx ** 2 + cy ** 2) * (ay - by)) / d
    uy = ((ax ** 2 + ay ** 2) * (cx - bx) + (bx ** 2 + by ** 2) * (ax - cx) + (cx ** 2 + cy ** 2) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0 = math.atan2(ay - uy, ax - ux)
    a1 = math.atan2(by - uy, bx - ux)
    a2 = math.atan2(cy - uy, cx - ux)

    def norm(t):
        while t < 0:
            t += 2 * math.pi
        while t >= 2 * math.pi:
            t -= 2 * math.pi
        return t

    def sweep(start, end, mid):
        total = norm(end - start)
        if norm(mid - start) > total:
            total -= 2 * math.pi
        return total

    ang = sweep(a0, a2, a1)
    return [(ux + r * math.cos(a0 + ang * k / n), uy + r * math.sin(a0 + ang * k / n)) for k in range(n + 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board", nargs="?", default="o2-co2-card.kicad_pcb")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", default="build/routing.txt")
    args = ap.parse_args()

    text = open(args.board).read()
    board = parse(text)
    pads, edges = collect(board)

    nets = {}
    for pad in pads:
        if pad.net:
            nets.setdefault(pad.net, []).append(pad)
    net_ids = {name: i + 1 for i, name in enumerate(sorted(nets))}
    for pad in pads:
        pad.net_id = net_ids[pad.net] if pad.net else -1

    router = Router(pads, edges, None)
    order = sorted(nets, key=lambda n: (len(nets[n]), n))
    todo = [n for n in order if n != "GND"] + [n for n in order if n == "GND"]
    failed = []
    lines = []
    for name in todo:
        if len(nets[name]) < 2:
            continue
        joined, groups = router.route_net(net_ids[name], nets[name])
        lines.append(f"{name:12s} {joined}/{groups - 1} connections")
        print(lines[-1], flush=True)
        if joined < groups - 1:
            failed.append(name)

    lines.append(f"segments: {len(router.segments)}  vias: {len(router.vias)}")
    lines.append(f"unrouted nets: {', '.join(failed) if failed else 'none'}")
    print(lines[-1])
    report = "\n".join(lines) + "\n"
    if args.report:
        os.makedirs(os.path.dirname(args.report), exist_ok=True)
        open(args.report, "w").write(report)
    if args.dry_run:
        return 0 if not failed else 1

    out = text
    decl = "".join(f'\t(net {i} "{name}")\n' for name, i in sorted(net_ids.items(), key=lambda kv: kv[1]))
    out = out.replace("\t(footprint", decl + "\t(footprint", 1)
    for name, i in sorted(net_ids.items(), key=lambda kv: kv[1]):
        out = out.replace(f'(net "{name}")', f'(net {i} "{name}")')

    chunk = []
    for seg in router.segments:
        chunk.append(
            "\t(segment\n"
            f"\t\t(start {seg.x0:.4f} {seg.y0:.4f})\n"
            f"\t\t(end {seg.x1:.4f} {seg.y1:.4f})\n"
            f"\t\t(width {TRACK_W})\n"
            f'\t\t(layer "{LAYERS[seg.layer]}")\n'
            f"\t\t(net {seg.net})\n"
            f'\t\t(uuid "{uuid.uuid4()}")\n'
            "\t)\n"
        )
    for via in router.vias:
        chunk.append(
            "\t(via\n"
            f"\t\t(at {via.x:.4f} {via.y:.4f})\n"
            f"\t\t(size {VIA_D})\n"
            f"\t\t(drill {VIA_DRILL})\n"
            '\t\t(layers "F.Cu" "B.Cu")\n'
            f"\t\t(net {via.net})\n"
            f'\t\t(uuid "{uuid.uuid4()}")\n'
            "\t)\n"
        )
    body = out.rstrip()
    assert body.endswith(")")
    body = body[:-1] + "".join(chunk) + ")\n"
    open(args.board, "w").write(body)
    print(f"wrote {len(router.segments)} segments and {len(router.vias)} vias")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
