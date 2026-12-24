#!/usr/bin/env python3
"""Build o2-co2-card.kicad_sch from the routed KiCad board.

Run with a Python that can import KiCad 10's pcbnew module:

    PYTHONPATH=/nix/store/.../kicad-base-10.0.9/lib/python3.14/site-packages \
        python3 fwair-o2-co2/pcb/build_schematic.py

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
import re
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

BOARD = Path(__file__).with_name("o2-co2-card.kicad_pcb")
OUT = Path(__file__).with_name("o2-co2-card.kicad_sch")
LIB_OUT = Path(__file__).with_name("o2-co2-card.kicad_sym")
ROOT_UUID = "1c7b5e42-9f60-4d3a-8e17-5a2c4d9b6f01"

LCSC = {
    "U1": "C41378174",  # RP2354A, Raspberry Pi (owned)
    "U2": "C156285",    # AP2127K-3.3TRG1, Diodes Inc. (owned)
    "U3": "C49191471",  # STCC4-D-R3, Sensirion (Taobao / distributor)
    "U4": "C2848306",   # SHT40-AD1B-R3, Sensirion (alt C2909890 -R2, Taobao / distributor)
    "U5": "C527573",    # TLV2333IDGKR, TI (JLC/LCSC in stock, Taobao)
    "L1": "C42411119",  # AOTA-B201610S3R3-101-T, Abracon (JLC/LCSC in stock)
    "Y1": "C20625731",  # ABM8-272-T3, Abracon (owned)
    "P1": "C54829850",  # PTCMW-H16B-023, YWF (owned, 0.8 mm straddle plug)
    "D1": "C2844720",   # TPD2EUSB30DRTR-TP, Tech Public (owned, SOT-723)
    # J1 (1.27mm 2x5P H=2.15mm bottom-entry SMD socket) is sourced on Taobao (BD050 / M50-315);
    # leave LCSC empty so JLCPCB BOM import does not reject a non-LCSC string.
}
for _ref in (
    "C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C18", "C19",
    "C22", "C23", "C24", "C26", "C27", "C28", "C29", "C31",
):
    LCSC[_ref] = "C60474"    # 100 nF 16 V X7R 0402, Yageo (owned; alt C307331 Samsung)
for _ref in ("C5", "C6", "C25"):
    LCSC[_ref] = "C52923"    # 1 uF 25 V X5R 0402, Samsung (owned, Basic)
for _ref in ("C1", "C2", "C3", "C4", "C30"):
    LCSC[_ref] = "C368809"   # 4.7 uF 10 V X5R 0402, Samsung (owned)
LCSC["C7"] = "C96446"        # 10 uF 25 V X5R 0603, Samsung (owned, <=1.0 mm)
for _ref in ("C20", "C21"):
    LCSC[_ref] = "C86285"    # 15 pF 50 V C0G 0402, Samsung (owned)
for _ref in ("R2", "R3"):
    LCSC[_ref] = "C2483156"  # 27 Ohm 1 % 0402, Stackpole (owned)
for _ref in ("R4", "R19"):
    LCSC[_ref] = "C138002"   # 33 Ohm 1 % 0402, Yageo (owned)
for _ref in ("R1", "R6", "R14"):
    LCSC[_ref] = "C25905"    # 5.1 kOhm 1 % 0402, UNI-ROYAL (owned, Basic)
for _ref in ("R7", "R8", "R17"):
    LCSC[_ref] = "C11702"    # 1 kOhm 1 % 0402, UNI-ROYAL (owned, Basic)
for _ref in ("R10", "R11"):
    LCSC[_ref] = "C4109"     # 2.0 kOhm 1 % 0402, UNI-ROYAL (owned, Basic)
for _ref in ("R12", "R13", "R15", "R18", "R20"):
    LCSC[_ref] = "C25744"    # 10 kOhm 1 % 0402, UNI-ROYAL (owned, Basic)
LCSC["R16"] = "C106232"      # 100 Ohm 1 % 0402, Yageo (owned)


# Deterministic UUIDs: the schematic is generated from the board, so every
# object gets a name-based UUID. A rerun without a layout change then leaves
# the file unchanged instead of reshuffling every UUID.
UUID_NS = uuid.UUID("1c7b5e42-9f60-4d3a-8e17-5a2c4d9b6f02")


def new_uuid(key: str) -> str:
    return str(uuid.uuid5(UUID_NS, key))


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
        # The library symbol needs the designator prefix only; a bare "R" for
        # every part made kicad-cli report "annotation errors" on export.
        self.prefix = re.match(r"[A-Za-z]+", ref).group(0)
        self.on_board = True
        self.in_pos_files = ref not in {"JP1"}
        self.lib_id = f"o2-co2:{ref}"
        self.description = ""
        self.half_w = 7.62
        self.pin_len = 2.54
        self.rows = max(1, math.ceil(len(pins) / 2))
        self.y_step = 2.54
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
        lines.append(prop_block("Reference", self.prefix, 0, self.half_h + 1.27))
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
        in_bom = not (ref.startswith("TP") or ref in {"JP1", "H1", "H2"})
        symbols.append(SymbolInfo(ref, value, footprint, pins, in_bom))
    # Place U1 in the left-center area and the other parts in a grid on the right.
    # All instance positions and symbol pin offsets are on the 1.27 mm grid.
    u1 = next((s for s in symbols if s.ref == "U1"), None)
    other = [s for s in symbols if s.ref != "U1"]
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

    out = []
    out.append("(kicad_sch")
    out.append("\t(version 20260306)")
    out.append('\t(generator "eeschema")')
    out.append('\t(generator_version "10.0")')
    out.append(f'\t(uuid "{ROOT_UUID}")')
    out.append('\t(paper "A2")')
    out.append("\t(title_block")
    out.append('\t\t(title "O2 and CO2 Expansion Card")')
    out.append('\t\t(date "2026-12-22")')
    out.append('\t\t(rev "Rev A")')
    out.append('\t\t(company "fwair")')
    out.append('\t\t(comment 1 "STCC4 CO2, SHT40 compensation, O2 analog front-end")')
    out.append('\t\t(comment 2 "See card-plan.md for layout and fab notes")')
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
                    f'(stroke (width 0) (type default)) (uuid "{new_uuid(f"wire:{sym.ref}:{num}")}"))'
                )
                out.append(
                    f'\t(global_label "{net}" (shape passive) (at {fnum(wx)} {fnum(wy)} {rotation}) '
                    f'(fields_autoplaced yes) {effect(justify=justify)} (uuid "{new_uuid(f"label:{sym.ref}:{num}")}"))'
                )
            else:
                out.append(f'\t(no_connect (at {fnum(px)} {fnum(py)}) (uuid "{new_uuid(f"nc:{sym.ref}:{num}")}"))')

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
        out.append(f'\t\t(uuid "{new_uuid(f"sym:{sym.ref}")}")')
        out.append("\t\t" + prop_block("Reference", sym.ref, ix, iy - sym.half_h - 2.54))
        out.append("\t\t" + prop_block("Value", sym.value, ix, iy + sym.half_h + 2.54))
        out.append("\t\t" + prop_block("Footprint", sym.footprint, ix, iy, hide=True))
        out.append("\t\t" + prop_block("Datasheet", "", ix, iy, hide=True))
        out.append("\t\t" + prop_block("Description", sym.description, ix, iy, hide=True))
        out.append("\t\t" + prop_block("LCSC", LCSC.get(sym.ref, ""), ix, iy, hide=True))
        for num, _net in sym.pins:
            out.append(f'\t\t(pin "{num}" (uuid "{new_uuid(f"pin:{sym.ref}:{num}")}"))')
        out.append("\t\t(instances")
        out.append('\t\t\t(project "o2-co2-card"')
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
    for sym in symbols:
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
