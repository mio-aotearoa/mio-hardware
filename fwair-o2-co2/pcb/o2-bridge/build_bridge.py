#!/usr/bin/env python3
"""Generate o2-bridge.kicad_pcb, o2-bridge.kicad_sch, and o2-bridge.kicad_sym.

The O2 bridge is a 16.0 x 3.8 x 1.6 mm 2-layer FR4 carrier that flat-solders
onto J1 on the main card F.Cu across the recessed ES1-O2-25-01 U-cutout.
It holds 3x Mill-Max 0627-0-15-15-21-27-10-0 zero-profile press-fit pin
receptacles (1.30 mm finished PTH, 2.54 mm pitch, C / S / R left-to-right
looking down at F.Cu with the sensor inlet facing down).
"""

from __future__ import annotations

import glob
import math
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

CX, CY = 100.0, 100.0
W, H, R = 16.0, 3.8, 0.25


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
    ds.SetBoardThickness(mm(1.6))

    # Nets
    net_map = {}
    for idx, name in enumerate(["", "O2_WE_CELL", "O2_RE", "O2_CE", "GND"]):
        n = pcbnew.NETINFO_ITEM(board, name, idx)
        board.Add(n)
        net_map[name] = n

    # Rounded rectangle outline: 16.0 x 3.8 mm centered at (100, 100), R=0.25 mm
    x0, x1 = CX - W / 2.0, CX + W / 2.0
    y0, y1 = CY - H / 2.0, CY + H / 2.0

    def add_line(ax, ay, bx, by):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetStart(pt(ax, ay))
        s.SetEnd(pt(bx, by))
        board.Add(s)

    def add_arc(cx, cy, r, a0_deg, a1_deg):
        a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
        am = 0.5 * (a0 + a1)
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetArcGeometry(
            pt(cx + r * math.cos(a0), cy + r * math.sin(a0)),
            pt(cx + r * math.cos(am), cy + r * math.sin(am)),
            pt(cx + r * math.cos(a1), cy + r * math.sin(a1)),
        )
        board.Add(s)

    add_line(x0 + R, y0, x1 - R, y0)
    add_arc(x1 - R, y0 + R, R, 270, 360)
    add_line(x1, y0 + R, x1, y1 - R)
    add_arc(x1 - R, y1 - R, R, 0, 90)
    add_line(x1 - R, y1, x0 + R, y1)
    add_arc(x0 + R, y1 - R, R, 90, 180)
    add_line(x0, y1 - R, x0, y0 + R)
    add_arc(x0 + R, y0 + R, R, 180, 270)

    # J1: mating pads to main board J1
    j1 = pcbnew.FootprintLoad(str(LIB_DIR), "O2_Bridge_Edge_Pads_16.0x3.8mm")
    j1.SetFPID(pcbnew.LIB_ID("o2-co2", "O2_Bridge_Edge_Pads_16.0x3.8mm"))
    j1.SetReference("J1")
    j1.SetValue("MAIN_BOARD_PADS")
    j1.SetPosition(pt(CX, CY))
    j1_nets = {"1": "O2_WE_CELL", "2": "O2_RE", "3": "O2_CE", "4": "GND"}
    for pad in j1.Pads():
        pad.SetNet(net_map[j1_nets[pad.GetNumber()]])
    board.Add(j1)

    # J2 (C), J3 (S), J4 (R): Mill-Max 0627-0-15-15-21-27-10-0 at 2.54 mm pitch
    sockets = [
        ("J2", -2.54, "O2_CE"),
        ("J3", 0.00, "O2_WE_CELL"),
        ("J4", +2.54, "O2_RE"),
    ]
    for ref, dx, net_name in sockets:
        fp = pcbnew.FootprintLoad(str(LIB_DIR), "MillMax_0627_0_15_15_21_27_10_0")
        fp.SetFPID(pcbnew.LIB_ID("o2-co2", "MillMax_0627_0_15_15_21_27_10_0"))
        fp.SetReference(ref)
        fp.SetValue("0627-0-15-15-21-27-10-0")
        fp.SetPosition(pt(CX + dx, CY))
        for pad in fp.Pads():
            pad.SetNet(net_map[net_name])
        board.Add(fp)

    def add_track(ax, ay, bx, by, w, layer, net_name):
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(pt(ax, ay))
        tr.SetEnd(pt(bx, by))
        tr.SetWidth(mm(w))
        tr.SetLayer(layer)
        tr.SetNet(net_map[net_name])
        board.Add(tr)

    # Route O2_CE (C) along top on F.Cu (Y = 98.55, clears J3/J4 pads at Y>=99.05 by 0.375 mm)
    add_track(CX - 2.54, CY, CX - 2.54, CY - 1.45, 0.25, pcbnew.F_Cu, "O2_CE")
    add_track(CX - 2.54, CY - 1.45, CX + 6.95, CY - 1.45, 0.25, pcbnew.F_Cu, "O2_CE")
    add_track(CX + 6.95, CY - 1.45, CX + 7.25, CY - 1.20, 0.25, pcbnew.F_Cu, "O2_CE")

    # Route O2_RE (R) straight right on F.Cu
    add_track(CX + 2.54, CY, CX + 7.25, CY, 0.25, pcbnew.F_Cu, "O2_RE")

    # Route O2_WE_CELL (S) along bottom on B.Cu (Y = 101.45, clears J4 pad at Y<=100.95 by 0.375 mm)
    add_track(CX, CY, CX, CY + 1.45, 0.25, pcbnew.B_Cu, "O2_WE_CELL")
    add_track(CX, CY + 1.45, CX + 6.95, CY + 1.45, 0.25, pcbnew.B_Cu, "O2_WE_CELL")
    add_track(CX + 6.95, CY + 1.45, CX + 7.25, CY + 1.20, 0.25, pcbnew.B_Cu, "O2_WE_CELL")

    # Silkscreen pin labels cleanly away from all pads
    for txt, tx, ty in (("C", CX - 4.4, CY), ("R", CX + 4.3, CY - 1.0), ("S", CX + 4.3, CY + 1.0)):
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
        ("J1", "MAIN_BOARD_PADS", "o2-co2:O2_Bridge_Edge_Pads_16.0x3.8mm", False, False, "",
         [("1", "O2_WE_CELL"), ("2", "O2_RE"), ("3", "O2_CE"), ("4", "GND")]),
        ("J2", "0627-0-15-15-21-27-10-0", "o2-co2:MillMax_0627_0_15_15_21_27_10_0", True, True, "Mill-Max 0627-0-15-15-21-27-10-0",
         [("1", "O2_CE")]),
        ("J3", "0627-0-15-15-21-27-10-0", "o2-co2:MillMax_0627_0_15_15_21_27_10_0", True, True, "Mill-Max 0627-0-15-15-21-27-10-0",
         [("1", "O2_WE_CELL")]),
        ("J4", "0627-0-15-15-21-27-10-0", "o2-co2:MillMax_0627_0_15_15_21_27_10_0", True, True, "Mill-Max 0627-0-15-15-21-27-10-0",
         [("1", "O2_RE")]),
    ]

    def lib_sym(ref, val, fp, in_bom, in_pos, mpn, pins, prefixed=True):
        sym_name = f"o2-bridge:{ref}" if prefixed else ref
        hh = max(2.54, len(pins) * 1.27 + 1.27)
        lines = [
            f'\t\t(symbol "{sym_name}"',
            "\t\t\t(pin_numbers)" if len(pins) > 1 else "\t\t\t(pin_numbers (hide yes))",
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
        '\t\t(title "ES1-O2-25-01 Recessed Socket Bridge")',
        '\t\t(date "2026-12-24")',
        '\t\t(rev "Rev A")',
        '\t\t(company "fwair")',
        "\t)",
        "\t(lib_symbols",
    ]
    for p in parts:
        out.append(lib_sym(*p, prefixed=True))
    out.append("\t)")

    placements = {"J1": (101.60, 76.20), "J2": (165.10, 50.80), "J3": (165.10, 76.20), "J4": (165.10, 101.60)}
    for ref, val, fp, in_bom, in_pos, mpn, pins in parts:
        ix, iy = placements[ref]
        top_y = (len(pins) - 1) * 1.27
        for i, (num, net) in enumerate(pins):
            px, py = ix - 7.62, iy - (top_y - i * 2.54)
            wx, wy = px - 2.54, py
            out.append(
                f'\t(wire (pts (xy {px:.2f} {py:.2f}) (xy {wx:.2f} {wy:.2f})) '
                f'(stroke (width 0) (type default)) (uuid "{uid(f"w:{ref}:{num}")}"))'
            )
            out.append(
                f'\t(global_label "{net}" (shape passive) (at {wx:.2f} {wy:.2f} 180) (fields_autoplaced yes) '
                f'(effects (font (size 1.27 1.27)) (justify right bottom)) (uuid "{uid(f"l:{ref}:{num}")}"))'
            )
    for ref, val, fp, in_bom, in_pos, mpn, pins in parts:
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
