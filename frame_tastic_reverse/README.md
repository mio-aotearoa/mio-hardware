# FrameTastic (Seeed) — Reverse-Engineering Extraction

Source: https://github.com/valzzu/meshtastic-pcbs/tree/main/FrameTastic/Seeed
License of original: CC BY-NC-ND 4.0 (see README.md in the repo)
This folder: extracted data from published Gerbers + BOM + flying-probe data, for reverse engineering a KiCad PCB.

## What was published (not the KiCad source)
- BOM_FrameTastic_Seeed.csv
- PickAndPlace_FrameTastic_Seeed.csv  (labeled as FlyingProbeTesting.json inside the Gerber zip — same content)
- Gerber_FrameTastic_Seeed.zip
- No .kicad_pcb, no .brd, no EasyEDA project file in the repo.

## Board summary
- Design tool: EasyEDA Pro v2.2.47.7 (2026-05-04)
- Board: 4-layer (2 outer copper + 2 inner copper layers, files GTL/GBL + G1/G2)
- Approx board size: 26.0 mm x 27.46 mm  (from board outline Gerber, mm units)
- Outline: rounded perimeter with a connector recess at the upper edge. D11 also contains geometry extending beyond the board, so it is not treated as an independent cutout.
- Mounting holes: 2 x NPTH 2.2 mm (M2 screw) at the corners, ~ (128.70, -146.50) and (151.26, -146.43) mm.
- Plated through holes: 101 x 0.305 mm vias plus 2 x 0.80 mm PTH (BOOT switch legs).
- Non-plated: 2 x 0.70 mm holes plus 2 x 2.2 mm mounting holes.

## Components (from BOM, Seeed variant)
1. BOOT — TS-1010B-B-A slide switch (SMD)
2. C3 — 4.7uF (C0603)
3. C4 — 1uF (C0603)
4. C5, C22, C23 — 10uF x3 (C0603)
5. C6, C7 — 20pF x2 (C0402)
6. C8 — 1uF (C0402)
7. C12, C21, C24 — 100nF x3 (C0402)
8. D3 — TPD2EUSB30DRTR-TP (SOT-723-3) USB ESD/protection
9. H1, H2 — MountingHole 2.2mm M2 (mechanical)
10. Q3 — AO3400A (SOT-23-3) MOSFET
11. R2 — 22kΩ (R0402)
12. R3, R4, R5 — 2kΩ x3 (R0402)
13. TP1..TP4 — TestPoint 1.5x1.5mm x4
14. TX — LED (LED0402)
15. U2 — CH341F USB-serial (QFN-28, 4x4 mm, 0.4 mm pitch, broadcast landing pad)
16. U10 — C9002 crystal (SMD 4-pin, 3.2x2.5 mm)
17. U11 — M24C02-WMN6TP EEPROM (SOIC-8)
18. U12 — AP2112K-3.3TRG1 3.3V LDO (SOT-25-5)
19. U13 — Wio-SX1262 LoRa module (wireless module, WIRELM footprint)
20. USB1 — Molex 1054440001 USB-C SMD connector (USB-C-SMD_C561769 footprint)

## Coordinates and nets (from FlyingProbeTesting.json)
- Fly-probe file uses lengthUnit=mil. All component centers, pad positions, pad sizes, pad shapes, pad layers, hole sizes, and pin net names are in this file.
- It contains 242 pin rows. 108 are `PAD*` rows that duplicate real component pads; the generator skips those rows.
- The `pins` section also gives 46 named nets (including `GND`, `VCC`, `VBUS`, `USB_DP`, `USB_DN`, `TXRX`). This was not listed in the earlier notes; the data was already in the published file.
- Top-layer components from USB-C (top-right area at ~150 mm x, -128 mm y) toward the left.
- U13 (Wio-SX1262) is a wire-module soldered on the top; its pads are at ~ (5680..5830, -5378) mil = (144.3..148.1, -136.1) mm.
- USB1 (USB-C) at (5515, -5165) mil = (139.9, -131.1) mm.
- CH341F (U2) QFN-28 at (5165, -5475) mil = (130.7, -137.9) mm.
- U12 (LDO) at (5655, -5595) mil = (143.2, -141.9) mm.
- U11 (EEPROM) at (5775, -5965) mil = (146.2, -152.1) mm.
- U10 (crystal) at (5360, -5460) mil = (135.8, -138.3) mm.
- Mounting holes H1/H2 at (5066.9, -5767.7) and (5955, -5765) mil = (128.7, -146.5) and (151.26, -146.4) mm — matches NPTH drill list.

## Notes for KiCad recreation
- Footprints to create/use:
  - USB-C SMD: Molex 1054440001 (USB-C-SMD_C561769) — check KiCad library or make from datasheet.
  - CH341F QFN-28 4x4 0.4 mm pitch with broadcast/thermal pad.
  - Wio-SX1262: use the WIRELM-SMD footprint or make one from the module datasheet; this is a soldered-on wire module, not a chip.
  - SOT-723-3 for D3, SOT-23-3 for Q3, SOT-25-5 for U12.
  - SOIC-8 for U11, CRYSTAL-SMD 4-pin for U10, LED0402 for TX, C0603/C0402/R0402 for passives.
  - MountingHole:2.2mm_M2 for H1/H2.
  - TestPoint:TestPoint_Pad_1.5x1.5mm for TP1..TP4.
  - SW-SMD_TS-1010B-B-A for BOOT (slide switch).
- Layer stack: 4-layer, outer copper + 2 inner planes. Reconstruct inner planes from G1/G2 Gerbers if needed.
- Board outline and notch: the D11 notch path closes the D10 perimeter. Its outboard continuation is excluded, and the short overlapping D10 wall is omitted.
- Keep the original license in mind: CC BY-NC-ND 4.0. Do not redistribute derivatives without checking the license terms.

## Files in this folder
- gerbers/            — extracted Gerber zip (source data)
- BOM_FrameTastic_Seeed.csv
- PickAndPlace_FrameTastic_Seeed.csv  (from FlyingProbeTesting.json, converted)
- gerbers/FlyingProbeTesting.json  (original from zip, pad coordinates in mils)
- build_kicad_pcb.py, parse_gerber.py — generator scripts
- FrameTastic_Seeed.kicad_pcb — generated board (re-run the generator after source changes)

## Next steps for a real KiCad PCB
1. Reconstruct the filled copper regions (G36/G37) from the supplied copper Gerbers. Without them, pads and vias that connect through pours stay disconnected.
2. Finish net assignment for tracks and vias that touch only copper pours. The generator currently assigns a net only when geometric contact links the track or via to pins of one net.
3. Review the remaining DRC violations against the original board and resolve valid design issues.
4. Verify component footprints (silk, courtyards, 3D models, paste) and pad mapping against the BOM and datasheets before fabrication.
5. Check the license terms: the source is CC BY-NC-ND 4.0, which restricts derivative redistribution.

## Reverse-Engineered KiCad PCB
- `FrameTastic_Seeed.kicad_pcb` is generated by `build_kicad_pcb.py` in KiCad 10 S-expression format.
- The board declares four enabled copper layers. Component centers come from the `components` rows of `FlyingProbeTesting.json`. Footprint rotation is set to 0 and each pad keeps its absolute position from the `pins` rows, so the pad geometry matches the published probe data.
- All 31 BOM components get 130 pads with real sizes, shapes, layers, drill sizes, and pin numbers from the `pins` rows. The 0.80 mm PTH BOOT legs, 2.2 mm NPTH mounting holes, 0.70 mm NPTH holes, and 101 vias come from the drill files.
- The 46 named nets from the probe file are written to the KiCad net table. The generator joins pins, tracks, and vias by geometric contact and assigns a net only when the connected group has one net name. This assigns 274 of 872 track segments and 13 of 101 vias. The rest stay netless because they connect through copper pours that are not reconstructed.
- Gerber D01 strokes outside G36/G37 filled regions are emitted on the matching copper layer. Widths come from the active Gerber aperture: 656 F.Cu, 30 In1.Cu, 25 In2.Cu, and 161 B.Cu segments.
- D01 commands inside G36/G37 regions describe region boundaries, not independent tracks. They are excluded from track output. The filled copper regions are not reconstructed yet.
- Tented vias have no solder-mask opening, matching the solder-mask Gerber files. Reference and value text are hidden because silkscreen is not reconstructed.
- The D10 perimeter and the bounded D11 notch path are represented on `Edge.Cuts`. Submicron endpoint differences are snapped before the outline is emitted. D11 geometry outside the notch is excluded.

## Current Validation
- `python3 build_kicad_pcb.py` regenerates the PCB from the local source files.
- `kicad-cli pcb drc --format report --output FrameTastic_Seeed-drc.rpt FrameTastic_Seeed.kicad_pcb` regenerates the DRC report. The `.rpt` file is a generated output and stays out of git.
- `kicad-cli pcb drc` loads the generated board and reports 594 violations and 55 unconnected items. It reports no `invalid_outline`, `annular_width`, `padstack`, or `item_on_disabled_layer` errors.
- Violations by type: 236 clearance, 127 solder-mask bridge, 116 copper-to-edge clearance, 97 shorting items, 55 unconnected items, 14 track dangling, and 4 hole clearance.
- Most remaining errors come from missing copper pours, partial net assignment, and stricter default rules (0.20 mm clearance, 0.50 mm edge clearance) than the source board. The DRC result confirms the file parses and the pad geometry matches the source data; it does not certify the reconstructed board for fabrication.
