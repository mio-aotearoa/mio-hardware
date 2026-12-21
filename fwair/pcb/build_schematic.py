#!/usr/bin/env python3
"""Build fwair-21voc-card.kicad_sch from the routed KiCad board.

Run with a Python that can import KiCad 10's pcbnew module:

    PYTHONPATH=/nix/store/.../kicad-base-10.0.9/lib/python3.14/site-packages \
        python3 fwair/pcb/build_schematic.py

Every board footprint becomes a symbol with one schematic pin per unique pad
number.  Pins with a board net get a global label with that exact net name;
pins without a net get a no-connect flag.  The generated schematic therefore
contains the same components and pin-to-net connections as the routed board.
The separately installed 21VOC module is shown on the schematic and excluded
from the carrier PCB and fabrication lists.
"""

from __future__ import annotations

import glob
import math
import sys
import uuid
from pathlib import Path

try:
    import pcbnew
except ModuleNotFoundError:
    candidates = glob.glob("/nix/store/*kicad-base-10.0.9/lib/python3.14/site-packages")
    if not candidates:
        raise
    sys.path.insert(0, candidates[0])
    import pcbnew

BOARD = Path(__file__).with_name("fwair-21voc-card.kicad_pcb")
OUT = Path(__file__).with_name("fwair-21voc-card.kicad_sch")
LIB_OUT = Path(__file__).with_name("fwair-21voc-card.kicad_sym")
ROOT_UUID = "a4c1e8d2-7b3f-4c55-9e21-2d6f8a0b1c34"

LCSC = {
    "U1": "C41378174",
    "U2": "C23380830",
    "L1": "C42411119",
    "Y1": "C20625731",
    "P1": "C134082",
    "D1": "C85364",
    "D2": "C2286",
}
for _ref in ("C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C22"):
    LCSC[_ref] = "C60474"
for _ref in ("C5", "C6"):
    LCSC[_ref] = "C325464"
for _ref in ("C1", "C2", "C3", "C4"):
    LCSC[_ref] = "C6119770"
LCSC["C7"] = "C380331"
for _ref in ("C20", "C21"):
    LCSC[_ref] = "C1548"
for _ref in ("R2", "R3"):
    LCSC[_ref] = "C25100"
LCSC["R4"] = "C25105"
for _ref in ("R1", "R6"):
    LCSC[_ref] = "C25905"
for _ref in ("R5", "R7", "R8"):
    LCSC[_ref] = "C11702"
LCSC["R9"] = "C17168"


def new_uuid() -> str:
    return str(uuid.uuid4())


def fnum(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".")


def effect(size: float = 1.27, justify: str = "") -> str:
    j = f" (justify {justify})" if justify else ""
    return f"(effects (font (size {size} {size})){j})"


def prop_block(name: str, value: str, x: float, y: float, hide: bool = False) -> str:
    h = " (hide yes)" if hide else ""
    return (
        f'(property "{name}" "{value}" (at {fnum(x)} {fnum(y)} 0) (show_name no)'
        f" (do_not_autoplace no){h} {effect()})"
    )


class SymbolInfo:
    def __init__(self, ref: str, value: str, footprint: str, pins: list[tuple[str, str]], in_bom: bool):
        self.ref = ref
        self.value = value
        self.footprint = footprint
        self.pins = pins  # (pin number, net name; empty = unconnected)
        self.in_bom = in_bom
        self.on_board = True
        self.in_pos_files = ref != "J3"
        self.lib_id = f"fwair:{ref}"
        self.description = ""
        self.half_w = 7.62
        self.pin_len = 2.54
        self.rows = max(1, math.ceil(len(pins) / 2))
        self.y_step = 5.08 if ref == "J3" else 2.54
        self.top_y = (self.rows - 1) * self.y_step / 2
        self.half_h = max(2.54, self.rows * self.y_step / 2 + 1.27)
        self.pin_pos: dict[str, tuple[float, float, int]] = {}
        left_count = math.ceil(len(pins) / 2)
        for idx, (num, _net) in enumerate(pins):
            if idx < left_count:
                row = idx
                y = self.top_y - row * self.y_step
                self.pin_pos[num] = (-(self.half_w + self.pin_len), y, 0)
            else:
                row = idx - left_count
                y = (left_count - 1) * self.y_step / 2 - row * self.y_step
                self.pin_pos[num] = ((self.half_w + self.pin_len), y, 180)

    def lib_symbol(self) -> str:
        lines = [f'\t\t(symbol "{self.lib_id}"']
        lines.append("\t\t\t(pin_numbers (hide yes))" if len(self.pins) <= 2 else "\t\t\t(pin_numbers)")
        lines.append("\t\t\t(pin_names (offset 1.016) (hide yes))")
        lines.append("\t\t\t(exclude_from_sim no)")
        lines.append(f"\t\t\t(in_bom {'yes' if self.in_bom else 'no'})")
        lines.append("\t\t\t(on_board yes)")
        lines.append(f"\t\t\t(in_pos_files {'yes' if self.in_pos_files else 'no'})")
        lines.append("\t\t\t(duplicate_pin_numbers_are_jumpers no)")
        lines.append(prop_block("Reference", "U" if len(self.pins) > 2 else "R", 0, self.half_h + 1.27))
        lines.append(prop_block("Value", self.value, 0, -self.half_h - 1.27))
        lines.append(prop_block("Footprint", self.footprint, 0, 0, hide=True))
        lines.append(prop_block("Datasheet", "", 0, 0, hide=True))
        lines.append(prop_block("Description", "", 0, 0, hide=True))
        lines.append(prop_block("LCSC", LCSC.get(self.ref, ""), 0, 0, hide=True))
        lines.append(f'\t\t\t(symbol "{self.ref}_0_1"')
        lines.append(
            f"\t\t\t\t(rectangle (start {fnum(-self.half_w)} {fnum(-self.half_h)}) "
            f"(end {fnum(self.half_w)} {fnum(self.half_h)}) "
            "(stroke (width 0.254) (type default)) (fill (type none)))"
        )
        lines.append("\t\t\t)")
        if self.pins:
            lines.append(f'\t\t\t(symbol "{self.ref}_1_1"')
            for num, _net in self.pins:
                x, y, angle = self.pin_pos[num]
                lines.append(
                    f"\t\t\t\t(pin passive line (at {fnum(x)} {fnum(y)} {angle}) "
                    f"(length {fnum(self.pin_len)}) "
                    f'(name "~" {effect()}) '
                    f'(number "{num}" {effect()}))'
                )
            lines.append("\t\t\t)")
        lines.append("\t\t\t(embedded_fonts no)")
        lines.append("\t\t)")
        return "\n".join(lines)


class SensorModule(SymbolInfo):
    # Positions and IDs are defined looking at the face with the sensing can.
    # The PDF's numbered pins describe the separate through-hole row.
    edge_pads = (
        ("A1", "TXD", "SENSOR_TX"), ("A2", "VCC", "SENSOR_VCC"),
        ("A3", "NC", ""), ("A4", "NC", ""),
        ("B1", "RXD", "SENSOR_RX"), ("B2", "NC", ""),
        ("B3", "NC", ""), ("B4", "GND", "GND"),
    )

    def __init__(self, facing_up: bool):
        face = "Up" if facing_up else "Down"
        super().__init__("U3", f"21VOC (can {face.lower()})", "",
                         [(num, net) for num, _, net in self.edge_pads], False)
        self.lib_id = f"fwair:21VOC_Edge_{face}"
        self.description = f"21VOC castellated edge contacts, sensing can facing {face.lower()}"
        self.on_board = False
        self.in_pos_files = False
        self.half_h = 10.16
        self.pin_len = 2.54
        self.flip = 1 if facing_up else -1
        for i, (num, _, _) in enumerate(self.edge_pads):
            top = num.startswith("A")
            x = (-6.35 + 5.08 * (i % 4)) * self.flip
            y = self.half_h + self.pin_len
            self.pin_pos[num] = (x, y if top else -y, 270 if top else 90)

    def lib_symbol(self) -> str:
        name = self.lib_id.split(":")[1]
        # The pad centers are shared by the pin anchors and the castellations
        # drawn into the upper and lower edges of the module silhouette.
        pad_centers = [self.pin_pos[num][0] * self.flip for num, _, _ in self.edge_pads[:4]]
        top_edge = [(x + dx, self.half_h - dip) for x in pad_centers
                    for dx, dip in [(-0.89, 0), (-0.63, 0.63), (0, 0.89), (0.63, 0.63), (0.89, 0)]]
        bottom_edge = [(x, -y) for x, y in reversed(top_edge)]
        outline = [
            (-16.51, -10.16), (-16.51, 10.16), *top_edge, (13.97, 10.16),
            (13.97, 8.89), (16.51, 8.89), (16.51, 3.81), (11.43, 3.81),
            (11.43, 1.27), (16.51, 1.27), (16.51, -10.16), *bottom_edge, (-16.51, -10.16),
        ]
        points = " ".join(f"(xy {fnum(x * self.flip)} {fnum(y)})" for x, y in outline)
        lines = [
            f'\t\t(symbol "{self.lib_id}"',
            "\t\t\t(pin_names (offset 0) (hide yes))",
            "\t\t\t(exclude_from_sim yes) (in_bom no) (on_board no) (in_pos_files no)",
            prop_block("Reference", "U", -3.81, 1.27),
            prop_block("Value", self.value, -3.81, -1.27),
            prop_block("Footprint", "", 0, 0, hide=True),
            prop_block("Datasheet", "", 0, 0, hide=True),
            prop_block("Description", self.description, 0, 0, hide=True),
            f'\t\t\t(symbol "{name}_0_1"',
            f"\t\t\t\t(polyline (pts {points}) (stroke (width 0.254) (type default)) (fill (type none)))",
        ]
        if self.flip == 1:
            lines.extend([
                "\t\t\t\t(rectangle (start 10.16 -8.89) (end 15.24 -3.81)"
                " (stroke (width 0.1524) (type default)) (fill (type none)))",
                "\t\t\t\t(circle (center 12.7 -6.35) (radius 0.508)"
                " (stroke (width 0.1524) (type default)) (fill (type none)))",
            ])
        for y in (-7.62, 7.62):
            lines.append(
                f"\t\t\t\t(circle (center {fnum(-13.97 * self.flip)} {fnum(y)}) (radius 0.762)"
                " (stroke (width 0.1524) (type default)) (fill (type none)))"
            )
        for num, label, _ in self.edge_pads:
            x, y, _ = self.pin_pos[num]
            lines.append(f'\t\t\t\t(text "{label}" (at {fnum(x)} {fnum(y * 0.6)} 0) {effect(1.016)})')
        lines.append("\t\t\t)")
        lines.append(f'\t\t\t(symbol "{name}_1_1"')
        for num, label, net in self.edge_pads:
            x, y, angle = self.pin_pos[num]
            # Use passive terminals for the hand-wired interface, matching the
            # PCB-derived net labels and the other end of the wire at J3.
            pin_type = "passive" if net else "no_connect"
            lines.append(
                f"\t\t\t\t(pin {pin_type} line (at {fnum(x)} {fnum(y)} {angle})"
                f' (length 2.54) (name "{label}" {effect()}) (number "{num}" {effect(0.889)}))'
            )
        lines.extend(["\t\t\t)", "\t\t\t(embedded_fonts no)", "\t\t)"])
        return "\n".join(lines)


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    footprints = sorted(board.GetFootprints(), key=lambda fp: fp.GetReference())

    symbols: list[SymbolInfo] = []
    for fp in footprints:
        ref = fp.GetReference()
        value = fp.GetValue()
        fpid = fp.GetFPID()
        footprint = f"{fpid.GetLibNickname()}:{fpid.GetLibItemName()}"
        pin_nets: dict[str, str] = {}
        for pad in fp.Pads():
            num = pad.GetNumber()
            if not num:
                continue
            net = pad.GetNetname()
            if num in pin_nets and pin_nets[num] and net and pin_nets[num] != net:
                raise SystemExit(f"conflicting nets on {ref} pad {num}")
            pin_nets.setdefault(num, "")
            if net:
                pin_nets[num] = net
        pins = list(pin_nets.items())
        in_bom = not (ref.startswith("TP_") or ref in {"J3", "H1", "H2"})
        symbols.append(SymbolInfo(ref, value, footprint, pins, in_bom))
    sensor = SensorModule(facing_up=True)
    symbols.append(sensor)

    # Place U1 in the left-center area and the other parts in a grid on the right.
    # All instance positions and symbol pin offsets are on the 1.27 mm grid.
    u1 = next((s for s in symbols if s.ref == "U1"), None)
    other = [s for s in symbols if s.ref not in {"U1", "J3", sensor.ref}]
    placements: dict[str, tuple[float, float]] = {}
    if u1:
        placements["U1"] = (149.86, 209.55)
    for i, sym in enumerate(other):
        # Keep the original grid positions after the two former connector slots.
        if i >= 26:
            i += 2
        col = i // 13
        row = i % 13
        placements[sym.ref] = (309.88 + col * 69.85, 25.4 + row * 27.94)
    placements["J3"] = (241.3, 147.32)
    placements[sensor.ref] = (241.3, 101.6)

    out = []
    out.append("(kicad_sch")
    out.append("\t(version 20260306)")
    out.append('\t(generator "eeschema")')
    out.append('\t(generator_version "10.0")')
    out.append(f'\t(uuid "{ROOT_UUID}")')
    out.append('\t(paper "A2")')
    out.append("\t(title_block")
    out.append('\t\t(title "fwair 21VOC Expansion Card")')
    out.append('\t\t(date "2026-12-21")')
    out.append('\t\t(rev "Rev A")')
    out.append('\t\t(company "fwair")')
    out.append('\t\t(comment 1 "Carrier netlist plus one hand-wired 21VOC module")')
    out.append('\t\t(comment 2 "See placement-plan.md for mounting and fab notes")')
    out.append("\t)")
    out.append("\t(lib_symbols")
    for sym in symbols:
        out.append(sym.lib_symbol())
    out.append("\t)")

    # Global labels, wires and no-connect flags.
    label_directions = {
        0: (-2.54, 0, 180, "right bottom"),
        90: (0, 2.54, 90, "right bottom"),
        180: (2.54, 0, 0, "left bottom"),
        270: (0, -2.54, 270, "left bottom"),
    }
    for sym in symbols:
        ix, iy = placements[sym.ref]
        for num, net in sym.pins:
            lx, ly, angle = sym.pin_pos[num]
            px = ix + lx
            py = iy - ly
            if net:
                dx, dy, rotation, justify = label_directions[angle]
                wx, wy = px + dx, py + dy
                out.append(
                    f'\t(wire (pts (xy {fnum(px)} {fnum(py)}) (xy {fnum(wx)} {fnum(wy)})) '
                    f'(stroke (width 0) (type default)) (uuid "{new_uuid()}"))'
                )
                out.append(
                    f'\t(global_label "{net}" (shape passive) (at {fnum(wx)} {fnum(wy)} {rotation}) '
                    f'(fields_autoplaced yes) {effect(justify=justify)} (uuid "{new_uuid()}"))'
                )
            else:
                out.append(f'\t(no_connect (at {fnum(px)} {fnum(py)}) (uuid "{new_uuid()}"))')

    # Symbol instances.
    for sym in symbols:
        ix, iy = placements[sym.ref]
        out.append("\t(symbol")
        out.append(f'\t\t(lib_id "{sym.lib_id}")')
        out.append(f"\t\t(at {fnum(ix)} {fnum(iy)} 0)")
        out.append("\t\t(unit 1)")
        out.append("\t\t(body_style 1)")
        out.append(f"\t\t(exclude_from_sim {'no' if sym.on_board else 'yes'})")
        out.append(f"\t\t(in_bom {'yes' if sym.in_bom else 'no'})")
        out.append(f"\t\t(on_board {'yes' if sym.on_board else 'no'})")
        out.append(f"\t\t(in_pos_files {'yes' if sym.in_pos_files else 'no'})")
        out.append("\t\t(dnp no)")
        out.append(f'\t\t(uuid "{new_uuid()}")')
        if sym is sensor:
            out.append("\t\t" + prop_block("Reference", sym.ref, ix - 3.81, iy - 1.27))
            out.append("\t\t" + prop_block("Value", sym.value, ix - 3.81, iy + 1.27))
        else:
            out.append("\t\t" + prop_block("Reference", sym.ref, ix, iy - sym.half_h - 2.54))
            out.append("\t\t" + prop_block("Value", sym.value, ix, iy + sym.half_h + 2.54))
        out.append("\t\t" + prop_block("Footprint", sym.footprint, ix, iy, hide=True))
        out.append("\t\t" + prop_block("Datasheet", "", ix, iy, hide=True))
        out.append("\t\t" + prop_block("Description", sym.description, ix, iy, hide=True))
        out.append("\t\t" + prop_block("LCSC", LCSC.get(sym.ref, ""), ix, iy, hide=True))
        for num, _net in sym.pins:
            out.append(f'\t\t(pin "{num}" (uuid "{new_uuid()}"))')
        out.append("\t\t(instances")
        out.append('\t\t\t(project "fwair-21voc-card"')
        out.append(f'\t\t\t\t(path "/{ROOT_UUID}"')
        out.append(f'\t\t\t\t\t(reference "{sym.ref}")')
        out.append("\t\t\t\t\t(unit 1)")
        out.append("\t\t\t\t)")
        out.append("\t\t\t)")
        out.append("\t\t)")
        out.append("\t)")
    out.append('\t(sheet_instances (path "/" (page "1")))')
    out.append("\t(embedded_fonts no)")
    out.append(")")
    OUT.write_text("\n".join(out) + "\n")

    # Companion symbol library so KiCad does not report the embedded symbols as
    # belonging to a missing library.  The definitions are identical to the
    # embedded copies, without the library prefix in the symbol names.
    lib_out = []
    lib_out.append("(kicad_symbol_lib")
    lib_out.append("\t(version 20251024)")
    lib_out.append('\t(generator "kicad_symbol_editor")')
    lib_out.append('\t(generator_version "10.0")')
    for sym in [*symbols, SensorModule(facing_up=False)]:
        block = sym.lib_symbol().replace(f'(symbol "{sym.lib_id}"', f'(symbol "{sym.lib_id.split(":")[1]}"', 1)
        lib_out.append(block)
    lib_out.append(")")
    LIB_OUT.write_text("\n".join(lib_out) + "\n")
    print(
        f"wrote {OUT} and {LIB_OUT}: {len(symbols)} symbols, "
        f"{sum(len(s.pins) for s in symbols)} pins"
    )


if __name__ == "__main__":
    main()
