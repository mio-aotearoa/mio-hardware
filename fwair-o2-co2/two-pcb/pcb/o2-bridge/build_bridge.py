#!/usr/bin/env python3
"""Generate o2-bridge.kicad_pcb, o2-bridge.kicad_sch, and o2-bridge.kicad_sym.

The O2 bridge is a 0.60 mm thick 2-layer FR4 carrier (16.0 mm wing span,
stepped 8.4 x 6.0 mm center island) that flat-solders onto J1 on the main card
F.Cu across the recessed ES1-O2-25-01 U-cutout.

It carries one JLCPCB in-stock Harwin M50-3150542 (LCSC C6293298) 1.27 mm 2x5P
low-profile H=2.20 mm dual-entry / bottom-entry SMD female header (alt: GCT
BD050 / Taobao "1.27 2*5P 双排 贴片排母 塑高2.1mm 下插"). Using pins 1, 5, and 9
of Row 1 gives the exact 2.54 mm C / S / R pitch for the ES1-O2-25-01 (D0.40 mm
pins) entering from underneath through three D0.58 mm NPTH clearance holes,
aligned by two D0.70 mm locating-peg NPTH holes at X = +/-1.905 mm, Y = 0.
"""

from __future__ import annotations

import glob
import sys
import uuid
from pathlib import Path

for pat in ("/nix/store/*kicad-base-10.*/lib/python3.14/site-packages",):
    for p in sorted(glob.glob(pat)):
        if p not in sys.path:
            sys.path.append(p)

import pcbnew

HERE = Path(__file__).resolve().parent
LIB_DIR = HERE.parent / "o2-co2.pretty"
PCB_OUT = HERE / "o2-bridge.kicad_pcb"
SCH_OUT = HERE / "o2-bridge.kicad_sch"
SYM_OUT = HERE / "o2-bridge.kicad_sym"
ROOT_UUID = "2d8c6f53-0a71-4e4b-9f28-6b3d5e0c7a01"
UUID_NS = uuid.UUID("2d8c6f53-0a71-4e4b-9f28-6b3d5e0c7a02")

# Wing centerline origin (maps to main board J1 at KiCad (139.45, 146.10))
CX, CY = 100.0, 100.0
# Center header island: X = -4.20..+4.20 (8.40 mm), Y = -2.35..+3.65 (6.00 mm)
# Left/right wing arms: X = -8.00..-4.20 and +4.20..+8.00, Y = -1.90..+1.90 (3.80 mm)


def uid(key: str) -> str:
    return str(uuid.uuid5(UUID_NS, key))


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x), mm(y))


def build_pcb() -> None:
    board = pcbnew.NewBoard(str(PCB_OUT))
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.SetBoardThickness(mm(0.6))

    # Nets
    net_map = {}
    for idx, name in enumerate(["", "O2_WE_CELL", "O2_RE", "O2_CE", "GND"]):
        n = pcbnew.NETINFO_ITEM(board, name, idx)
        board.Add(n)
        net_map[name] = n

    # Stepped outline (clean polygon, all corners routed with standard cutter)
    outline = [
        (CX - 8.00, CY - 1.90),
        (CX - 4.20, CY - 1.90),
        (CX - 4.20, CY - 2.35),
        (CX + 4.20, CY - 2.35),
        (CX + 4.20, CY - 1.90),
        (CX + 8.00, CY - 1.90),
        (CX + 8.00, CY + 1.90),
        (CX + 4.20, CY + 1.90),
        (CX + 4.20, CY + 3.65),
        (CX - 4.20, CY + 3.65),
        (CX - 4.20, CY + 1.90),
        (CX - 8.00, CY + 1.90),
    ]
    for i in range(len(outline)):
        ax, ay = outline[i]
        bx, by = outline[(i + 1) % len(outline)]
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetStart(pt(ax, ay))
        s.SetEnd(pt(bx, by))
        board.Add(s)

    # J1: mating pads to main board J1 (exact 1:1 match on wing arms)
    j1 = pcbnew.FootprintLoad(str(LIB_DIR), "O2_Bridge_Edge_Pads_16.0x3.8mm")
    j1.SetFPID(pcbnew.LIB_ID("o2-co2", "O2_Bridge_Edge_Pads_16.0x3.8mm"))
    j1.SetReference("J1")
    j1.SetValue("MAIN_BOARD_PADS")
    j1.SetPosition(pt(CX, CY))
    j1_nets = {"1": "O2_WE_CELL", "2": "O2_RE", "3": "O2_CE", "4": "GND"}
    for pad in j1.Pads():
        pad.SetNet(net_map[j1_nets[pad.GetNumber()]])
    board.Add(j1)

    # J2: Harwin M50-3150542 (LCSC C6293298) 1.27mm 2x5P H=2.20mm bottom-entry SMD header
    # Placed at (CX, CY + 0.635) so Row 1 NPTH holes sit on exact CY (100.00):
    #   Pin 1 (-2.54, 100.00) = C (O2_CE)
    #   Pin 5 ( 0.00, 100.00) = S (O2_WE_CELL)
    #   Pin 9 (+2.54, 100.00) = R (O2_RE)
    #   Locating pegs (D0.70 NPTH) sit at (CX +/- 1.905, CY + 0.635)
    j2 = pcbnew.FootprintLoad(str(LIB_DIR), "PinSocket_2x05_P1.27mm_H2.15_BottomEntry_SMD")
    j2.SetFPID(pcbnew.LIB_ID("o2-co2", "PinSocket_2x05_P1.27mm_H2.15_BottomEntry_SMD"))
    j2.SetReference("J2")
    j2.SetValue("M50-3150542")
    j2.SetPosition(pt(CX, CY + 0.635))
    j2_nets = {"1": "O2_CE", "5": "O2_WE_CELL", "9": "O2_RE"}
    for pad in j2.Pads():
        num = pad.GetNumber()
        if num in j2_nets:
            pad.SetNet(net_map[j2_nets[num]])
    board.Add(j2)

    def add_track(ax, ay, bx, by, w, layer, net_name):
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(pt(ax, ay))
        tr.SetEnd(pt(bx, by))
        tr.SetWidth(mm(w))
        tr.SetLayer(layer)
        tr.SetNet(net_map[net_name])
        board.Add(tr)

    def add_via(vx, vy, net_name):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(vx, vy))
        v.SetWidth(mm(0.55))
        v.SetDrill(mm(0.30))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net_map[net_name])
        board.Add(v)

    # Active SMD pad centers on F.Cu are at Y = CY + 0.635 - 1.950 = CY - 1.315:
    #   Pin 1 (O2_CE):      (CX - 2.54, CY - 1.315)
    #   Pin 5 (O2_WE_CELL): (CX + 0.00, CY - 1.315)
    #   Pin 9 (O2_RE):      (CX + 2.54, CY - 1.315)
    # J1 right wing pads (PTH on F.Cu & B.Cu):
    #   J1.3 (O2_CE):       (CX + 7.25, CY - 1.20)
    #   J1.2 (O2_RE):       (CX + 7.25, CY + 0.00)
    #   J1.1 (O2_WE_CELL):  (CX + 7.25, CY + 1.20)

    # 1. O2_RE (Pin 9 -> J1.2): direct on F.Cu, zero vias
    add_track(CX + 2.54, CY - 1.315, CX + 4.80, CY - 1.315, 0.25, pcbnew.F_Cu, "O2_RE")
    add_track(CX + 4.80, CY - 1.315, CX + 6.115, CY + 0.00, 0.25, pcbnew.F_Cu, "O2_RE")
    add_track(CX + 6.115, CY + 0.00, CX + 7.25, CY + 0.00, 0.25, pcbnew.F_Cu, "O2_RE")

    # 2. O2_CE (Pin 1 -> via -> B.Cu along Y = CY - 1.20 -> J1.3)
    # Via at (CX - 3.60, CY - 1.315) clears Pin 1, Hole C, and Left Peg cleanly
    add_track(CX - 2.54, CY - 1.315, CX - 3.60, CY - 1.315, 0.25, pcbnew.F_Cu, "O2_CE")
    add_via(CX - 3.60, CY - 1.315, "O2_CE")
    add_track(CX - 3.60, CY - 1.315, CX - 3.485, CY - 1.20, 0.25, pcbnew.B_Cu, "O2_CE")
    add_track(CX - 3.485, CY - 1.20, CX + 7.25, CY - 1.20, 0.25, pcbnew.B_Cu, "O2_CE")

    # 3. O2_WE_CELL (Pin 5 -> F.Cu escape between Pad 3 & Pad 5, clearing Hole S and
    #    Left Peg (CX - 1.905, CY + 0.635) -> via at (CX - 0.65, CY + 1.05) -> B.Cu at
    #    Y = CY + 1.45 clearing Right Peg (CX + 1.905, CY + 0.635) -> J1.1)
    add_track(CX + 0.00, CY - 1.315, CX - 0.30, CY - 0.70, 0.15, pcbnew.F_Cu, "O2_WE_CELL")
    add_track(CX - 0.30, CY - 0.70, CX - 0.65, CY - 0.35, 0.15, pcbnew.F_Cu, "O2_WE_CELL")
    add_track(CX - 0.65, CY - 0.35, CX - 0.65, CY + 1.05, 0.15, pcbnew.F_Cu, "O2_WE_CELL")
    add_via(CX - 0.65, CY + 1.05, "O2_WE_CELL")
    add_track(CX - 0.65, CY + 1.05, CX - 0.25, CY + 1.45, 0.25, pcbnew.B_Cu, "O2_WE_CELL")
    add_track(CX - 0.25, CY + 1.45, CX + 3.20, CY + 1.45, 0.25, pcbnew.B_Cu, "O2_WE_CELL")
    add_track(CX + 3.20, CY + 1.45, CX + 3.45, CY + 1.20, 0.25, pcbnew.B_Cu, "O2_WE_CELL")
    add_track(CX + 3.45, CY + 1.20, CX + 7.25, CY + 1.20, 0.25, pcbnew.B_Cu, "O2_WE_CELL")

    # Silkscreen markings well outside all pads
    for txt, tx, ty in (("O2", CX - 5.3, CY), ("CSR", CX + 5.1, CY)):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(pt(tx, ty))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        t.SetTextThickness(mm(0.15))
        board.Add(t)

    pcbnew.SaveBoard(str(PCB_OUT), board)
    print(f"Wrote {PCB_OUT}")


def build_schematic() -> None:
    def prop(name, val, x, y, hide=False):
        h = " (hide yes)" if hide else ""
        return (
            f'(property "{name}" "{val}" (at {x:.2f} {y:.2f} 0) (show_name no) '
            f'(do_not_autoplace no){h} (effects (font (size 1.27 1.27))))'
        )

    parts = [
        ("J1", "MAIN_BOARD_PADS", "o2-co2:O2_Bridge_Edge_Pads_16.0x3.8mm", False, False, "", "",
         [("1", "O2_WE_CELL"), ("2", "O2_RE"), ("3", "O2_CE"), ("4", "GND")]),
        ("J2", "M50-3150542", "o2-co2:PinSocket_2x05_P1.27mm_H2.15_BottomEntry_SMD", True, True,
         "Harwin M50-3150542", "C6293298",
         [("1", "O2_CE"), ("2", ""), ("3", ""), ("4", ""), ("5", "O2_WE_CELL"),
          ("6", ""), ("7", ""), ("8", ""), ("9", "O2_RE"), ("10", "")]),
    ]

    def lib_sym(ref, val, fp, in_bom, in_pos, mpn, lcsc, pins, prefixed=True):
        sym_name = f"o2-bridge:{ref}" if prefixed else ref
        hh = max(2.54, len(pins) * 1.27 + 1.27)
        lines = [
            f'\t\t(symbol "{sym_name}"',
            "\t\t\t(pin_numbers)",
            "\t\t\t(pin_names (offset 1.016) (hide yes))",
            "\t\t\t(exclude_from_sim no)",
            f"\t\t\t(in_bom {'yes' if in_bom else 'no'})",
            "\t\t\t(on_board yes)",
            f"\t\t\t(in_pos_files {'yes' if in_pos else 'no'})",
            "\t\t\t(duplicate_pin_numbers_are_jumpers no)",
            "\t\t\t" + prop("Reference", "J", 0, hh + 1.27),
            "\t\t\t" + prop("Value", val, 0, -hh - 1.27),
            "\t\t\t" + prop("Footprint", fp, 0, 0, True),
            "\t\t\t" + prop("Datasheet", "", 0, 0, True),
            "\t\t\t" + prop("Description", "", 0, 0, True),
            "\t\t\t" + prop("MPN", mpn, 0, 0, True),
            "\t\t\t" + prop("LCSC", lcsc, 0, 0, True),
            f'\t\t\t(symbol "{ref}_0_1"',
            f"\t\t\t\t(rectangle (start -5.08 {-hh:.2f}) (end 5.08 {hh:.2f}) (stroke (width 0.254) (type default)) (fill (type none)))",
            "\t\t\t)",
            f'\t\t\t(symbol "{ref}_1_1"',
        ]
        top_y = (len(pins) - 1) * 1.27
        for i, (num, _net) in enumerate(pins):
            py = top_y - i * 2.54
            lines.append(
                f'\t\t\t\t(pin passive line (at -7.62 {py:.2f} 0) (length 2.54) '
                f'(name "~" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))'
            )
        lines.append("\t\t\t)")
        lines.append("\t\t\t(embedded_fonts no)")
        lines.append("\t\t)")
        return "\n".join(lines)

    out = [
        "(kicad_sch",
        "\t(version 20260306)",
        '\t(generator "eeschema")',
        '\t(generator_version "10.0")',
        f'\t(uuid "{ROOT_UUID}")',
        '\t(paper "A4")',
        "\t(title_block",
        '\t\t(title "ES1-O2-25-01 Recessed Socket Bridge (1.27mm Bottom-Entry)")',
        '\t\t(date "2026-12-24")',
        '\t\t(rev "Rev B")',
        '\t\t(company "fwair")',
        "\t)",
        "\t(lib_symbols",
    ]
    for p in parts:
        out.append(lib_sym(*p, prefixed=True))
    out.append("\t)")

    placements = {"J1": (101.60, 76.20), "J2": (165.10, 76.20)}
    for ref, val, fp, in_bom, in_pos, mpn, lcsc, pins in parts:
        ix, iy = placements[ref]
        top_y = (len(pins) - 1) * 1.27
        for i, (num, net) in enumerate(pins):
            px, py = ix - 7.62, iy - (top_y - i * 2.54)
            if net:
                wx, wy = px - 2.54, py
                out.append(
                    f'\t(wire (pts (xy {px:.2f} {py:.2f}) (xy {wx:.2f} {wy:.2f})) '
                    f'(stroke (width 0) (type default)) (uuid "{uid(f"w:{ref}:{num}")}"))'
                )
                out.append(
                    f'\t(global_label "{net}" (shape passive) (at {wx:.2f} {wy:.2f} 180) (fields_autoplaced yes) '
                    f'(effects (font (size 1.27 1.27)) (justify right bottom)) (uuid "{uid(f"l:{ref}:{num}")}"))'
                )
            else:
                out.append(f'\t(no_connect (at {px:.2f} {py:.2f}) (uuid "{uid(f"nc:{ref}:{num}")}"))')
    for ref, val, fp, in_bom, in_pos, mpn, lcsc, pins in parts:
        ix, iy = placements[ref]
        hh = max(2.54, len(pins) * 1.27 + 1.27)
        out.extend([
            "\t(symbol",
            f'\t\t(lib_id "o2-bridge:{ref}")',
            f"\t\t(at {ix:.2f} {iy:.2f} 0)",
            "\t\t(unit 1)",
            "\t\t(body_style 1)",
            "\t\t(exclude_from_sim no)",
            f"\t\t(in_bom {'yes' if in_bom else 'no'})",
            "\t\t(on_board yes)",
            f"\t\t(in_pos_files {'yes' if in_pos else 'no'})",
            "\t\t(dnp no)",
            f'\t\t(uuid "{uid(f"s:{ref}")}")',
            "\t\t" + prop("Reference", ref, ix, iy - hh - 2.54),
            "\t\t" + prop("Value", val, ix, iy + hh + 2.54),
            "\t\t" + prop("Footprint", fp, ix, iy, True),
            "\t\t" + prop("Datasheet", "", ix, iy, True),
            "\t\t" + prop("Description", "", ix, iy, True),
            "\t\t" + prop("MPN", mpn, ix, iy, True),
            "\t\t" + prop("LCSC", lcsc, ix, iy, True),
        ])
        for num, _net in pins:
            out.append(f'\t\t(pin "{num}" (uuid "{uid(f"p:{ref}:{num}")}"))')
        out.extend([
            "\t\t(instances",
            '\t\t\t(project "o2-bridge"',
            f'\t\t\t\t(path "/{ROOT_UUID}"',
            f'\t\t\t\t\t(reference "{ref}")',
            "\t\t\t\t\t(unit 1)",
            "\t\t\t\t)",
            "\t\t\t)",
            "\t\t)",
            "\t)",
        ])
    out.extend(['\t(sheet_instances (path "/" (page "1")))', "\t(embedded_fonts no)", ")"])
    SCH_OUT.write_text("\n".join(out) + "\n")

    sym_lines = [
        "(kicad_symbol_lib",
        "\t(version 20241209)",
        '\t(generator "build_bridge.py")',
        '\t(generator_version "10.0")',
    ]
    for p in parts:
        sym_lines.append(lib_sym(*p, prefixed=False))
    sym_lines.append(")")
    SYM_OUT.write_text("\n".join(sym_lines) + "\n")
    print(f"Wrote {SCH_OUT} and {SYM_OUT}")


if __name__ == "__main__":
    build_pcb()
    build_schematic()
