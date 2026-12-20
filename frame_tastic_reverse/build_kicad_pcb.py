#!/usr/bin/env python3
"""
Build a KiCad 10 .kicad_pcb for FrameTastic (Seeed variant) from the
published Gerbers + BOM + FlyingProbeTesting.json.

Evidence-backed reconstruction priorities:
- Board outline from GKO (already done)
- Drill positions/diameters from drill files (already done)
- Component positions+rotations from FlyingProbeTesting.json (already done)
- Pad shapes/sizes from GTL apertures (already done)
- Pad positions from GTL D03 draws, matched by proximity (already done)

Stroked D01 segments outside G36/G37 filled regions are emitted as KiCad
copper tracks. Their widths come from the active Gerber apertures. The
filled regions themselves and net connectivity are not reconstructed.

Origin: KiCad (0,0) = bottom-left of board outline.
All coordinates converted from Gerber mm*100000 (4 int, 5 dec, leading zeros omitted)
and from fly-probe mils (*0.0254) to mm.
"""

import re, json, math, os, sys, itertools
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GER = os.path.join(HERE, "gerbers")

# Import the Gerber parser
sys.path.insert(0, HERE)
from parse_gerber import parse_gerber_file

# ---------------------------------------------------------------------------
# 1. Parse board outline from GKO (Gerber_BoardOutlineLayer.GKO)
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
    start = open_endpoints[first]
    end = open_endpoints[second]
    outline_edges.append((start, end))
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
# 2. Parse drills
# ---------------------------------------------------------------------------
def parse_drill(fname):
    with open(os.path.join(GER, fname)) as f:
        t = f.read()
    tools = {}
    for m in re.finditer(r"T(\d+)C([\d.]+)", t):
        tools[m.group(1)] = float(m.group(2))
    holes = []
    blocks = re.split(r"(T\d+|M30)", t)
    cur_tool = None
    for b in blocks:
        if re.match(r"T\d+", b):
            cur_tool = b[1:]
        elif re.match(r"M30", b):
            cur_tool = None
        else:
            for m in re.finditer(r"X(-?\d+(?:\.\d+)?)Y(-?\d+(?:\.\d+)?)", b):
                holes.append((cur_tool, float(m.group(1)) / 100000.0, float(m.group(2)) / 100000.0))
    return tools, holes

pth_tools, pth_holes = parse_drill("Drill_PTH_Through.DRL")
npth_tools, npth_holes = parse_drill("Drill_NPTH_Through.DRL")
via_tools, via_holes = parse_drill("Drill_PTH_Through_Via.DRL")

def dedup(holes):
    seen = set()
    out = []
    for tool, x, y in holes:
        key = (round(x, 4), round(y, 4), tool)
        if key not in seen:
            seen.add(key)
            out.append((tool, x, y))
    return out

pth_holes = dedup(pth_holes)
npth_holes = dedup(npth_holes)
via_holes = dedup(via_holes)

# ---------------------------------------------------------------------------
# 3. Component positions from FlyingProbeTesting.json
# ---------------------------------------------------------------------------
with open(os.path.join(GER, "FlyingProbeTesting.json")) as f:
    j = json.load(f)

rows = j["components"]["rows"]
seen = {}
for r in rows:
    if len(r) >= 6:
        desig = str(r[1]).strip() if r[1] else str(r[0]).strip()
        name = str(r[1]) if r[1] else ""
        layer = str(r[2]) if r[2] else "T"
        x_mil = float(r[3])
        y_mil = float(r[4]) if len(r) > 4 else 0.0
        angle = float(r[5]) if len(r) > 5 else 0.0
        if desig not in seen:
            seen[desig] = (name, layer, x_mil, y_mil, angle)

def comp_pos(desig):
    name, layer, x_mil, y_mil, angle = seen[desig]
    x_mm = x_mil * 0.0254
    y_mm = y_mil * 0.0254
    xk, yk = to_kicad(x_mm, y_mm)
    return xk, yk, angle, layer

# ---------------------------------------------------------------------------
# 4. Parse track data from copper layers
# ---------------------------------------------------------------------------
def get_tracks_from_gerber(path):
    """Extract stroked D01 segments outside filled Gerber regions."""
    d = parse_gerber_file(path)
    return d['tracks']

# Parse tracks from all copper layers
gtl_tracks = get_tracks_from_gerber(os.path.join(GER, "Gerber_TopLayer.GTL"))
g1_tracks = get_tracks_from_gerber(os.path.join(GER, "Gerber_InnerLayer1.G1"))
g2_tracks = get_tracks_from_gerber(os.path.join(GER, "Gerber_InnerLayer2.G2"))
gbl_tracks = get_tracks_from_gerber(os.path.join(GER, "Gerber_BottomLayer.GBL"))

print(f"GTL tracks: {len(gtl_tracks)}, G1: {len(g1_tracks)}, G2: {len(g2_tracks)}, GBL: {len(gbl_tracks)}")

# ---------------------------------------------------------------------------
# 5. Parse GTL pad data for real pad geometry (existing logic, preserved)
# ---------------------------------------------------------------------------
try:
    gtl_data = parse_gerber_file(os.path.join(GER, "Gerber_TopLayer.GTL"))
    gtl_apertures = gtl_data['apertures']
    gtl_circular = gtl_data['circular_pad_positions']
    gtl_polygonal = gtl_data['polygonal_pads']
except Exception as e:
    print(f"Warning: could not parse GTL: {e}")
    gtl_apertures = {}
    gtl_circular = {}
    gtl_polygonal = {}

# Match GTL D-codes to components by proximity
fp_positions = {}
for desig, (name, layer, x_mil, y_mil, angle) in seen.items():
    x_mm = x_mil * 0.0254
    y_mm = y_mil * 0.0254
    fp_positions[desig] = (x_mm, y_mm, angle)

dcode_to_component = defaultdict(list)
for dcode, positions in itertools.chain(
    gtl_circular.items(),
    ((dc, [p[0] for p in polys]) for dc, polys in gtl_polygonal.items())
):
    if dcode not in gtl_apertures:
        continue
    ap = gtl_apertures[dcode]
    if ap['type'] == 'circle' and ap.get('diameter', 999) < 0.55:
        continue
    for pos in positions:
        best_desig = None
        best_dist = 999
        for desig, (cx, cy, _) in fp_positions.items():
            d = math.dist((pos[0], pos[1]), (cx, cy))
            if d < best_dist:
                best_dist = d
                best_desig = desig
        if best_desig and best_dist < 8.0:
            dcode_to_component[dcode].append((best_desig, pos[0], pos[1], ap))

component_pads = defaultdict(list)
for dcode, pad_list in dcode_to_component.items():
    for desig, px, py, ap in pad_list:
        component_pads[desig].append((dcode, px, py, ap))

print(f"\nComponents with Gerber pad data: {len(component_pads)}")
for desig in sorted(component_pads):
    pads = component_pads[desig]
    dcs = sorted(set(dc for dc, _, _, _ in pads))
    print(f"  {desig}: {len(pads)} pads, D-codes {dcs}")

# ---------------------------------------------------------------------------
# 6. Footprint specs and BOM mapping (existing, preserved)
# ---------------------------------------------------------------------------
footprint_specs = {
    "C0603_2pin": (1.6, 0.8, [("1", -0.45, 0), ("2", 0.45, 0)], 0.6, 0.3, "horizontal"),
    "C0402_2pin": (1.0, 0.5, [("1", -0.25, 0), ("2", 0.25, 0)], 0.3, 0.3, "horizontal"),
    "R0402_2pin": (1.0, 0.5, [("1", -0.25, 0), ("2", 0.25, 0)], 0.3, 0.3, "horizontal"),
    "SOT23_3pin": (2.9, 1.3, [("1", 0, 0.95), ("2", 0, 0), ("3", 0, -0.95)], 0.6, 0.6, "vertical"),
    "SOT25_5pin": (2.9, 1.6, [("1", 0, 1.9), ("2", 0, 0.95), ("3", 0, 0), ("4", 0, -0.95), ("5", 0, -1.9)], 0.6, 0.6, "vertical"),
    "SOT723_3pin": (1.2, 0.8, [("1", -0.6, 0), ("2", 0, 0), ("3", 0.6, 0)], 0.4, 0.4, "horizontal"),
    "SOIC8_8pin": (4.9, 3.9, [("1", -3.81, 0), ("2", -2.54, 0), ("3", -1.27, 0), ("4", 0, 0), ("5", 0, 0), ("6", 1.27, 0), ("7", 2.54, 0), ("8", 3.81, 0)], 0.6, 0.6, "horizontal"),
    "QFN28_placeholder": (4.0, 4.0, [], 0, 0, "square"),
    "Crystal4pin": (3.2, 2.5, [("1", -1.6, -1.25), ("2", 1.6, -1.25), ("3", 1.6, 1.25), ("4", -1.6, 1.25)], 0.4, 0.4, "square"),
    "SOT25_5pin_AP2112": (2.9, 1.6, [("1", 0, 1.9), ("2", 0, 0.95), ("3", 0, 0), ("4", 0, -0.95), ("5", 0, -1.9)], 0.6, 0.6, "vertical"),
    "USB_C_SMD_placeholder": (2.0, 3.0, [], 0, 0, "rectangular"),
    "MountingHole_2.2mm": (2.2, 2.2, [], 0, 0, "hole"),
    "TestPoint_1.5x1.5": (1.5, 1.5, [("1", 0, 0)], 1.5, 1.5, "single"),
    "TS1010B_switch": (3.3, 2.5, [], 0, 0, "switch"),
    "LED0402": (1.0, 0.5, [("1", -0.25, 0), ("2", 0.25, 0)], 0.3, 0.3, "horizontal"),
    "WIRELM_WioSX1262": (5.0, 3.0, [], 0, 0, "module"),
}

bom_to_footprint = {
    "C3": "C0603_2pin", "C4": "C0603_2pin", "C5": "C0603_2pin",
    "C22": "C0603_2pin", "C23": "C0603_2pin",
    "C6": "C0402_2pin", "C7": "C0402_2pin", "C8": "C0402_2pin",
    "C12": "C0402_2pin", "C21": "C0402_2pin", "C24": "C0402_2pin",
    "Q3": "SOT23_3pin",
    "R2": "R0402_2pin", "R3": "R0402_2pin", "R4": "R0402_2pin", "R5": "R0402_2pin",
    "U2": "QFN28_placeholder",
    "U10": "Crystal4pin",
    "U11": "SOIC8_8pin",
    "U12": "SOT25_5pin",
    "U13": "WIRELM_WioSX1262",
    "USB1": "USB_C_SMD_placeholder",
    "H1": "MountingHole_2.2mm", "H2": "MountingHole_2.2mm",
    "TP1": "TestPoint_1.5x1.5", "TP2": "TestPoint_1.5x1.5",
    "TP3": "TestPoint_1.5x1.5", "TP4": "TestPoint_1.5x1.5",
    "BOOT": "TS1010B_switch",
    "TX": "LED0402",
    "D3": "SOT723_3pin",
}

# ---------------------------------------------------------------------------
# 7. Write the PCB file
# ---------------------------------------------------------------------------
board_w = max(p[0] for p in outer_pts) - ox
board_h = max(p[1] for p in outer_pts) - oy

out_path = os.path.join(HERE, "FrameTastic_Seeed.kicad_pcb")
with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("(kicad_pcb (version 20240108) (generator pcbnew)\n")
    f.write(f"  (general (last_trace_width 0.25) (trace_clearance 0.2) (zone_clearance 0.2) (via_clearance 0.2))\n")
    f.write("  (layers\n")
    f.write('    (0 "F.Cu" signal)\n')
    f.write('    (4 "In1.Cu" signal)\n')
    f.write('    (6 "In2.Cu" signal)\n')
    f.write('    (2 "B.Cu" signal)\n')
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
    f.write(f"  (net 0 \"\")\n")

    for index, (start, end) in enumerate(outline_edges, start=1):
        sx, sy = to_kicad(*start)
        ex, ey = to_kicad(*end)
        f.write(
            f'  (gr_line (start {sx:.5f} {sy:.5f}) (end {ex:.5f} {ey:.5f}) '
            f'(layer "Edge.Cuts") (width 0.05) (tstamp {index}))\n'
        )

    # Stroked D01 paths outside Gerber region fills become unconnected tracks.

    ts_track = 2000000

    # GTL (top copper) tracks — these are the real routing on the top layer
    gtl_count = 0
    for x1, y1, x2, y2, width in gtl_tracks:
        xk1, yk1 = to_kicad(x1, y1)
        xk2, yk2 = to_kicad(x2, y2)
        f.write(f"  (segment (start {xk1:.5f} {yk1:.5f}) (end {xk2:.5f} {yk2:.5f}) (width {width:.5f}) (layer F.Cu) (tstamp {ts_track}))\n")
        ts_track += 1
        gtl_count += 1
    print(f"  Written {gtl_count} GTL (top copper) track segments on F.Cu")

    for x1, y1, x2, y2, width in g1_tracks:
        xk1, yk1 = to_kicad(x1, y1)
        xk2, yk2 = to_kicad(x2, y2)
        f.write(f"  (segment (start {xk1:.5f} {yk1:.5f}) (end {xk2:.5f} {yk2:.5f}) (width {width:.5f}) (layer In1.Cu) (tstamp {ts_track}))\n")
        ts_track += 1
    print(f"  Written {len(g1_tracks)} G1 (inner layer 1) track segments on In1.Cu")

    for x1, y1, x2, y2, width in g2_tracks:
        xk1, yk1 = to_kicad(x1, y1)
        xk2, yk2 = to_kicad(x2, y2)
        f.write(f"  (segment (start {xk1:.5f} {yk1:.5f}) (end {xk2:.5f} {yk2:.5f}) (width {width:.5f}) (layer In2.Cu) (tstamp {ts_track}))\n")
        ts_track += 1
    print(f"  Written {len(g2_tracks)} G2 (inner layer 2) track segments on In2.Cu")

    for x1, y1, x2, y2, width in gbl_tracks:
        xk1, yk1 = to_kicad(x1, y1)
        xk2, yk2 = to_kicad(x2, y2)
        f.write(f"  (segment (start {xk1:.5f} {yk1:.5f}) (end {xk2:.5f} {yk2:.5f}) (width {width:.5f}) (layer B.Cu) (tstamp {ts_track}))\n")
        ts_track += 1
    print(f"  Written {len(gbl_tracks)} GBL (bottom copper) track segments on B.Cu")

    # =========================================================================
    # END GRAFTED TRACKS
    # =========================================================================

    # Drilled holes
    f.write(f"  (footprint \"DrillHoles\" (at 0 0) (tstamp 1000000)\n")
    f.write(f"    (property \"Reference\" \"H\" (at 0 0) (effects (font (size 1 1) (thickness 0.15))))\n")
    f.write(f"    (property \"Value\" \"DrillHoles\" (at 0 0) (effects (font (size 1 1) (thickness 0.15))))\n")
    ts = 1000001
    for tool, x, y in pth_holes:
        diam = pth_tools[tool]
        xk, yk = to_kicad(x, y)
        write = '(pad "" thru_hole circle (at ' + f'{xk:.5f} {yk:.5f} 0' + ') (size ' + f'{diam:.4f} {diam:.4f}' + ') (drill ' + f'{diam:.4f}' + ') (layers "*.Cu" "*.Mask") (net 0 ""))\n'
        f.write(write)
        ts += 1
    for tool, x, y in via_holes:
        diam = via_tools[tool]
        xk, yk = to_kicad(x, y)
        write = '(pad "" thru_hole circle (at ' + f'{xk:.5f} {yk:.5f} 0' + ') (size ' + f'{diam:.4f} {diam:.4f}' + ') (drill ' + f'{diam:.4f}' + ') (layers "*.Cu" "*.Mask") (net 0 ""))\n'
        f.write(write)
        ts += 1
    for tool, x, y in npth_holes:
        diam = npth_tools[tool]
        xk, yk = to_kicad(x, y)
        f.write(f'    (pad "" np_thru_hole circle (at {xk:.5f} {yk:.5f} 0) (size {diam:.4f} {diam:.4f}) (drill {diam:.4f}) (layers "*.Cu" "*.Mask") (net 0 ""))\n')
        ts += 1
    f.write(f"  )\n")

    # Footprints with REAL Gerber pad data
    placed_count = 0
    for desig, (name, layer, x_mil, y_mil, angle) in seen.items():
        if desig not in bom_to_footprint:
            continue
        fpspec_name = bom_to_footprint[desig]
        fpspec = footprint_specs[fpspec_name]
        body_w, body_h, fallback_pads, pad_size_x, pad_size_y, layout = fpspec
        xk, yk = to_kicad(x_mil * 0.0254, y_mil * 0.0254)
        rot_deg = angle

        gerber_pads = component_pads.get(desig, [])

        fp_name = f"FrameTastic_{desig}"
        f.write(f"  (footprint \"{fp_name}\" (at {xk:.5f} {yk:.5f} {rot_deg:.1f}) (tstamp {ts})\n")
        ts += 1
        f.write(f"    (property \"Reference\" \"{desig}\" (at 0 0 {rot_deg:.1f}) (effects (font (size 1 1) (thickness 0.15)) (justify left bottom)))\n")
        f.write(f"    (property \"Value\" \"{name}\" (at 0 0 {rot_deg:.1f}) (effects (font (size 1 1) (thickness 0.15))))\n")
        f.write(f"    (property \"Footprint\" \"{fp_name}\" (at 0 0 {rot_deg:.1f}) (effects (font (size 1 1) (thickness 0.15))))\n")

        if gerber_pads:
            pad_num = 0
            for dcode, px, py, ap in gerber_pads:
                pad_num += 1
                pname = str(pad_num)
                pad_kx, pad_ky = to_kicad(px, py)
                shape = 'circle' if ap['type'] == 'circle' else ('roundrect' if ap['type'] == 'rectangle' else 'oval')
                if ap['type'] == 'circle':
                    sx = ap.get('diameter', 0.6)
                    size_str = (f'{sx:.4f} {sx:.4f}')
                elif ap['type'] == 'rectangle':
                    size_str = (f"{ap.get('width',0.6):.4f} {ap.get('height',0.3):.4f}")
                    shape = 'roundrect'
                else:
                    size_str = (f"{ap.get('width',1.0):.4f} {ap.get('height',0.5):.4f}")

                if ap['type'] == 'circle' and ap.get('diameter', 0) >= 1.0:
                    ptype = 'thru_hole'
                    write = '(pad "' + pname + '" ' + ptype + ' ' + shape + ' (at ' + f'{pad_kx:.5f} {pad_ky:.5f} {rot_deg:.1f}' + ') (size ' + size_str + ') (drill ' + f'{sx:.4f}' + ') (layers "*.Cu" "*.Mask") (net 0 ""))\n'
                    f.write(write)
                else:
                    ptype = 'smd'
                    write = '(pad "' + pname + '" ' + ptype + ' ' + shape + ' (at ' + f'{pad_kx:.5f} {pad_ky:.5f} {rot_deg:.1f}' + ') (size ' + size_str + ') (layers "F.Cu" "F.Paste" "F.Mask") (net 0 ""))\n'
                    f.write(write)
        else:
            for pad_name, rel_x, rel_y in fallback_pads:
                rad = math.radians(rot_deg)
                px = rel_x * math.cos(rad) - rel_y * math.sin(rad)
                py = rel_x * math.sin(rad) + rel_y * math.cos(rad)
                if fpspec_name in ("MountingHole_2.2mm",):
                    write = '(pad "' + pad_name + '" thru_hole circle (at ' + f'{px:.5f} {py:.5f} {rot_deg:.1f}' + ') (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask") (net 0 ""))\n'
                    f.write(write)
                elif fpspec_name in ("TestPoint_1.5x1.5",):
                    write = '(pad "' + pad_name + '" smd roundrect (at ' + f'{px:.5f} {py:.5f} {rot_deg:.1f}' + ') (size 1.5 1.5) (layers "F.Cu" "F.Paste" "F.Mask") (net 0 ""))\n'
                    f.write(write)
                else:
                    write = '(pad "' + pad_name + '" smd roundrect (at ' + f'{px:.5f} {py:.5f} {rot_deg:.1f}' + ') (size ' + f'{pad_size_x} {pad_size_y}' + ') (layers "F.Cu" "F.Paste" "F.Mask") (net 0 ""))\n'
                    f.write(write)

        f.write(f"  )\n")
        placed_count += 1

    f.write(")\n")

print(f"Wrote {out_path}")
print(f"Board: {board_w:.2f} x {board_h:.2f} mm")
print(f"Footprints placed: {placed_count}")
print(f"Drills: PTH={len(pth_holes)} NPTH={len(npth_holes)} Via={len(via_holes)}")
gerber_placed_count = sum(
    1 for desig in bom_to_footprint if desig in seen and desig in component_pads
)
print(f"Placed components with Gerber pad data: {gerber_placed_count}")
print(f"Placed components using fallback pads: {placed_count - gerber_placed_count}")
print(f"Track segments grafted: GTL={len(gtl_tracks)}, G1={len(g1_tracks)}, G2={len(g2_tracks)}, GBL={len(gbl_tracks)}")
