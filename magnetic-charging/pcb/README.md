# MagSafe charge card PCB - Rev 0.1 starter

Mechanical starter PCB for the Rev 0.3 MagSafe charge card study.

This is not a working charging board yet. It has no schematic, no charging circuit, and no copper routing. It fixes the board shape and places the laptop-side USB-C plug so the next electrical work can start from a real outline.

## Files

- `magsafe-charge-card.kicad_pcb`: 2-layer, 0.8 mm thick board outline and placement.
- `magsafe-charge-card.kicad_pro`: KiCad 10 project file, 0.1 mm clearance rule.
- `fp-lib-table` and `magsafe.pretty/`: local footprints used by the board.
- `magsafe.pretty/USB_C_Plug_Molex_105444.kicad_mod`: Molex 105444 USB-C plug footprint (copied from the KiCad library).
- `magsafe.pretty/MountingHole_2.2mm_M2.kicad_mod`: 2.2 mm M2 mounting hole.

## Coordinates

The board uses the Rev 0.3 PCB outline (card x 2.0-28.0 mm, card y 14.1-30.5 mm).

- Board X = card X - 2.0 mm
- Board Y = 30.5 mm - card Y

So board Y = 0 is the laptop (USB-C) end. Board Y = 16.4 mm is the donor end.

## What is in the board

- Outline: 26.0 x 16.4 mm, with 0.8 x 4.0 mm corner notches at the laptop end for the latch ribs.
- Mounting holes: 2.2 mm M2 holes at (1.7, 13.4) mm and (24.3, 13.4) mm. These match the Rev 0.3 bosses at card y = 17.1 mm.
- `P1`: Molex 105444 USB-C plug at (13, 1.96) mm, rotation 180, so the plug faces the laptop end.
- Plug pad nets: VBUS on A4, A9, B4, B9; GND on A1, A12, B1, B12 and the shell pads; CC1 on A5; CC2 on B5. Other pads are unconnected.
- `Dwgs.User` boxes show placeholder zones only: donor flex bay, PD source and protection area, and the plug area.
- Silkscreen: `MAGSAFE REV 0.1` and `DONOR FLEX TBD`.

## Status and checks

Checked with KiCad CLI 10.0.9:

- DRC: no clearance, outline, or silkscreen errors.
- One warning: the placed P1 footprint does not match the local library copy. The existing `pcb/` project gives the same library-copy warning.
- 8 unconnected items: the P1 pads that share VBUS and GND nets are not routed yet. This is expected because there is no charging circuit yet.
- Not opened in the KiCad GUI. Not printed or tested as a board.

## Not designed yet

The electrical design is blocked on the same items listed in `research/measurement-checklist.md` and `research/power-path.md`:

- Donor flex pin count, pinout, and connector part.
- MagSafe 3 cable output voltage, current, and behaviour.
- Choice of USB-C PD source controller and input protection parts.
- How the donor flex connects to the card PCB.
- Component height proof against the 1.45 mm space above the PCB.
- Exact USB-C plug overhang at the shell front wall. The current placement puts the Molex footprint courtyard front edge at the PCB laptop edge. Check this against the printed shell and real plug.

Do not send this board to fabrication. Add the schematic, component placement, and routing after the measurements are done.
