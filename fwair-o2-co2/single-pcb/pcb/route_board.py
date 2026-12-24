#!/usr/bin/env python3
"""Route the one-side 4-layer O2/CO2 card PCB cleanly with pcbnew + A* on a 0.05 mm grid.

Stackup:
- F.Cu:   components, short signal routes, GND pour (keepout under SHT40 & STCC4)
- In1.Cu: solid GND reference plane (keepout under SHT40 & STCC4, zero signal tracks)
- In2.Cu: primary signal & power routing layer (right next to In1.Cu GND plane)
- B.Cu:   secondary routing, test pads TP1-TP10, P1 bottom pads, GND pour

Run with KiCad 10's pcbnew and numpy on PYTHONPATH:
    PYTHONPATH=/nix/store/.../site-packages:/nix/store/...-numpy.../site-packages \
        python3 fwair-o2-co2/pcb/route_board.py
"""

from __future__ import annotations

import argparse
import glob
import heapq
import math
import sys
from pathlib import Path

_pyver = f"python{sys.version_info.major}.{sys.version_info.minor}"
for pattern in (
    f"/nix/store/*kicad-base-10.*/lib/{_pyver}/site-packages",
    f"/nix/store/*{_pyver}-numpy*/lib/{_pyver}/site-packages",
):
    for p in sorted(glob.glob(pattern)):
        if p not in sys.path:
            sys.path.append(p)

import pcbnew
import numpy as np

STEP = 0.05          # 0.05 mm grid -> cleanly escapes 0.40 mm QFN & 0.50 mm USB-C
SIG_W = 0.15         # >= 0.127 mm outer, >= 0.09 mm inner
PWR_W = 0.22         # wider power tracks
VIA_D = 0.40         # 0.10 mm annular ring (>= 0.075 mm .kicad_dru)
VIA_DRILL = 0.20     # >= 0.20 mm .kicad_dru

# Clearances (all strictly >= o2-co2-card.kicad_dru & JLCPCB 4-layer minimums)
CLR_TRK = 0.135      # track-to-foreign-copper (min 0.10 mm outer / 0.09 mm inner)
CLR_VIA = 0.18       # via-pad-to-foreign-copper (and via-drill-to-foreign-drill >= 0.20 mm -> cc >= 0.40 mm)
CLR_EDGE = 0.24      # copper-to-Edge.Cuts (min 0.20 mm)
CLR_NPTH = 0.30      # copper-to-NPTH hole edge (min 0.20 mm)

ROUTE_LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LAYER_NAMES = ["F.Cu", "In2.Cu", "B.Cu"]
LAYER_IDX = {l: i for i, l in enumerate(ROUTE_LAYERS)}
VIA_COST = 18.0      # in 0.05 mm grid steps

POWER_NETS = {"VBUS", "+3V3", "+1V1", "SENSOR_VCC", "VREG_LX"}

# SHT40 at (130.0, 150.2) - datasheet forbids copper under body on all layers except pad stubs
SHT40_AT = (130.0, 150.2)
SHT40_POLY = [
    (0.75, -0.55), (0.45, -0.55), (0.45, -0.25), (0.75, -0.25), (0.75, 0.25),
    (0.45, 0.25), (0.45, 0.55), (0.75, 0.55), (0.75, 0.75), (-0.75, 0.75),
    (-0.75, 0.55), (-0.45, 0.55), (-0.45, 0.25), (-0.75, 0.25), (-0.75, -0.25),
    (-0.45, -0.25), (-0.45, -0.55), (-0.75, -0.55), (-0.75, -0.75), (0.75, -0.75),
]
# STCC4 at (130.0, 154.1) at 0 deg -> 3.0 (X) x 4.0 (Y) mm
STCC4_AT = (130.0, 154.1)

_POLY_KEEP = []


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def vec(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x), mm(y))


def _pos(v):
    return np.maximum(v, 0.0)


class PadRec:
    def __init__(self, ref, num, x, y, w, h, rot_rad, shape, drill, is_plated, net_name, net_id, layers):
        self.ref = ref
        self.num = num
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.rot = rot_rad
        self.shape = shape  # "circle" or "rect"
        self.drill = drill
        self.is_plated = is_plated
        self.net_name = net_name
        self.net_id = net_id
        self.layers = layers  # list of indices into ROUTE_LAYERS

    def dist(self, xs, ys):
        dx = xs - self.x
        dy = ys - self.y
        ca, sa = math.cos(self.rot), math.sin(self.rot)
        px = dx * ca + dy * sa
        py = -dx * sa + dy * ca
        if self.shape == "circle":
            return _pos(np.hypot(px, py) - self.w / 2.0)
        ex = _pos(np.abs(px) - self.w / 2.0)
        ey = _pos(np.abs(py) - self.h / 2.0)
        return np.hypot(ex, ey)

    def bbox(self, margin):
        r = math.hypot(self.w, self.h) / 2.0 + margin
        return (self.x - r, self.y - r, self.x + r, self.y + r)


def seg_dist(x0, y0, x1, y1, xs, ys):
    dx, dy = x1 - x0, y1 - y0
    ll = dx * dx + dy * dy
    if ll < 1e-12:
        return np.hypot(xs - x0, ys - y0)
    t = np.clip(((xs - x0) * dx + (ys - y0) * dy) / ll, 0.0, 1.0)
    return np.hypot(xs - (x0 + t * dx), ys - (y0 + t * dy))


def sample_edge_cuts(board):
    segs = []
    for d in board.GetDrawings():
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        sh = d.GetShape()
        if sh == pcbnew.SHAPE_T_SEGMENT:
            s, e = d.GetStart(), d.GetEnd()
            segs.append((pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)))
        elif sh == pcbnew.SHAPE_T_ARC:
            poly = pcbnew.SHAPE_POLY_SET()
            d.TransformShapeToPolygon(poly, pcbnew.Edge_Cuts, 0, pcbnew.FromMM(0.01), pcbnew.ERROR_INSIDE)
            if poly.OutlineCount() > 0:
                ol = poly.Outline(0)
                pts = [(pcbnew.ToMM(ol.CPoint(i).x), pcbnew.ToMM(ol.CPoint(i).y)) for i in range(ol.PointCount())]
                for i in range(len(pts) - 1):
                    segs.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))
            else:
                s, e = d.GetStart(), d.GetEnd()
                segs.append((pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)))
    return segs


def collect_board_items(board):
    net_names = set()
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname():
                net_names.add(p.GetNetname())
    net_ids = {name: i + 1 for i, name in enumerate(sorted(net_names))}

    pads = []
    npth_holes = []
    pth_holes = []

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            pos = p.GetPosition()
            x, y = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
            sz = p.GetSize()
            w, h = pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y)
            rot = math.radians(p.GetOrientationDegrees())
            sh = "circle" if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE else "rect"
            drill = pcbnew.ToMM(p.GetDrillSize().x)
            attr = p.GetAttribute()
            is_plated = attr != pcbnew.PAD_ATTRIB_NPTH
            net_name = p.GetNetname() or ""
            net_id = net_ids.get(net_name, -1)

            if not is_plated and drill > 0:
                npth_holes.append((x, y, drill))
                continue

            lset = p.GetLayerSet()
            layers = [LAYER_IDX[l] for l in ROUTE_LAYERS if lset.Contains(l)]
            if not layers:
                continue
            if drill > 0 and is_plated:
                pth_holes.append((x, y, drill, net_id))
            pads.append(PadRec(ref, p.GetNumber(), x, y, w, h, rot, sh, drill, is_plated, net_name, net_id, layers))

    edges = sample_edge_cuts(board)
    return pads, edges, npth_holes, pth_holes, net_ids


class GridRouter:
    def __init__(self, pads, edges, npth_holes, pth_holes, net_ids):
        self.pads = pads
        self.edges = edges
        self.npth_holes = npth_holes
        self.pth_holes = pth_holes
        self.net_ids = net_ids

        # Board bounding box: X 126.5..153.5, Y 126.5..157.5
        self.ox = 126.5
        self.oy = 126.5
        self.nx = int(round((153.5 - self.ox) / STEP)) + 1
        self.ny = int(round((157.5 - self.oy) / STEP)) + 1
        self.nxy = self.nx * self.ny
        self.nl = len(ROUTE_LAYERS)
        self.total = self.nl * self.nxy

        # Occupancy maps per layer: 0=free, net_id=owned by net_id, -1=blocked for all
        self.occ_sig = np.zeros((self.nl, self.ny, self.nx), dtype=np.int16)
        self.occ_pwr = np.zeros((self.nl, self.ny, self.nx), dtype=np.int16)
        self.occ_via = np.zeros((self.nl, self.ny, self.nx), dtype=np.int16)

        self.segments = []  # (x0, y0, x1, y1, w, layer_idx, net_name)
        self.vias = []      # (x, y, net_name)

        self._init_static()

    def _slice(self, bbox):
        i0 = max(0, int(math.floor((bbox[0] - self.ox) / STEP)) - 1)
        i1 = min(self.nx - 1, int(math.ceil((bbox[2] - self.ox) / STEP)) + 1)
        j0 = max(0, int(math.floor((bbox[1] - self.oy) / STEP)) - 1)
        j1 = min(self.ny - 1, int(math.ceil((bbox[3] - self.oy) / STEP)) + 1)
        if i0 > i1 or j0 > j1:
            return None
        xs = self.ox + np.arange(i0, i1 + 1) * STEP
        ys = self.oy + np.arange(j0, j1 + 1) * STEP
        return (slice(j0, j1 + 1), slice(i0, i1 + 1)), np.meshgrid(xs, ys)

    def _mark(self, arr, layers, dist, sl, margin, net_id):
        mask = dist <= margin + 1e-9
        if not mask.any():
            return
        for l in layers:
            sub = arr[l][sl]
            if net_id == -1:
                sub[mask] = -1
            else:
                sub[mask & (sub == 0)] = net_id
                sub[mask & (sub != net_id)] = -1

    def _init_static(self):
        # Border
        for arr in (self.occ_sig, self.occ_pwr, self.occ_via):
            arr[:, 0, :] = -1
            arr[:, -1, :] = -1
            arr[:, :, 0] = -1
            arr[:, :, -1] = -1

        # Outside board polygon & slots (use coarse check + exact edge clearance)
        # First block outside overall rectangle and inside USB-C notch & slots
        xs_all = self.ox + np.arange(self.nx) * STEP
        ys_all = self.oy + np.arange(self.ny) * STEP
        X, Y = np.meshgrid(xs_all, ys_all)

        # Outside main 26x30 board
        outside = (X < 127.0) | (X > 153.0) | (Y < 127.0) | (Y > 157.0)
        # Top-left / top-right corner steps (X<128 or X>152 for Y<130.5)
        outside |= ((X < 128.0) | (X > 152.0)) & (Y < 130.5)
        # USB-C notch (X in 135.55..144.45, Y < 133.36, minus tongue X in 136.775..143.225 Y >= 132.36)
        in_notch = (X > 135.55) & (X < 144.45) & (Y < 133.36)
        on_tongue = (X >= 136.775) & (X <= 143.225) & (Y >= 132.36)
        outside |= in_notch & (~on_tongue)
        # Horizontal thermal-relief slots isolating the sensor island from the MCU
        slot1 = (X >= 128.2) & (X <= 135.8) & (Y >= 144.0) & (Y <= 145.0)
        slot2 = (X >= 144.2) & (X <= 151.8) & (Y >= 144.0) & (Y <= 145.0)
        outside |= slot1 | slot2

        for arr in (self.occ_sig, self.occ_pwr, self.occ_via):
            arr[:, outside] = -1

        # Exact Edge.Cuts clearance
        for x0, y0, x1, y1 in self.edges:
            m = CLR_EDGE + VIA_D / 2.0 + 0.1
            bbox = (min(x0, x1) - m, min(y0, y1) - m, max(x0, x1) + m, max(y0, y1) + m)
            gm = self._slice(bbox)
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = seg_dist(x0, y0, x1, y1, xs, ys)
            self._mark(self.occ_sig, range(self.nl), d, sl, CLR_EDGE + SIG_W / 2.0, -1)
            self._mark(self.occ_pwr, range(self.nl), d, sl, CLR_EDGE + PWR_W / 2.0, -1)
            self._mark(self.occ_via, range(self.nl), d, sl, CLR_EDGE + VIA_D / 2.0, -1)

        # NPTH mounting holes (H1, H2)
        for hx, hy, drill in self.npth_holes:
            r = drill / 2.0
            m = r + CLR_NPTH + VIA_D / 2.0 + 0.1
            gm = self._slice((hx - m, hy - m, hx + m, hy + m))
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = _pos(np.hypot(xs - hx, ys - hy) - r)
            self._mark(self.occ_sig, range(self.nl), d, sl, CLR_NPTH + SIG_W / 2.0, -1)
            self._mark(self.occ_pwr, range(self.nl), d, sl, CLR_NPTH + PWR_W / 2.0, -1)
            self._mark(self.occ_via, range(self.nl), d, sl, max(CLR_NPTH + VIA_D / 2.0, 0.48 + VIA_DRILL / 2.0), -1)

        # SHT40 body keepout: exact SHT40_POLY polygon on F.Cu, full body on In2.Cu & B.Cu
        sx, sy = SHT40_AT
        for occ_arr, hw in ((self.occ_sig, SIG_W / 2.0 + 0.03), (self.occ_pwr, PWR_W / 2.0 + 0.04)):
            sht_core = (np.abs(X - sx) <= 0.45 + hw) & (np.abs(Y - sy) <= 0.75 + hw)
            sht_mid  = (np.abs(X - sx) <= 0.75 + hw) & (np.abs(Y - sy) <= 0.25 + hw)
            sht_top  = (np.abs(X - sx) <= 0.75 + hw) & (np.abs(Y - sy) >= 0.55 - hw) & (np.abs(Y - sy) <= 0.75 + hw)
            for l in range(self.nl):
                occ_arr[l][sht_core | sht_mid | sht_top] = -1
                if l != 0:
                    sht_full = (np.abs(X - sx) <= 0.75 + hw + 0.04) & (np.abs(Y - sy) <= 0.75 + hw + 0.04)
                    occ_arr[l][sht_full] = -1
        sht_via = (np.abs(X - sx) <= 0.75 + VIA_D / 2.0 + 0.08) & (np.abs(Y - sy) <= 0.75 + VIA_D / 2.0 + 0.08)
        for l in range(self.nl):
            self.occ_via[l][sht_via] = -1

        # Block vias inside STCC4's no-pour zone (3.0 x 4.0 mm) so GND vias never land in the In1.Cu cutout
        stx, sty = STCC4_AT
        stc_via = (np.abs(X - stx) <= 1.50 + VIA_D / 2.0 + 0.08) & (np.abs(Y - sty) <= 2.00 + VIA_D / 2.0 + 0.08)
        for l in range(self.nl):
            self.occ_via[l][stc_via] = -1

        # Block vias and foreign tracks on JP1's copper bridge (NetTie-2_SMD_Pad0.5mm at 132.40, 143.10)
        jp1_via = (np.abs(X - 132.40) <= 0.90 + VIA_D / 2.0) & (np.abs(Y - 143.10) <= 0.35 + VIA_D / 2.0)
        self.occ_via[:, jp1_via] = -1
        jp1_trk = (np.abs(X - 132.40) <= 0.65 + SIG_W / 2.0) & (np.abs(Y - 143.10) <= 0.35 + SIG_W / 2.0)
        self.occ_sig[0][jp1_trk] = -1
        self.occ_pwr[0][jp1_trk] = -1

        # Pads
        for pad in self.pads:
            m = max(CLR_VIA + VIA_D / 2.0, CLR_TRK + PWR_W / 2.0) + 0.1
            gm = self._slice(pad.bbox(m))
            if gm is None:
                continue
            sl, (xs, ys) = gm
            d = pad.dist(xs, ys)
            # Foreign clearance for tracks and vias
            # On U1 (0.4 mm pitch), P1 (0.5 mm pitch), U4, U5, J1 (1.27 mm pitch), use tighter pad clearance
            pad_clr = 0.108 if pad.ref in ("U1", "P1", "U4", "U5", "J1") else CLR_TRK
            self._mark(self.occ_sig, pad.layers, d, sl, pad_clr + SIG_W / 2.0, pad.net_id)
            self._mark(self.occ_pwr, pad.layers, d, sl, pad_clr + PWR_W / 2.0, pad.net_id)
            # Vias cannot land on foreign pads; also avoid via-in-pad on same net unless thermal pad
            if pad.drill > 0 and pad.is_plated:
                # PTH pad hole clearance: via drill to PTH hole >= 0.45 mm (diff net), >= 0.254 mm (same net)
                hd = _pos(np.hypot(xs - pad.x, ys - pad.y) - pad.drill / 2.0)
                self._mark(self.occ_via, range(self.nl), hd, sl, 0.48 + VIA_DRILL / 2.0, -1)
                self._mark(self.occ_sig, range(self.nl), hd, sl, 0.32 + SIG_W / 2.0, pad.net_id)
                self._mark(self.occ_pwr, range(self.nl), hd, sl, 0.32 + PWR_W / 2.0, pad.net_id)
            else:
                self._mark(self.occ_via, pad.layers, d, sl, CLR_VIA + VIA_D / 2.0, pad.net_id)
                # Keep vias slightly off SMD pads (no via-in-pad!)
                self._mark(self.occ_via, pad.layers, d, sl, VIA_D / 2.0 + 0.02, -1)

    def _to_grid(self, x, y):
        return int(round((x - self.ox) / STEP)), int(round((y - self.oy) / STEP))

    def _from_grid(self, i, j):
        return self.ox + i * STEP, self.oy + j * STEP

    def fanout_fine_pitch(self):
        """Reserve clean straight-out escape stubs on U4 (SHT40) and U1 (RP2354A QFN-60).

        Returns dict {(ref, num): (ex, ey)} of stub tip coordinates so route_net & GND
        stitching start from the clean uncongested tip rather than inside the package.
        """
        tips = {}
        # U4 (SHT40 at 140.0, 147.4): exit strictly horizontally out of the keepout notches!
        for pad in self.pads:
            if pad.ref == "U4" and pad.net_name:
                dx = -0.45 if pad.x < SHT40_AT[0] else +0.45
                ex, ey = pad.x + dx, pad.y
                self.commit_segment(pad.x, pad.y, ex, ey, SIG_W, 0, pad.net_name, pad.net_id)
                tips[(pad.ref, pad.num)] = (ex, ey)
            elif pad.ref == "U1" and pad.net_name and pad.num.isdigit():
                n = int(pad.num)
                # U1 QFN pads are 0.875 mm long (half-length 0.4375 mm).
                # East pins (38,39,40,44,45) and north pin 49 escape INWARD into the 1.30 mm ring
                # between the QFN pads and thermal pad 61, dropping clean staggered 0.40/0.20 mm vias to In2.Cu!
                inward_vias = {
                    45: (150.65, 131.25),
                    44: (151.00, 131.85),
                    40: (151.00, 132.55),
                    39: (151.00, 133.28),
                    38: (151.00, 134.10),
                    49: (150.00, 131.33),
                    53: (148.40, 131.33),
                    54: (148.40, 131.33),
                    25: (149.40, 136.02),
                    23: (148.60, 136.02),
                }
                if n in inward_vias:
                    vx, vy = inward_vias[n]
                    if n in (49, 53, 54):
                        self.commit_segment(pad.x, pad.y, pad.x, 130.80, SIG_W, 0, pad.net_name, pad.net_id)
                        self.commit_segment(pad.x, 130.80, vx, vy, SIG_W, 0, pad.net_name, pad.net_id)
                    elif n == 45:
                        # Straight horizontal west at Y=130.88 (well above U1.44 at Y=131.28), then south to via!
                        self.commit_segment(pad.x, pad.y, vx, pad.y, SIG_W, 0, pad.net_name, pad.net_id)
                        self.commit_segment(vx, pad.y, vx, vy, SIG_W, 0, pad.net_name, pad.net_id)
                    elif n in (25, 23) or abs(vy - pad.y) < 0.05:
                        self.commit_segment(pad.x, pad.y, vx, vy, SIG_W, 0, pad.net_name, pad.net_id)
                    else:
                        # Pull inward to X=151.35 (0.175 mm clear of unused east QFN pads at X=151.60),
                        # vertical jog to vy, then straight west to via at X=151.00 (zero crossings!).
                        self.commit_segment(pad.x, pad.y, 151.35, pad.y, SIG_W, 0, pad.net_name, pad.net_id)
                        self.commit_segment(151.35, pad.y, 151.35, vy, SIG_W, 0, pad.net_name, pad.net_id)
                        self.commit_segment(151.35, vy, vx, vy, SIG_W, 0, pad.net_name, pad.net_id)
                    self.commit_via(vx, vy, pad.net_name, pad.net_id)
                    # Through-hole via is reachable on BOTH In2.Cu (1) and B.Cu (2)!
                    tips[(pad.ref, pad.num)] = (vx, vy, (1, 2))
                    continue
                if 1 <= n <= 15:      # West side (only pins 1, 6, 11 connected -> plenty of room)
                    continue
                elif 16 <= n <= 30:   # South side -> staggered south escape well past 0.44 mm pad tip
                    dy = 0.65 if (n % 2 == 1) else 0.95
                    ex, ey = pad.x, pad.y + dy
                elif 46 <= n <= 60:   # North side -> 0.58 mm north (clears 0.44 mm pad tip AND clears L1 by >0.3 mm)
                    ex, ey = pad.x, pad.y - 0.58
                else:
                    continue
                self.commit_segment(pad.x, pad.y, ex, ey, SIG_W, 0, pad.net_name, pad.net_id)
                tips[(pad.ref, pad.num)] = (ex, ey, 0)

        # Pre-connect the Y=141.60 +3V3 decoupling capacitor row (C12..C1) along a clean horizontal bus at Y=140.80
        v33_id = self.net_ids["+3V3"]
        row_pads = sorted(
            [p for p in self.pads if p.net_name == "+3V3" and abs(p.y - 141.60) < 0.05],
            key=lambda p: p.x,
        )
        if len(row_pads) >= 2:
            bus_y = 140.80
            for p in row_pads:
                self.commit_segment(p.x, p.y, p.x, bus_y, PWR_W, 0, "+3V3", v33_id)
            self.commit_segment(row_pads[0].x, bus_y, row_pads[-1].x, bus_y, PWR_W, 0, "+3V3", v33_id)

        # Pre-connect the Y=139.95 SENSOR_VCC row (R10, R11, C23, C24) along a clean horizontal bus at Y=139.25
        svcc_id = self.net_ids["SENSOR_VCC"]
        s_pads = sorted(
            [p for p in self.pads if p.net_name == "SENSOR_VCC" and abs(p.y - 139.95) < 0.05],
            key=lambda p: p.x,
        )
        if len(s_pads) >= 2:
            bus_y = 139.25
            for p in s_pads:
                self.commit_segment(p.x, p.y, p.x, bus_y, PWR_W, 0, "SENSOR_VCC", svcc_id)
            self.commit_segment(s_pads[0].x, bus_y, s_pads[-1].x, bus_y, PWR_W, 0, "SENSOR_VCC", svcc_id)

        # Pre-escape J1.5 (O2_WE_CELL) cleanly south through the 0.62 mm gap between Pad 3 & Pad 5
        # and drop a via cleanly at (138.73, 146.80) so it never gets boxed in by Pad 3 / Pad 7 / Hole S.
        we_id = self.net_ids.get("O2_WE_CELL")
        if we_id is not None:
            for pad in self.pads:
                if pad.ref == "J1" and pad.num == "5":
                    self.commit_segment(pad.x, pad.y, pad.x - 0.25, pad.y + 0.54, SIG_W, 0, "O2_WE_CELL", we_id)
                    self.commit_segment(pad.x - 0.25, pad.y + 0.54, pad.x - 0.65, pad.y + 0.94, SIG_W, 0, "O2_WE_CELL", we_id)
                    self.commit_segment(pad.x - 0.65, pad.y + 0.94, pad.x - 0.65, pad.y + 1.44, SIG_W, 0, "O2_WE_CELL", we_id)
                    self.commit_segment(pad.x - 0.65, pad.y + 1.44, pad.x - 1.27, pad.y + 1.89, SIG_W, 0, "O2_WE_CELL", we_id)
                    vx, vy = pad.x - 1.27, pad.y + 1.89
                    self.commit_via(vx, vy, "O2_WE_CELL", we_id)
                    tips[("J1", "5")] = (vx, vy, (1, 2))
                    break

        # Pre-escape R10.2 (CO2_SDA) and R11.2 (CO2_SCL) between the Y=139.25 SENSOR_VCC
        # and Y=140.80 +3V3 F.Cu buses so neither pull-up ever boxes the other in.
        for ref, net_name, vx in (
            ("R10", "CO2_SDA", 143.20),
            ("R11", "CO2_SCL", 145.60),
        ):
            nid = self.net_ids.get(net_name)
            if nid is None:
                continue
            for pad in self.pads:
                if pad.ref == ref and pad.num == "2":
                    vy = 140.10
                    self.commit_segment(pad.x, pad.y, vx, vy, SIG_W, 0, net_name, nid)
                    self.commit_via(vx, vy, net_name, nid)
                    tips[(ref, "2")] = (vx, vy, (1, 2))
                    break

        # Pre-stitch tight GND pads before routing so they never get boxed in
        gnd_id = self.net_ids["GND"]
        pre_gnd = {
            ("C2", "2"):  (140.08, 142.30),
            ("C4", "2"):  (144.88, 142.45),
            ("C11", "2"): (147.28, 142.30),
            ("C13", "2"): (132.88, 142.30),
            ("C23", "2"): (147.80, 139.95),
            ("C24", "2"): (150.40, 140.10),
            ("R13", "2"): (148.35, 155.85),
            ("U1", "47"): (151.00, 129.55),
        }
        for pad in self.pads:
            if (pad.ref, pad.num) in pre_gnd:
                vx, vy = pre_gnd[(pad.ref, pad.num)]
                self.commit_segment(pad.x, pad.y, vx, vy, SIG_W, 0, "GND", gnd_id)
                self.commit_via(vx, vy, "GND", gnd_id)
                tips[(pad.ref, pad.num)] = (vx, vy, (1, 2))

        self.fanout_tips = tips
        return tips

    def _pad_entry_nodes(self, pad, occ):
        """Return grid nodes at the fanout tip (if any) or inside/at the pad boundary."""
        tip = getattr(self, "fanout_tips", {}).get((pad.ref, pad.num))
        if tip is not None:
            tx, ty = tip[0], tip[1]
            t_layers = tip[2] if len(tip) > 2 else (0,)
            if isinstance(t_layers, int):
                t_layers = (t_layers,)
            ti, tj = self._to_grid(tx, ty)
            out = []
            for tl in t_layers:
                for dj in (-1, 0, 1):
                    for di in (-1, 0, 1):
                        ni, nj = ti + di, tj + dj
                        if 0 <= ni < self.nx and 0 <= nj < self.ny:
                            v = occ[tl, nj, ni]
                            if v == 0 or v == pad.net_id:
                                out.append(tl * self.nxy + nj * self.nx + ni)
            if out:
                return out
        gm = self._slice(pad.bbox(0.05))
        if gm is None:
            return []
        sl, (xs, ys) = gm
        inside = pad.dist(xs, ys) <= 0.03
        out = []
        for l in pad.layers:
            free = ((occ[l][sl] == 0) | (occ[l][sl] == pad.net_id)) & inside
            js, is_ = np.nonzero(free)
            for j, i in zip(js, is_):
                out.append(l * self.nxy + (sl[0].start + int(j)) * self.nx + (sl[1].start + int(i)))
        if out:
            return out
        # Fallback: nearest free cell within 0.25 mm of pad center
        ci, cj = self._to_grid(pad.x, pad.y)
        best = None
        for l in pad.layers:
            for dj in range(-5, 6):
                for di in range(-5, 6):
                    ni, nj = ci + di, cj + dj
                    if 0 <= ni < self.nx and 0 <= nj < self.ny:
                        v = occ[l, nj, ni]
                        if v == 0 or v == pad.net_id:
                            d = di * di + dj * dj
                            if best is None or d < best[0]:
                                best = (d, l * self.nxy + nj * self.nx + ni)
        return [] if best is None else [best[1]]

    def commit_segment(self, x0, y0, x1, y1, w, layer_idx, net_name, net_id):
        if math.hypot(x1 - x0, y1 - y0) < 1e-4:
            return
        self.segments.append((x0, y0, x1, y1, w, layer_idx, net_name))
        m = w / 2.0 + max(CLR_VIA + VIA_D / 2.0, CLR_TRK + PWR_W / 2.0) + 0.1
        bbox = (min(x0, x1) - m, min(y0, y1) - m, max(x0, x1) + m, max(y0, y1) + m)
        gm = self._slice(bbox)
        if gm is None:
            return
        sl, (xs, ys) = gm
        d = seg_dist(x0, y0, x1, y1, xs, ys)
        clr = 0.115 if layer_idx == 1 else CLR_TRK  # In2.Cu inner layer allows tighter spacing
        self._mark(self.occ_sig, [layer_idx], d, sl, w / 2.0 + clr + SIG_W / 2.0, net_id)
        self._mark(self.occ_pwr, [layer_idx], d, sl, w / 2.0 + clr + PWR_W / 2.0, net_id)
        # Foreign via drill-to-track >= 0.20 mm -> via center to track edge >= 0.20 + 0.10 = 0.30 mm;
        # foreign via pad-to-track >= 0.135 mm -> via center to track edge >= 0.20 + 0.135 = 0.335 mm
        self._mark(self.occ_via, [layer_idx], d, sl, w / 2.0 + max(0.34, VIA_D / 2.0 + clr), net_id)

    def commit_via(self, x, y, net_name, net_id):
        # Guard against duplicate/overlapping vias
        for ex, ey, _ in self.vias:
            if math.hypot(ex - x, ey - y) < 0.46:
                return
        self.vias.append((x, y, net_name))
        m = VIA_D / 2.0 + max(CLR_VIA + VIA_D / 2.0, 0.35) + 0.1
        gm = self._slice((x - m, y - m, x + m, y + m))
        if gm is None:
            return
        sl, (xs, ys) = gm
        d_ctr = np.hypot(xs - x, ys - y)
        self._mark(self.occ_sig, range(self.nl), d_ctr, sl, VIA_D / 2.0 + CLR_TRK + SIG_W / 2.0, net_id)
        self._mark(self.occ_pwr, range(self.nl), d_ctr, sl, VIA_D / 2.0 + CLR_TRK + PWR_W / 2.0, net_id)
        # Keep ALL future vias (including same-net) >= 0.60 mm center-to-center (hole-to-hole >= 0.40 mm)
        self._mark(self.occ_via, range(self.nl), d_ctr, sl, 0.60, -1)

    def search(self, net_id, starts, targets, is_pwr=False):
        occ = self.occ_pwr if is_pwr else self.occ_sig
        free = ((occ == 0) | (occ == net_id)).reshape(-1)
        via_ok = np.all((self.occ_via == 0) | (self.occ_via == net_id), axis=0).reshape(-1)
        nxy, nx = self.nxy, self.nx

        tset = set(targets)
        # Fast heuristic using bounding box of targets
        tis = [(t % nxy) % nx for t in targets]
        tjs = [(t % nxy) // nx for t in targets]
        ti_min, ti_max = min(tis), max(tis)
        tj_min, tj_max = min(tjs), max(tjs)

        g = np.full(self.total, np.inf, dtype=np.float32)
        parent = np.full(self.total, -1, dtype=np.int32)
        heap = []
        for s in starts:
            if not free[s]:
                continue
            g[s] = 0.0
            parent[s] = -2
            rem = s % nxy
            si, sj = rem % nx, rem // nx
            dx = 0 if ti_min <= si <= ti_max else min(abs(si - ti_min), abs(si - ti_max))
            dy = 0 if tj_min <= sj <= tj_max else min(abs(sj - tj_min), abs(sj - tj_max))
            h = max(dx, dy) + 0.4142 * min(dx, dy)
            heapq.heappush(heap, (h, 0.0, s))
        if not heap:
            return None

        # Prefer In2.Cu and B.Cu for longer runs so F.Cu stays uncongested around SMD pads
        layer_mult = (1.35, 1.0, 1.08)
        steps = (
            (1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
            (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142),
        )
        visited = 0
        while heap:
            _f, cost, node = heapq.heappop(heap)
            if cost > g[node] + 1e-4:
                continue
            if node in tset:
                path = [node]
                sset = set(starts)
                cur = node
                while cur not in sset:
                    cur = int(parent[cur])
                    if cur < 0:
                        break
                    path.append(cur)
                path.reverse()
                return path
            visited += 1
            if visited > 1500000:
                return None

            layer = node // nxy
            rem = node % nxy
            j = rem // nx
            i = rem % nx
            base = layer * nxy
            lm = layer_mult[layer]

            for di, dj, sc in steps:
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= nx or nj >= self.ny:
                    continue
                n = base + nj * nx + ni
                if not free[n]:
                    continue
                if di and dj:
                    if not (free[base + j * nx + ni] and free[base + nj * nx + i]):
                        continue
                nc = cost + sc * lm
                if nc + 1e-4 < g[n]:
                    g[n] = nc
                    parent[n] = node
                    dx = 0 if ti_min <= ni <= ti_max else min(abs(ni - ti_min), abs(ni - ti_max))
                    dy = 0 if tj_min <= nj <= tj_max else min(abs(nj - tj_min), abs(nj - tj_max))
                    h = (max(dx, dy) + 0.4142 * min(dx, dy)) * 1.05
                    heapq.heappush(heap, (nc + h, nc, n))

            if via_ok[rem]:
                for ol in range(self.nl):
                    if ol == layer:
                        continue
                    n = ol * nxy + rem
                    if not free[n]:
                        continue
                    nc = cost + VIA_COST
                    if nc + 1e-4 < g[n]:
                        g[n] = nc
                        parent[n] = node
                        dx = 0 if ti_min <= i <= ti_max else min(abs(i - ti_min), abs(i - ti_max))
                        dy = 0 if tj_min <= j <= tj_max else min(abs(j - tj_min), abs(j - tj_max))
                        h = (max(dx, dy) + 0.4142 * min(dx, dy)) * 1.05
                        heapq.heappush(heap, (nc + h, nc, n))
        return None

    def commit_path(self, path, net_name, net_id, w, start_pad=None, end_pad=None):
        nxy, nx = self.nxy, self.nx

        def coords(n):
            l = n // nxy
            rem = n % nxy
            return l, self.ox + (rem % nx) * STEP, self.oy + (rem // nx) * STEP

        # Snap start/end cleanly to fanout tip or exact pad center (use pad-size-aware radius so
        # larger pads like Y1 crystal or J1 always connect to exact pad center!)
        def anchor(pad):
            if pad is None:
                return None
            tip = getattr(self, "fanout_tips", {}).get((pad.ref, pad.num))
            if tip is not None:
                tl = tip[2] if len(tip) > 2 else (0,)
                return (tip[0], tip[1], (tl,) if isinstance(tl, int) else tl, 0.45)
            rad = max(0.55, math.hypot(pad.w, pad.h) / 2.0 + 0.30)
            return (pad.x, pad.y, pad.layers, rad)

        run = [coords(path[0])]
        sa = anchor(start_pad)
        if sa is not None and run[0][0] in sa[2]:
            if math.hypot(run[0][1] - sa[0], run[0][2] - sa[1]) <= sa[3]:
                self.commit_segment(sa[0], sa[1], run[0][1], run[0][2], SIG_W, run[0][0], net_name, net_id)

        def flush(pts_run):
            if len(pts_run) < 2:
                return
            l = pts_run[0][0]
            simp = [pts_run[0]]
            for k in range(1, len(pts_run) - 1):
                a, b, c = pts_run[k - 1], pts_run[k], pts_run[k + 1]
                d1 = (round(b[1] - a[1], 4), round(b[2] - a[2], 4))
                d2 = (round(c[1] - b[1], 4), round(c[2] - b[2], 4))
                if d1 != d2:
                    simp.append(b)
            simp.append(pts_run[-1])
            for k in range(len(simp) - 1):
                self.commit_segment(simp[k][1], simp[k][2], simp[k + 1][1], simp[k + 1][2], w, l, net_name, net_id)

        for n in path[1:]:
            c = coords(n)
            prev = run[-1]
            if c[0] != prev[0]:
                flush(run)
                self.commit_via(prev[1], prev[2], net_name, net_id)
                run = [c]
            else:
                run.append(c)
        flush(run)

        ea = anchor(end_pad)
        if ea is not None and run[-1][0] in ea[2]:
            if math.hypot(run[-1][1] - ea[0], run[-1][2] - ea[1]) <= ea[3]:
                self.commit_segment(run[-1][1], run[-1][2], ea[0], ea[1], SIG_W, run[-1][0], net_name, net_id)

    def route_net(self, net_name, net_pads):
        net_id = self.net_ids[net_name]
        is_pwr = net_name in POWER_NETS
        w = PWR_W if is_pwr else SIG_W
        occ = self.occ_pwr if is_pwr else self.occ_sig

        # Filter out duplicate pads at identical coordinates (e.g. U1 thermal vias)
        groups = []
        for pad in net_pads:
            nodes = self._pad_entry_nodes(pad, occ)
            if nodes:
                groups.append((pad, nodes))
            else:
                # Retry with SIG_W if PWR_W didn't fit inside fine-pitch pad (e.g. U1/P1)
                nodes = self._pad_entry_nodes(pad, self.occ_sig)
                if nodes:
                    groups.append((pad, nodes))
        if len(groups) < 2:
            return 0, len(net_pads) - 1

        joined_nodes = list(groups[0][1])
        joined_pads = [groups[0][0]]
        pending = groups[1:]
        done = 0
        total = len(groups) - 1

        deferred = []
        while pending:
            # Pick nearest pending pad to any joined pad
            best = None
            for idx, (ppad, pnodes) in enumerate(pending):
                d = min(math.hypot(ppad.x - jp.x, ppad.y - jp.y) for jp in joined_pads)
                if best is None or d < best[0]:
                    best = (d, idx)
            _, idx = best
            tpad, tnodes = pending.pop(idx)

            # Try preferred width, fall back to SIG_W for tight power pins
            path = self.search(net_id, joined_nodes, tnodes, is_pwr=is_pwr)
            used_w = w
            if path is None and is_pwr:
                path = self.search(net_id, joined_nodes, tnodes, is_pwr=False)
                used_w = SIG_W
            if path is None:
                deferred.append((tpad, tnodes))
                continue

            spad = None
            sx_n, sy_n = self._from_grid((path[0] % self.nxy) % self.nx, (path[0] % self.nxy) // self.nx)
            for jp in joined_pads:
                t = getattr(self, "fanout_tips", {}).get((jp.ref, jp.num))
                ax, ay = (t[0], t[1]) if t is not None else (jp.x, jp.y)
                rad = max(0.55, math.hypot(jp.w, jp.h) / 2.0 + 0.30)
                if math.hypot(ax - sx_n, ay - sy_n) <= rad:
                    spad = jp
                    break

            self.commit_path(path, net_name, net_id, used_w, start_pad=spad, end_pad=tpad)
            joined_nodes.extend(path)
            joined_nodes.extend(tnodes)
            joined_pads.append(tpad)
            done += 1

        # Second pass for any deferred pads now that more of the net tree is routed
        for tpad, tnodes in deferred:
            path = self.search(net_id, joined_nodes, tnodes, is_pwr=False)
            if path is None:
                print(f"  FAIL {net_name}: could not connect {tpad.ref}.{tpad.num} ({tpad.x:.2f},{tpad.y:.2f})")
                continue
            self.commit_path(path, net_name, net_id, SIG_W, start_pad=None, end_pad=tpad)
            joined_nodes.extend(path)
            joined_nodes.extend(tnodes)
            joined_pads.append(tpad)
            done += 1

        return done, total

    def stitch_gnd_pads(self, gnd_pads):
        """Connect every GND pad to a GND via into the In1.Cu plane (straight stub or short A*)."""
        net_id = self.net_ids["GND"]
        stitched = 0
        for pad in gnd_pads:
            if pad.ref == "U1" and pad.num == "61":
                continue
            if (pad.ref, pad.num) in (("C2", "2"), ("C4", "2"), ("C11", "2"), ("C13", "2"), ("C23", "2"), ("C24", "2"), ("R13", "2"), ("U1", "47")):
                stitched += 1
                continue
            t = getattr(self, "fanout_tips", {}).get((pad.ref, pad.num))
            ax, ay = (t[0], t[1]) if t is not None else (pad.x, pad.y)
            ci, cj = self._to_grid(ax, ay)
            l = pad.layers[0]
            best = None
            for rad in range(3, 30):
                for dj in range(-rad, rad + 1):
                    for di in (-rad, rad) if abs(dj) < rad else range(-rad, rad + 1):
                        ni, nj = ci + di, cj + dj
                        if not (0 <= ni < self.nx and 0 <= nj < self.ny):
                            continue
                        if not all(self.occ_via[ol, nj, ni] in (0, net_id) for ol in range(self.nl)):
                            continue
                        if self.occ_sig[l, nj, ni] not in (0, net_id):
                            continue
                        vx, vy = self._from_grid(ni, nj)
                        steps = max(2, int(math.hypot(di, dj) * 2))
                        ok = True
                        for s in range(1, steps + 1):
                            ti = int(round(ci + di * s / steps))
                            tj = int(round(cj + dj * s / steps))
                            if self.occ_sig[l, tj, ti] not in (0, net_id):
                                ok = False
                                break
                        if ok:
                            d = di * di + dj * dj
                            if best is None or d < best[0]:
                                best = (d, vx, vy)
                if best is not None:
                    break
            if best is not None:
                _, vx, vy = best
                self.commit_segment(ax, ay, vx, vy, SIG_W, l, "GND", net_id)
                self.commit_via(vx, vy, "GND", net_id)
                stitched += 1
            else:
                # Fallback: A* from pad to ANY valid GND via cell on ANY layer within 5 mm
                starts = self._pad_entry_nodes(pad, self.occ_sig)
                if not starts:
                    print(f"    GND unstitched (no entry): {pad.ref}.{pad.num} ({pad.x:.2f},{pad.y:.2f})")
                    continue
                targets = []
                for dj in range(-100, 101, 2):
                    for di in range(-100, 101, 2):
                        ni, nj = ci + di, cj + dj
                        if 0 <= ni < self.nx and 0 <= nj < self.ny:
                            if all(self.occ_via[ol, nj, ni] in (0, net_id) for ol in range(self.nl)) and self.occ_sig[l, nj, ni] in (0, net_id):
                                targets.append(l * self.nxy + nj * self.nx + ni)
                # Also allow routing to any ALREADY-placed GND via on any layer!
                for gx, gy, gnet in self.vias:
                    if gnet == "GND":
                        gi, gj = self._to_grid(gx, gy)
                        if 0 <= gi < self.nx and 0 <= gj < self.ny:
                            for ol in range(self.nl):
                                if self.occ_sig[ol, gj, gi] in (0, net_id):
                                    targets.append(ol * self.nxy + gj * self.nx + gi)
                if not targets:
                    print(f"    GND unstitched (no targets): {pad.ref}.{pad.num} ({pad.x:.2f},{pad.y:.2f})")
                    continue
                path = self.search(net_id, starts, targets, is_pwr=False)
                if path is not None:
                    self.commit_path(path, "GND", net_id, SIG_W, start_pad=pad, end_pad=None)
                    end_rem = path[-1] % self.nxy
                    vx, vy = self._from_grid(end_rem % self.nx, end_rem // self.nx)
                    if all(math.hypot(ex - vx, ey - vy) >= 0.55 for ex, ey, _ in self.vias):
                        self.commit_via(vx, vy, "GND", net_id)
                    stitched += 1
                else:
                    print(f"    GND unstitched (A* fail): {pad.ref}.{pad.num} ({pad.x:.2f},{pad.y:.2f})")
        # Also add distributed GND plane stitching vias across open board areas so every F.Cu/B.Cu
        # GND pour region stitches cleanly into the In1.Cu solid GND plane.
        for gx in np.arange(128.0, 152.2, 2.2):
            for gy in np.arange(128.0, 156.2, 2.2):
                ci, cj = self._to_grid(gx, gy)
                if not (0 <= ci < self.nx and 0 <= cj < self.ny):
                    continue
                if all(self.occ_via[ol, cj, ci] == 0 for ol in range(self.nl)) and all(self.occ_sig[ol, cj, ci] == 0 for ol in range(self.nl)):
                    if all(math.hypot(ex - gx, ey - gy) >= 1.6 for ex, ey, _ in self.vias):
                        self.commit_via(float(gx), float(gy), "GND", net_id)
        return stitched


def add_keepouts_and_gnd_pours(board):
    # Remove any old board-level zones first
    for z in list(board.Zones()):
        board.Delete(z)

    gnd = board.FindNet("GND")

    # 1. SHT40 inner + bottom keepout (F.Cu is already inside U4 footprint)
    z_sht = pcbnew.ZONE(board)
    z_sht.SetNet(gnd)
    z_sht.SetIsRuleArea(True)
    z_sht.SetDoNotAllowTracks(True)
    z_sht.SetDoNotAllowVias(True)
    z_sht.SetDoNotAllowZoneFills(True)
    z_sht.SetDoNotAllowPads(False)
    z_sht.SetDoNotAllowFootprints(False)
    ol = z_sht.Outline()
    ol.NewOutline()
    for dx, dy in SHT40_POLY:
        ol.Append(mm(SHT40_AT[0] + dx), mm(SHT40_AT[1] + dy))
    ls = pcbnew.LSET()
    for l in (pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        ls.AddLayer(l)
    z_sht.SetLayerSet(ls)
    z_sht.SetZoneName("SHT40 no copper inner")
    board.Add(z_sht)

    # 2. STCC4 no-pour keepout (0 deg -> 3.0 mm X by 4.0 mm Y)
    z_stc = pcbnew.ZONE(board)
    z_stc.SetNet(gnd)
    z_stc.SetIsRuleArea(True)
    z_stc.SetDoNotAllowZoneFills(True)
    z_stc.SetDoNotAllowTracks(False)
    z_stc.SetDoNotAllowVias(False)
    z_stc.SetDoNotAllowPads(False)
    z_stc.SetDoNotAllowFootprints(False)
    ol = z_stc.Outline()
    ol.NewOutline()
    for dx, dy in ((-1.5, -2.0), (1.5, -2.0), (1.5, 2.0), (-1.5, 2.0)):
        ol.Append(mm(STCC4_AT[0] + dx), mm(STCC4_AT[1] + dy))
    z_stc.SetLayerSet(pcbnew.LSET.AllCuMask())
    z_stc.SetZoneName("STCC4 no pour")
    board.Add(z_stc)

    # 3. GND pours on F.Cu, In1.Cu (solid reference plane), and B.Cu
    board_poly = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(board_poly, True)
    _POLY_KEEP.append(board_poly)

    for layer, clr, min_t in (
        (pcbnew.F_Cu, 0.18, 0.18),
        (pcbnew.In1_Cu, 0.18, 0.15),
        (pcbnew.B_Cu, 0.18, 0.18),
    ):
        z = pcbnew.ZONE(board)
        z.SetNet(gnd)
        z.SetLayer(layer)
        z.SetOutline(board_poly)
        z.SetLocalClearance(mm(clr))
        z.SetMinThickness(mm(min_t))
        z.SetThermalReliefGap(mm(0.18))
        z.SetThermalReliefSpokeWidth(mm(0.20))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName(f"GND pour {board.GetLayerName(layer)}")
        board.Add(z)

    # Set solid pour connection on P1 shield pads & GND-stitched 0402 pads (every GND pad already
    # has a dedicated GND via or is directly tied to the In1.Cu reference plane; avoids starved-thermal
    # false errors where dense routing blocks 1 of 4 spokes on tiny 0402 pads).
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            if ref == "P1" and p.GetNumber() == "SH":
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
            elif p.GetNetname() == "GND" and ref.startswith(("C", "R")):
                p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board", nargs="?", default=str(Path(__file__).with_name("o2-co2-card.kicad_pcb")))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    board = pcbnew.LoadBoard(args.board)

    # Clear existing tracks/vias before fresh route
    for t in list(board.GetTracks()):
        board.Delete(t)

    pads, edges, npth_holes, pth_holes, net_ids = collect_board_items(board)
    router = GridRouter(pads, edges, npth_holes, pth_holes, net_ids)
    router.fanout_fine_pitch()

    nets = {}
    for p in pads:
        if p.net_name:
            nets.setdefault(p.net_name, []).append(p)

    # Route critical short/sensitive nets first; route VBUS before B.Cu crosses P1,
    # and +1V1 / SWCLK before CO2 I2C walls off U1 south pads.
    priority = [
        "VREG_LX",
        "USB_DP_CONN", "USB_DM_CONN", "USB_DP", "USB_DM", "CC1", "VBUS",
        "XIN", "XTAL3", "XOUT",
        "SHT_SDA", "SHT_SCL",
        "O2_WE_CELL", "O2_WE", "O2_TIA_MID", "O2_TIA", "O2_RE", "O2_CE", "O2_VBIAS", "O2_VRE",
        "VREG_AVDD", "ADC_AVDD", "+1V1",
        "SWCLK", "CO2_SDA", "CO2_SCL", "O2_ADC",
        "nRST", "SWDIO", "BOOT", "BOOT_PAD",
        "SENSOR_VCC", "+3V3",
    ]
    todo = [n for n in priority if n in nets]
    for n in sorted(nets):
        if n != "GND" and n not in todo:
            todo.append(n)

    failed = []
    for name in todo:
        if len(nets[name]) < 2:
            continue
        done, total = router.route_net(name, nets[name])
        status = "OK" if done == total else f"INCOMPLETE ({done}/{total})"
        print(f"  {name:<14} {done:2d}/{total:<2d}  {status}", flush=True)
        if done < total:
            failed.append(name)

    stitched = router.stitch_gnd_pads(nets.get("GND", []))
    print(f"  GND stitched vias: {stitched}/{len(nets.get('GND', []))}", flush=True)
    print(f"Total segments: {len(router.segments)}, vias: {len(router.vias)}, failed: {failed or 'none'}")

    if args.dry_run:
        return 0 if not failed else 1

    # Write segments and vias into pcbnew board
    for x0, y0, x1, y1, w, l_idx, net_name in router.segments:
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(vec(x0, y0))
        tr.SetEnd(vec(x1, y1))
        tr.SetWidth(mm(w))
        tr.SetLayer(ROUTE_LAYERS[l_idx])
        tr.SetNet(board.FindNet(net_name))
        board.Add(tr)

    for vx, vy, net_name in router.vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(vec(vx, vy))
        v.SetWidth(mm(VIA_D))
        v.SetDrill(mm(VIA_DRILL))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(board.FindNet(net_name))
        board.Add(v)

    add_keepouts_and_gnd_pours(board)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(args.board, board)
    print(f"Wrote routed & zone-filled board to {args.board}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
