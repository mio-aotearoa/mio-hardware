#!/usr/bin/env python3
"""
Build a KiCad 10 .kicad_pcb for FrameTastic (Seeed variant) from the
published Gerbers, BOM, FlyingProbeTesting.json, and drill files.

Source data used:
- Board outline and notch: Gerber_BoardOutlineLayer.GKO
- Component centers and rotations: FlyingProbeTesting.json components
- Pad geometry, pad layers, and net names: FlyingProbeTesting.json pins
- Via and non-plated holes: Drill_PTH_Through_Via.DRL, Drill_NPTH_Through.DRL
- Via pad sizes: circular pad flashes in the top copper Gerber
- Tracks and copper-region outlines: D01 strokes on GTL/G1/G2/GBL (arcs flattened)
- Filled copper regions: G36/G37 regions on GTL/GBL, emitted as KiCad zones

Pins, vias, and tracks get a net when their geometric cluster has one known
pin net. Fill regions get a net from the pins inside them, then pass that net
to connected tracks and vias, iterating for islands that link through vias.

Origin: KiCad (0,0) = bottom-left of board outline.
"""

import json
import math
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GER = os.path.join(HERE, "gerbers")

sys.path.insert(0, HERE)
from parse_gerber import parse_gerber_file

# ---------------------------------------------------------------------------
# 1. Board outline from GKO
# ---------------------------------------------------------------------------
with open(os.path.join(GER, "Gerber_BoardOutlineLayer.GKO")) as f:
    gko = f.read()


def parse_gerber_edges(txt, d_code):
    marker = f"G54D{d_code}*"
    start = txt.find(marker)
    if start < 0:
        return []
    end = txt.find("G54D", start + len(marker))
    if end < 0:
        end = txt.find("M02", start)
    if end < 0:
        end = len(txt)

    edges = []
    current = None
    interpolation = "G01"
    for line in txt[start + len(marker):end].splitlines():
        line = line.strip()
        mode = re.search(r"G0([123])", line)
        if mode:
            interpolation = f"G0{mode.group(1)}"
        draw = re.search(r"D0([12])\*", line)
        if not draw:
            continue
        x_match = re.search(r"X(-?\d+)", line)
        y_match = re.search(r"Y(-?\d+)", line)
        if not (x_match and y_match):
            continue
        endpoint = (float(x_match.group(1)) / 100000.0, float(y_match.group(1)) / 100000.0)
        if draw.group(1) == "2":
            current = endpoint
            continue
        if current is None:
            current = endpoint
            continue

        if interpolation == "G01":
            edges.append((current, endpoint))
        else:
            i_match = re.search(r"I(-?\d+)", line)
            j_match = re.search(r"J(-?\d+)", line)
            center = (
                current[0] + (float(i_match.group(1)) / 100000.0 if i_match else 0.0),
                current[1] + (float(j_match.group(1)) / 100000.0 if j_match else 0.0),
            )
            start_angle = math.atan2(current[1] - center[1], current[0] - center[0])
            end_angle = math.atan2(endpoint[1] - center[1], endpoint[0] - center[0])
            sweep = end_angle - start_angle
            if interpolation == "G02":
                while sweep >= 0:
                    sweep -= 2 * math.pi
            else:
                while sweep <= 0:
                    sweep += 2 * math.pi
            radius = math.dist(current, center)
            steps = max(1, math.ceil(abs(math.degrees(sweep)) / 5.0))
            points = [
                (center[0] + radius * math.cos(start_angle + sweep * index / steps),
                 center[1] + radius * math.sin(start_angle + sweep * index / steps))
                for index in range(steps + 1)
            ]
            edges.extend(zip(points, points[1:]))
        current = endpoint
    return edges


outline_edges = [
    (start, end)
    for start, end in parse_gerber_edges(gko, "10")
    if not (
        144.6 <= start[0] <= 144.8
        and 144.6 <= end[0] <= 144.8
        and -128.8 <= start[1] <= -127.2
        and -128.8 <= end[1] <= -127.2
    )
]
outline_edges.extend(
    (start, end)
    for start, end in parse_gerber_edges(gko, "11")
    if all(
        135.3 <= point[0] <= 144.9 and -130.1 <= point[1] <= -127.0
        for point in (start, end)
    )
)
known_outline_points = []
normalized_outline_edges = []
for start, end in outline_edges:
    normalized_edge = []
    for point in (start, end):
        nearby = next(
            (known for known in known_outline_points if math.dist(point, known) <= 0.0015),
            None,
        )
        if nearby is None:
            nearby = point
            known_outline_points.append(point)
        normalized_edge.append(nearby)
    if normalized_edge[0] != normalized_edge[1]:
        normalized_outline_edges.append(tuple(normalized_edge))
outline_edges = normalized_outline_edges

endpoint_degree = defaultdict(int)
for start, end in outline_edges:
    endpoint_degree[(round(start[0], 5), round(start[1], 5))] += 1
    endpoint_degree[(round(end[0], 5), round(end[1], 5))] += 1
open_endpoints = [point for point, degree in endpoint_degree.items() if degree == 1]
while len(open_endpoints) >= 2:
    closest = min(
        ((math.dist(open_endpoints[first], open_endpoints[second]), first, second)
         for first in range(len(open_endpoints))
         for second in range(first + 1, len(open_endpoints))),
        default=None,
    )
    if closest is None or closest[0] > 0.35:
        break
    _, first, second = closest
    outline_edges.append((open_endpoints[first], open_endpoints[second]))
    open_endpoints = [point for index, point in enumerate(open_endpoints) if index not in (first, second)]

outer_pts = [point for edge in outline_edges for point in edge]
if not outer_pts:
    raise ValueError("No D10 board-outline strokes found in Gerber")

ox = min(p[0] for p in outer_pts)
oy = min(p[1] for p in outer_pts)


def to_kicad(x_mm, y_mm):
    """Convert Gerber mm to KiCad mm with origin at bottom-left of outline."""
    return (x_mm - ox, y_mm - oy)


# ---------------------------------------------------------------------------
# 2. Drills (coord units are mm in these EasyEDA drill files)
# ---------------------------------------------------------------------------
def parse_drill(fname):
    with open(os.path.join(GER, fname)) as f:
        text = f.read()
    tools = {m.group(1): float(m.group(2)) for m in re.finditer(r"T(\d+)C([\d.]+)", text)}
    holes = []
    current_tool = None
    for line in text.splitlines():
        line = line.strip()
        tool_match = re.match(r"T(\d+)$", line)
        if tool_match:
            current_tool = tool_match.group(1)
            continue
        if line.startswith("M30"):
            current_tool = None
            continue
        hole_match = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if current_tool and hole_match:
            holes.append(
                (
                    tools[current_tool],
                    float(hole_match.group(1)),
                    float(hole_match.group(2)),
                )
            )
    return holes


via_holes = parse_drill("Drill_PTH_Through_Via.DRL")
npth_holes = parse_drill("Drill_NPTH_Through.DRL")

# Non-plated mounting holes are also listed in the probe file as H1/H2.
# They are emitted from the probe file pins as np_thru_hole pads below.
mounting_holes = [
    (diameter, x, y) for diameter, x, y in npth_holes if diameter >= 2.0
]
small_npth_holes = [
    (diameter, x, y) for diameter, x, y in npth_holes if diameter < 2.0
]

# ---------------------------------------------------------------------------
# 3. Probe file: components, pins, nets
# ---------------------------------------------------------------------------
with open(os.path.join(GER, "FlyingProbeTesting.json")) as f:
    probe = json.load(f)

MIL_TO_MM = 0.0254
components = {}
for row in probe["components"]["rows"]:
    ref = str(row[1]).strip() if row[1] else str(row[0]).strip()
    components[ref] = {
        "layer": str(row[2]) if row[2] else "T",
        "x": float(row[3]) * MIL_TO_MM,
        "y": float(row[4]) * MIL_TO_MM,
        "angle": float(row[5]) if len(row) > 5 else 0.0,
    }

pin_fields = {name: index for index, name in enumerate(probe["pins"]["fields"])}
pins = defaultdict(list)
for row in probe["pins"]["rows"]:
    pin_name = str(row[pin_fields["PIN_NAME"]]).strip()
    ref, _, pin_number = pin_name.partition("_")
    # PAD* rows duplicate the real component pads in the probe file. Skip them.
    if ref.startswith("PAD") or ref not in components:
        continue
    pins[ref].append(
        {
            "name": pin_name,
            "number": pin_number,
            "x": float(row[pin_fields["PIN_X"]]) * MIL_TO_MM,
            "y": float(row[pin_fields["PIN_Y"]]) * MIL_TO_MM,
            "layer": row[pin_fields["LAYER"]],
            "type": row[pin_fields["PIN_TYPE"]],
            "net": str(row[pin_fields["NET_NAME"]]).strip(),
            "shape": row[pin_fields["PAD_SHAPE"]],
            "size_x": float(row[pin_fields["PAD_SIZEX"]]) * MIL_TO_MM,
            "size_y": float(row[pin_fields["PAD_SIZEY"]]) * MIL_TO_MM,
            "hole": float(row[pin_fields["HOLE_SIZE"]]) * MIL_TO_MM,
            "angle": float(row[pin_fields["PAD_ANGLE"]]),
        }
    )

# Deduplicate pins that appear once per copper side (through-hole pins).
deduped_pins = {}
for ref, ref_pins in pins.items():
    grouped = {}
    for pin in ref_pins:
        key = (pin["name"], round(pin["x"], 4), round(pin["y"], 4))
        grouped.setdefault(key, pin)
    deduped_pins[ref] = list(grouped.values())

net_names = sorted(
    {
        pin["net"]
        for ref, ref_pins in deduped_pins.items()
        for pin in ref_pins
        if pin["net"]
        and not (ref in ("H1", "H2") and pin["hole"] >= 2.0)
    }
)
net_ids = {name: index + 1 for index, name in enumerate(net_names)}

# ---------------------------------------------------------------------------
# 4. Gerber parsed data: tracks and via pad sizes
# ---------------------------------------------------------------------------
gtl_data = parse_gerber_file(os.path.join(GER, "Gerber_TopLayer.GTL"))
gtl_tracks = gtl_data["tracks"]
g1_tracks = parse_gerber_file(os.path.join(GER, "Gerber_InnerLayer1.G1"))["tracks"]
g2_tracks = parse_gerber_file(os.path.join(GER, "Gerber_InnerLayer2.G2"))["tracks"]
gbl_data = parse_gerber_file(os.path.join(GER, "Gerber_BottomLayer.GBL"))
gbl_tracks = gbl_data["tracks"]
region_layers = {
    "F.Cu": ("T", gtl_data["regions"]),
    "B.Cu": ("B", gbl_data["regions"]),
}

# Map each via position to the circular pad flash aperture at that position.
via_pad_diameters = {}
for dcode, positions in gtl_data["circular_pad_positions"].items():
    aperture = gtl_data["apertures"].get(dcode, {})
    if aperture.get("type") != "circle":
        continue
    for x, y in positions:
        via_pad_diameters[(round(x, 3), round(y, 3))] = aperture["diameter"]

# ---------------------------------------------------------------------------
# 4b. Infer net names for tracks and vias from geometric contact
# ---------------------------------------------------------------------------
# EasyEDA's probe export gives nets on component pins only. Join pins, vias,
# and track endpoints that touch, then give a cluster a net only when every
# pin in that cluster has the same net. Ambiguous clusters stay netless.
track_layers = {
    "F.Cu": ("T", gtl_tracks),
    "In1.Cu": ("1", g1_tracks),
    "In2.Cu": ("2", g2_tracks),
    "B.Cu": ("B", gbl_tracks),
}

pad_nodes = []
for ref, comp in components.items():
    if not deduped_pins.get(ref):
        continue
    for pin in deduped_pins[ref]:
        if ref in ("H1", "H2") and pin["hole"] >= 2.0:
            continue
        pad_nodes.append(pin)

parent = {}

def find(node):
    parent.setdefault(node, node)
    while parent[node] != node:
        parent[node] = parent[parent[node]]
        node = parent[node]
    return node

def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra

# Register nodes.
for index, _ in enumerate(pad_nodes):
    find(("pad", index))
for index, _ in enumerate(via_holes):
    find(("via", index))
for layer_name, (_, tracks) in track_layers.items():
    for index, _ in enumerate(tracks):
        find(("track", layer_name, index))
def point_in_polygon(px, py, polygon, edge_tolerance=0.01):
    inside = False
    for index in range(len(polygon)):
        x1, y1 = polygon[index]
        x2, y2 = polygon[(index + 1) % len(polygon)]
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy
        if length2 == 0:
            distance = math.hypot(px - x1, py - y1)
        else:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length2))
            distance = math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
        if distance <= edge_tolerance:
            return True
        if (y1 > py) != (y2 > py):
            cross_x = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < cross_x:
                inside = not inside
    return inside


def point_to_track_distance(px, py, track):
    x1, y1, x2, y2, width = track
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return math.hypot(px - x1, py - y1), width
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length2))
    cx, cy = x1 + t * dx, y1 + t * dy
    return math.hypot(px - cx, py - cy), width

def segment_intersects_pad(x1, y1, x2, y2, pin, tolerance=0.01):
    # Transform the segment into the pad frame and clip it to the rectangle.
    angle = math.radians(-pin["angle"])
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    rel = []
    for px, py in ((x1, y1), (x2, y2)):
        dx = px - pin["x"]
        dy = py - pin["y"]
        rel.append((dx * cos_a - dy * sin_a, dx * sin_a + dy * cos_a))
    (ax, ay), (bx, by) = rel
    dx, dy = bx - ax, by - ay
    half_x = pin["size_x"] / 2 + tolerance
    half_y = pin["size_y"] / 2 + tolerance
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, ax + half_x),
        (dx, half_x - ax),
        (-dy, ay + half_y),
        (dy, half_y - ay),
    ):
        if abs(p) < 1e-12:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return True

# Connect track endpoints to pads, vias, and other tracks.
for layer_name, (layer_code, tracks) in track_layers.items():
    for index, track in enumerate(tracks):
        x1, y1, x2, y2, width = track
        track_node = ("track", layer_name, index)
        for pad_index, pin in enumerate(pad_nodes):
            if pin["type"] == "DIP" or pin["layer"] == layer_code:
                if segment_intersects_pad(x1, y1, x2, y2, pin):
                    union(track_node, ("pad", pad_index))
        for via_index, (diameter, vx, vy) in enumerate(via_holes):
            xk_via = vx + ox
            yk_via = vy + oy
            pad_diameter = via_pad_diameters.get((round(vx, 3), round(vy, 3)), 0.61)
            distance, _ = point_to_track_distance(vx, vy, track)
            if distance <= pad_diameter / 2 + width / 2:
                union(track_node, ("via", via_index))
        # Endpoint to other tracks on the same layer (endpoint or interior).
        for other_index, other in enumerate(tracks):
            if other_index == index:
                continue
            for px, py in ((x1, y1), (x2, y2)):
                distance, _ = point_to_track_distance(px, py, other)
                if distance <= 0.02:
                    union(track_node, ("track", layer_name, other_index))

def via_net_names():
    cluster_nets = defaultdict(set)
    for pad_index, pin in enumerate(pad_nodes):
        net = pin["net"]
        if net:
            cluster_nets[find(("pad", pad_index))].add(net)
    return cluster_nets

cluster_nets = via_net_names()

def net_for_node(node):
    nets = cluster_nets.get(find(node), set())
    if len(nets) == 1:
        return next(iter(nets))
    return ""

via_nets = [net_for_node(("via", index)) for index in range(len(via_holes))]
track_nets = {
    layer_name: [net_for_node(("track", layer_name, index)) for index in range(len(tracks))]
    for layer_name, (_, tracks) in track_layers.items()
}
# Give each filled region a net when its contained pins agree. Then use the
# region nets to label its tracks and vias, and repeat for islands that only
# connect through vias and other regions.
region_nets = {}
for layer_name, (layer_code, regions) in region_layers.items():
    layer_region_nets = []
    for region in regions:
        polygon = region[0]
        nets = set()
        for pin in pad_nodes:
            if pin["type"] != "DIP" and pin["layer"] != layer_code:
                continue
            if point_in_polygon(pin["x"], pin["y"], polygon) and pin["net"]:
                nets.add(pin["net"])
        layer_region_nets.append(next(iter(nets)) if len(nets) == 1 else "")
    region_nets[layer_name] = layer_region_nets

for _ in range(5):
    changed = False
    for layer_name, (_, regions) in region_layers.items():
        layer_tracks = track_layers[layer_name][1]
        for region_index, region in enumerate(regions):
            polygon = region[0]
            region_net = region_nets[layer_name][region_index]
            if not region_net:
                nets = set()
                for via_index, (_, vx, vy) in enumerate(via_holes):
                    if point_in_polygon(vx, vy, polygon) and via_nets[via_index]:
                        nets.add(via_nets[via_index])
                for track_index, (x1, y1, x2, y2, _) in enumerate(layer_tracks):
                    if track_nets[layer_name][track_index] and any(
                        point_in_polygon(x, y, polygon)
                        for x, y in ((x1, y1), (x2, y2), ((x1 + x2) / 2, (y1 + y2) / 2))
                    ):
                        nets.add(track_nets[layer_name][track_index])
                if len(nets) == 1:
                    region_net = next(iter(nets))
                    region_nets[layer_name][region_index] = region_net
                    changed = True
            if not region_net:
                continue
            for track_index, (x1, y1, x2, y2, _) in enumerate(layer_tracks):
                if track_nets[layer_name][track_index] == "" and any(
                    point_in_polygon(x, y, polygon)
                    for x, y in ((x1, y1), (x2, y2), ((x1 + x2) / 2, (y1 + y2) / 2))
                ):
                    track_nets[layer_name][track_index] = region_net
                    changed = True
            for via_index, (_, vx, vy) in enumerate(via_holes):
                if via_nets[via_index] == "" and point_in_polygon(vx, vy, polygon):
                    via_nets[via_index] = region_net
                    changed = True
    if not changed:
        break
print(
    "Region nets: "
    + ", ".join(
        f"{layer_name}={sum(1 for net in nets if net)}/{len(nets)}"
        for layer_name, nets in region_nets.items()
    )
)
ambiguous_clusters = {
    root: nets for root, nets in cluster_nets.items() if len(nets) > 1
}
print(
    "Net inference: "
    f"{sum(1 for net in via_nets if net)}/{len(via_nets)} vias, "
    f"{sum(1 for nets in track_nets.values() for net in nets if net)}/"
    f"{sum(len(nets) for nets in track_nets.values())} tracks, "
    f"{len(ambiguous_clusters)} ambiguous clusters"
)

# ---------------------------------------------------------------------------
# 5. Write PCB
# ---------------------------------------------------------------------------
board_w = max(p[0] for p in outer_pts) - ox
board_h = max(p[1] for p in outer_pts) - oy


def fmt(value):
    return f"{value:.5f}"


out_path = os.path.join(HERE, "FrameTastic_Seeed.kicad_pcb")
with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("(kicad_pcb (version 20240108) (generator pcbnew)\n")
    f.write("  (general (last_trace_width 0.25) (trace_clearance 0.2) (zone_clearance 0.2) (via_clearance 0.2))\n")
    f.write("  (layers\n")
    for layer_id, layer_name, layer_type in (
        (0, "F.Cu", "signal"),
        (4, "In1.Cu", "signal"),
        (6, "In2.Cu", "signal"),
        (2, "B.Cu", "signal"),
    ):
        f.write(f'    ({layer_id} "{layer_name}" {layer_type})\n')
    f.write('    (9 "F.Adhes" user "F.Adhesive")\n')
    f.write('    (11 "B.Adhes" user "B.Adhesive")\n')
    f.write('    (13 "F.Paste" user)\n')
    f.write('    (15 "B.Paste" user)\n')
    f.write('    (5 "F.SilkS" user "F.Silkscreen")\n')
    f.write('    (7 "B.SilkS" user "B.Silkscreen")\n')
    f.write('    (1 "F.Mask" user)\n')
    f.write('    (3 "B.Mask" user)\n')
    f.write('    (19 "Cmts.User" user "User.Comments")\n')
    f.write('    (25 "Edge.Cuts" user)\n')
    f.write('    (27 "Margin" user)\n')
    f.write('    (31 "F.CrtYd" user "F.Courtyard")\n')
    f.write('    (29 "B.CrtYd" user "B.Courtyard")\n')
    f.write('    (35 "F.Fab" user)\n')
    f.write('    (33 "B.Fab" user)\n')
    f.write("  )\n")
    f.write('  (net 0 "")\n')
    for name, net_id in net_ids.items():
        escaped = name.replace("\\", "\\\\").replace('"', '\\"')
        f.write(f'  (net {net_id} "{escaped}")\n')

    # Filled copper regions from G36/G37 become zones with a filled polygon.
    ts_region = 3000000
    for layer_name, (_, regions) in region_layers.items():
        for region_index, region in enumerate(regions):
            contour = list(region[0])
            if len(contour) > 1 and contour[0] == contour[-1]:
                contour = contour[:-1]
            net_name = region_nets[layer_name][region_index]
            net_id = net_ids.get(net_name, 0)
            escaped = net_name.replace("\\", "\\\\").replace('"', '\\"')
            pts_xy = "\n".join(
                f"          (xy {fmt(to_kicad(x, y)[0])} {fmt(to_kicad(x, y)[1])})"
                for x, y in contour
            )
            f.write(
                f'  (zone (net {net_id}) (net_name "{escaped}") (layer "{layer_name}") '
                f'(tstamp {ts_region}) (hatch edge 0.5)\n'
            )
            f.write("    (connect_pads yes (clearance 0))\n")
            f.write("    (min_thickness 0.1) (filled_areas_thickness no)\n")
            f.write("    (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))\n")
            f.write("    (polygon\n      (pts\n")
            f.write(pts_xy + "\n      )\n    )\n")
            f.write(f'    (filled_polygon\n      (layer "{layer_name}")\n      (pts\n')
            f.write(pts_xy + "\n      )\n    )\n  )\n")
            ts_region += 1

    for index, (start, end) in enumerate(outline_edges, start=1):
        sx, sy = to_kicad(*start)
        ex, ey = to_kicad(*end)
        f.write(
            f'  (gr_line (start {fmt(sx)} {fmt(sy)}) (end {fmt(ex)} {fmt(ey)}) '
            f'(layer "Edge.Cuts") (width 0.05) (tstamp {index}))\n'
        )

    # Stroked D01 paths outside Gerber region fills become unconnected tracks.
    ts_track = 2000000
    track_counts = {}
    for layer_name, (_, tracks) in track_layers.items():
        track_counts[layer_name] = len(tracks)
        for index, (x1, y1, x2, y2, width) in enumerate(tracks):
            xk1, yk1 = to_kicad(x1, y1)
            xk2, yk2 = to_kicad(x2, y2)
            net_id = net_ids.get(track_nets[layer_name][index], 0)
            f.write(
                f"  (segment (start {fmt(xk1)} {fmt(yk1)}) (end {fmt(xk2)} {fmt(yk2)}) "
                f"(width {fmt(width)}) (layer {layer_name}) (net {net_id}) (tstamp {ts_track}))\n"
            )
            ts_track += 1

    # Vias and plain drill holes not represented by component pins.
    f.write('  (footprint "DrillHoles" (at 0 0) (tstamp 1000000)\n')
    f.write('    (property "Reference" "H" (at 0 0) (effects (font (size 1 1) (thickness 0.15)) hide))\n')
    f.write('    (property "Value" "DrillHoles" (at 0 0) (effects (font (size 1 1) (thickness 0.15)) hide))\n')
    ts = 1000001
    for index, (diameter, x, y) in enumerate(via_holes):
        xk, yk = to_kicad(x, y)
        pad_diameter = via_pad_diameters.get((round(x, 3), round(y, 3)), 0.61)
        net_id = net_ids.get(via_nets[index], 0)
        net_name = via_nets[index] if net_id else ""
        # Tented vias: the solder mask layers have no via openings.
        f.write(
            f'    (pad "" thru_hole circle (at {fmt(xk)} {fmt(yk)} 0) '
            f'(size {fmt(pad_diameter)} {fmt(pad_diameter)}) (drill {fmt(diameter)}) '
            f'(layers "*.Cu") (net {net_id} "{net_name}"))\n'
        )
        ts += 1
    for diameter, x, y in small_npth_holes:
        xk, yk = to_kicad(x, y)
        f.write(
            f'    (pad "" np_thru_hole circle (at {fmt(xk)} {fmt(yk)} 0) '
            f'(size {fmt(diameter)} {fmt(diameter)}) (drill {fmt(diameter)}) '
            f'(layers "*.Cu" "*.Mask") (net 0 ""))\n'
        )
        ts += 1
    f.write("  )\n")

    # Component footprints from probe-file pins.
    shape_map = {"R": "rect", "C": "circle", "O": "oval"}
    placed_pads = 0
    placed_components = 0
    for ref, comp in sorted(components.items()):
        if not deduped_pins.get(ref):
            continue
        xk, yk = to_kicad(comp["x"], comp["y"])
        f.write(f'  (footprint "FrameTastic_{ref}" (at {fmt(xk)} {fmt(yk)} 0) (tstamp {ts})\n')
        ts += 1
        f.write(
            f'    (property "Reference" "{ref}" (at 0 0 0) '
            f'(effects (font (size 1 1) (thickness 0.15)) (justify left bottom) hide))\n'
        )
        f.write(
            f'    (property "Value" "{ref}" (at 0 0 0) '
            f'(effects (font (size 1 1) (thickness 0.15)) hide))\n'
        )
        f.write(
            f'    (property "Footprint" "FrameTastic_{ref}" (at 0 0 0) '
            f'(effects (font (size 1 1) (thickness 0.15)) hide))\n'
        )
        for pin in deduped_pins.get(ref, []):
            px, py = to_kicad(pin["x"], pin["y"])
            # Footprint rotation is zero, so relative pad offset is a plain
            # subtraction from the component center.
            rel_x = px - xk
            rel_y = py - yk
            pad_number = pin["number"] or pin["name"]
            shape = shape_map.get(pin["shape"], "rect")
            size_x = max(pin["size_x"], 0.05)
            size_y = max(pin["size_y"], 0.05)

            if pin["type"] == "DIP":
                if ref in ("H1", "H2") and pin["hole"] >= 2.0:
                    f.write(
                        f'    (pad "{pad_number}" np_thru_hole circle '
                        f'(at {fmt(rel_x)} {fmt(rel_y)} {fmt(pin["angle"])}) '
                        f'(size {fmt(pin["hole"])} {fmt(pin["hole"])}) '
                        f'(drill {fmt(pin["hole"])}) (layers "*.Cu" "*.Mask") (net 0 ""))\n'
                    )
                else:
                    net_id = net_ids.get(pin["net"], 0)
                    net_name = pin["net"] if net_id else ""
                    f.write(
                        f'    (pad "{pad_number}" thru_hole {shape} '
                        f'(at {fmt(rel_x)} {fmt(rel_y)} {fmt(pin["angle"])}) '
                        f'(size {fmt(size_x)} {fmt(size_y)}) (drill {fmt(pin["hole"])}) '
                        f'(layers "*.Cu" "*.Mask") (net {net_id} "{net_name}"))\n'
                    )
            else:
                net_id = net_ids.get(pin["net"], 0)
                net_name = pin["net"] if net_id else ""
                layers = (
                    '"F.Cu" "F.Paste" "F.Mask"'
                    if pin["layer"] == "T"
                    else '"B.Cu" "B.Paste" "B.Mask"'
                )
                f.write(
                    f'    (pad "{pad_number}" smd {shape} '
                    f'(at {fmt(rel_x)} {fmt(rel_y)} {fmt(pin["angle"])}) '
                    f'(size {fmt(size_x)} {fmt(size_y)}) '
                    f'(layers {layers}) (net {net_id} "{net_name}"))\n'
                )
            placed_pads += 1
        f.write("  )\n")
        placed_components += 1

    f.write(")\n")

print(f"Wrote {out_path}")
print(f"Board: {board_w:.2f} x {board_h:.2f} mm")
print(f"Components placed: {placed_components}")
print(f"Pads placed: {placed_pads}")
print(f"Nets: {len(net_ids)}")
print(f"Vias: {len(via_holes)} NPTH: {len(npth_holes)} (mounting {len(mounting_holes)}, other {len(small_npth_holes)})")
print(
    "Track segments grafted: "
    + ", ".join(f"{layer}={count}" for layer, count in track_counts.items())
)
