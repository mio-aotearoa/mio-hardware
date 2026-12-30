#!/usr/bin/env python3
"""Build o2-co2-lora-card.kicad_sch and .kicad_sym from the routed KiCad board."""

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

BOARD = Path(__file__).with_name("o2-co2-lora-card.kicad_pcb")
OUT = Path(__file__).with_name("o2-co2-lora-card.kicad_sch")
LIB_OUT = Path(__file__).with_name("o2-co2-lora-card.kicad_sym")
ROOT_UUID = "9b2a4d11-7e50-4c9a-9f12-3e8a1b5c7d01"

LCSC = {
    "U2": "C51118",     # AP2112K-3.3TRG1, Diodes Inc. (3.3 V 600 mA LDO, SOT-23-5, JLCPCB Basic)
    "U3": "C49191471",  # STCC4-D-R3, Sensirion (CO2 sensor)
    "U4": "C2848306",   # SHT40-AD1B-R3, Sensirion (Temp/RH sensor)
    "U5": "C527573",    # TLV2333IDGKR, TI (Dual zero-drift op-amp, VSSOP-8)
    "P1": "C54829850",  # PTCMW-H16B-023, YWF (0.8 mm USB-C straddle plug, hand-solder)
    "D1": "C2844720",   # TPD2EUSB30DRTR-TP, Tech Public (USB ESD, SOT-723)
    "D2": "C965884",    # XL-3210RGBC-YG, XINGLIGHT (side-view RGB LED, common anode)
    "J1": "C6293298",   # M50-3150542, Harwin (1.27 mm 2x5P H=2.20 mm dual-entry SMD socket)
    "SW1": "C231329",   # B3U-1000P, Omron (top-actuated SMD tactile switch, BOOT0)
}
for _ref in ("C8", "C9", "C10", "C11", "C22", "C23", "C24", "C26", "C27", "C28", "C29", "C32", "C35", "C46"):
    LCSC[_ref] = "C60474"    # 100 nF 16 V X7R 0402
for _ref in ("C5", "C6", "C25"):
    LCSC[_ref] = "C52923"    # 1 uF 25 V X5R 0402
for _ref in ("C1", "C2"):
    LCSC[_ref] = "C368809"   # 4.7 uF 10 V X5R 0402
for _ref in ("C7", "C30", "C31"):
    LCSC[_ref] = "C96446"    # 10 uF 25 V X5R 0603
for _ref in ("R1", "R14"):
    LCSC[_ref] = "C25905"    # 5.1 kOhm 1% 0402
for _ref in ("R17", "R25"):
    LCSC[_ref] = "C11702"    # 1 kOhm 1% 0402
for _ref in ("R10", "R11"):
    LCSC[_ref] = "C4109"     # 2.0 kOhm 1% 0402
for _ref in ("R12", "R13", "R15", "R18", "R20", "R26"):
    LCSC[_ref] = "C25744"    # 10 kOhm 1% 0402
LCSC["R16"] = "C106232"      # 100 Ohm 1% 0402
LCSC["R21"] = "C25117"       # 470 Ohm 1% 0402
for _ref in ("R22", "R23"):
    LCSC[_ref] = "C25104"    # 330 Ohm 1% 0402

UUID_NS = uuid.UUID("9b2a4d11-7e50-4c9a-9f12-3e8a1b5c7d02")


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
        self.pins = pins
        self.in_bom = in_bom
        self.prefix = re.match(r"[A-Za-z]+", ref).group(0)
        self.on_board = True
        self.in_pos_files = ref not in {"JP1"}
        self.lib_id = f"o2-co2-lora:{ref}"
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

    placements: dict[str, tuple[float, float]] = {}
    big = [s for s in symbols if s.ref in {"U1", "U6", "P1"}]
    other = [s for s in symbols if s.ref not in {"U1", "U6", "P1"}]
    for idx, s in enumerate(big):
        placements[s.ref] = (76.20 + idx * 69.85, 190.50)
    for i, sym in enumerate(other):
        col = i // 14
        row = i % 14
        placements[sym.ref] = (285.75 + col * 69.85, 25.4 + row * 27.94)

    out = [
        "(kicad_sch",
        "\t(version 20260306)",
        '\t(generator "eeschema")',
        '\t(generator_version "10.0")',
        f'\t(uuid "{ROOT_UUID}")',
        '\t(paper "A1")',
        "\t(title_block",
        '\t\t(title "O2, CO2, and 915 MHz LoRa Expansion Card")',
        '\t\t(date "2026-12-30")',
        '\t\t(rev "Rev A")',
        '\t\t(company "fwair")',
        '\t\t(comment 1 "STM32U585/U575, SX1262 915 MHz + U.FL, STCC4 CO2, SHT40, ES1-O2 AFE, RGB LED")',
        '\t\t(comment 2 "See README.md for layout, RF matching, BOM, and fab notes")',
        "\t)",
        "\t(lib_symbols",
    ]
    for sym in symbols:
        out.append(sym.lib_symbol())
    out.append("\t)")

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
        out.append('\t\t\t(project "o2-co2-lora-card"')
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

    lib_out = [
        "(kicad_symbol_lib",
        "\t(version 20251024)",
        '\t(generator "kicad_symbol_editor")',
        '\t(generator_version "10.0")',
    ]
    for sym in symbols:
        block = sym.lib_symbol().replace(f'(symbol "{sym.lib_id}"', f'(symbol "{sym.lib_id.split(":")[1]}"', 1)
        lib_out.append(block)
    lib_out.append(")")
    LIB_OUT.write_text("\n".join(lib_out) + "\n")
    print(f"wrote {OUT} and {LIB_OUT}: {len(symbols)} symbols, {sum(len(s.pins) for s in symbols)} pins")


if __name__ == "__main__":
    main()
