#!/usr/bin/env python3
"""
Parse EasyEDA Pro Gerber files to extract:
- Aperture definitions (%ADDxx...)
- Pads drawn with D03 (by G54 D-code block)
- Track segments drawn with D01
- Copper region polygons (multiple D03 vertices in same G54 block)

Gerber format (EasyEDA Pro v2.2.47.7):
- Units: mm, coordinates = mm * 100000, leading zeros omitted.
  X12870000 = 128.70000 mm, Y-14650000 = -146.50000 mm
- D01 = draw line (straight or arc, flattened to segments), D02 = move,
  D03 = draw filled (pad/polygon vertex)
- G36/G37 = filled copper region (returned as contours in 'regions')
- G54Dxx* = start a group block for D-code xx
- %ADDxxC,diam*% = circular aperture
- %ADDxxR,wXh*% = rectangular/roundrect aperture
- %ADDxxO,wXh*% = oval aperture
"""
import math
import re
from collections import defaultdict

GR = 100000.0  # Gerber: coordinates in mm * 100000


def parse_gerber_file(path: str):
    """Return apertures dict, pads list, tracks list, g54_blocks dict."""
    with open(path, 'r') as f:
        content = f.read()

    # ---- apertures ----
    apertures = {}
    for m in re.finditer(r'%ADD(\d+)([CRO])', content):
        dc = m.group(1)
        atype = m.group(2)
        start = m.end()
        end = content.find('*', start)
        if end == -1:
            end = start + 30
        param_str = content[start:end].rstrip('\n').strip(',').strip()
        if atype == 'C':
            try:
                diam = float(param_str)
                apertures[f"D{dc}"] = {'type': 'circle', 'diameter': diam}
            except ValueError:
                pass
        elif atype == 'R':
            parts = param_str.split('X')
            if len(parts) >= 1:
                try:
                    w = float(parts[0])
                    h = float(parts[1]) if len(parts) > 1 else w
                    apertures[f"D{dc}"] = {'type': 'rectangle', 'width': w, 'height': h}
                except ValueError:
                    pass
        elif atype == 'O':
            parts = param_str.split('X')
            if len(parts) >= 1:
                try:
                    w = float(parts[0])
                    h = float(parts[1]) if len(parts) > 1 else w
                    apertures[f"D{dc}"] = {'type': 'oval', 'width': w, 'height': h}
                except ValueError:
                    pass

    # ---- drawing commands ----
    pads = []                        # (dcode_str, x_mm, y_mm)
    tracks = []                      # (x1, y1, x2, y2, width_mm)
    regions = []                     # list of region = list of contours, contour = [(x,y), ...]
    g54_blocks = defaultdict(list)   # dcode_str -> list of (draw_type, x, y)

    current_g54 = None
    last_pos = None
    in_region = False
    region = None
    contour = None
    interpolation = 'G01'

    for raw_line in content.split('\n'):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith('G04'):
            continue
        if line.startswith('%'):
            continue
        if line == 'G36*':
            in_region = True
            region = []
            contour = None
            last_pos = None
            continue
        if line == 'G37*':
            in_region = False
            if region:
                regions.append(region)
            region = None
            contour = None
            last_pos = None
            continue

        # G54 block delimiter: e.g. "G54D12*"
        g54_m = re.match(r'G54D(\d+)\*$', line)
        if g54_m:
            current_g54 = f"D{g54_m.group(1)}"
            continue

        # D-code and position: find D01/D02/D03 in the line.
        # The D-code immediately follows the Y coordinate with no separator
        # (e.g. ...Y-14592940D02*). The char before D is a digit, so \bD0 won't match.
        # Use D01/D02/D03 followed by * as the pattern.
        interp_m = re.search(r'G0([123])', line)
        if interp_m:
            interpolation = f'G0{interp_m.group(1)}'

        d_m = re.search(r'D0([123])\*', line)
        if not d_m:
            continue
        draw_type = int(d_m.group(1))

        x_m = re.search(r'X([+-]?\d+)', line)
        y_m = re.search(r'Y([+-]?\d+)', line)
        if not (x_m and y_m):
            continue
        x = float(x_m.group(1)) / GR
        y = float(y_m.group(1)) / GR

        if in_region:
            if draw_type == 2:
                contour = [(x, y)]
                region.append(contour)
            elif draw_type == 1:
                if contour is None:
                    contour = [(x, y)]
                    region.append(contour)
                else:
                    contour.append((x, y))
            last_pos = (x, y)
            continue

        block = current_g54 or "__no_g54__"
        g54_blocks[block].append((draw_type, x, y))

        if draw_type == 3:
            pads.append((block, x, y))

        if draw_type == 1 and last_pos is not None:
            aperture = apertures.get(block, {})
            width = aperture.get('diameter')
            if width is None:
                width = min(aperture.get('width', 0.25), aperture.get('height', 0.25))
            if interpolation in ('G02', 'G03'):
                i_m = re.search(r'I(-?\d+)', line)
                j_m = re.search(r'J(-?\d+)', line)
                cx = last_pos[0] + (float(i_m.group(1)) / GR if i_m else 0.0)
                cy = last_pos[1] + (float(j_m.group(1)) / GR if j_m else 0.0)
                radius = math.hypot(last_pos[0] - cx, last_pos[1] - cy)
                start_angle = math.atan2(last_pos[1] - cy, last_pos[0] - cx)
                end_angle = math.atan2(y - cy, x - cx)
                sweep = end_angle - start_angle
                if interpolation == 'G02':
                    while sweep >= 0:
                        sweep -= 2 * math.pi
                else:
                    while sweep <= 0:
                        sweep += 2 * math.pi
                steps = max(1, int(math.ceil(abs(math.degrees(sweep)) / 5.0)))
                points = [
                    (
                        cx + radius * math.cos(start_angle + sweep * index / steps),
                        cy + radius * math.sin(start_angle + sweep * index / steps),
                    )
                    for index in range(steps + 1)
                ]
                for first, second in zip(points, points[1:]):
                    tracks.append((first[0], first[1], second[0], second[1], width))
            else:
                tracks.append((last_pos[0], last_pos[1], x, y, width))

        if draw_type in (1, 2, 3):
            last_pos = (x, y)

    # ---- group pads by D-code, detect polygon vs circular ----
    pads_by_dcode = defaultdict(list)
    for dcode_str, x, y in pads:
        pads_by_dcode[dcode_str].append((x, y))

    polygonal_pads = {}      # dcode -> list of polygons (each polygon = list of (x,y))
    circular_pad_positions = {}  # dcode -> list of (x,y) centers
    for dcode, pts in pads_by_dcode.items():
        # Cluster points: if consecutive points are > 2mm apart, separate pads
        clusters = []
        current = [pts[0]]
        for pt in pts[1:]:
            if abs(pt[0] - current[-1][0]) < 3.0 and abs(pt[1] - current[-1][1]) < 3.0:
                current.append(pt)
            else:
                clusters.append(current)
                current = [pt]
        clusters.append(current)

        for cluster in clusters:
            if len(cluster) >= 3:
                polygonal_pads.setdefault(dcode, []).append(cluster)
            elif len(cluster) == 1:
                circular_pad_positions.setdefault(dcode, []).append(cluster[0])
            elif len(cluster) == 2:
                circular_pad_positions.setdefault(dcode, []).append(cluster[0])

    return {
        'apertures': apertures,
        'pads': pads,
        'pads_by_dcode': dict(pads_by_dcode),
        'circular_pad_positions': circular_pad_positions,
        'polygonal_pads': polygonal_pads,
        'tracks': tracks,
        'regions': regions,
        'g54_blocks': dict(g54_blocks),
    }


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        data = parse_gerber_file(sys.argv[1])
        print(f"Apertures ({len(data['apertures'])}):")
        for dc in sorted(data['apertures']):
            print(f"  {dc}: {data['apertures'][dc]}")
        print(f"Pads (D03): {len(data['pads'])}")
        print(f"Circular pad positions by D-code:")
        for dc in sorted(data['circular_pad_positions']):
            print(f"  {dc}: {len(data['circular_pad_positions'][dc])} positions")
            for x, y in data['circular_pad_positions'][dc]:
                print(f"    ({x:.5f}, {y:.5f})")
        print(f"Polygonal pads by D-code:")
        for dc in sorted(data['polygonal_pads']):
            print(f"  {dc}: {len(data['polygonal_pads'][dc])} polygons")
            for i, poly in enumerate(data['polygonal_pads'][dc]):
                print(f"    polygon {i}: {len(poly)} vertices")
                for x, y in poly:
                    print(f"      ({x:.5f}, {y:.5f})")
        print(f"Tracks: {len(data['tracks'])}")
        print(f"G54 blocks: {len(data['g54_blocks'])}")
        for dc in sorted(data['g54_blocks']):
            n1 = sum(1 for t, _, _ in data['g54_blocks'][dc] if t == 1)
            n2 = sum(1 for t, _, _ in data['g54_blocks'][dc] if t == 2)
            n3 = sum(1 for t, _, _ in data['g54_blocks'][dc] if t == 3)
            print(f"  {dc}: D01={n1} D02={n2} D03={n3}")
    else:
        print("Usage: python3 parse_gerber.py <gerber_file>")
