# MagSafe charge card PCB · Rev 0.2

Open [magsafe-charge-card.kicad_pro](magsafe-charge-card.kicad_pro) in KiCad 10. The project contains the [editable schematic](magsafe-charge-card.kicad_sch), [two-layer PCB](magsafe-charge-card.kicad_pcb), [project-specific design rules](magsafe-charge-card.kicad_dru), and a [local footprint library](magsafe.pretty/). The schematic uses the standard KiCad Connector and Mechanical symbol libraries.

This revision captures the laptop-side USB-C plug and the two mounting holes. It is an unrouted interface prototype. Do not fabricate or energize it. The donor interconnect, input protection, power conversion, and USB-C PD source depend on the [donor measurements](../research/measurement-checklist.md) and [power-path research](../research/power-path.md).

## Mechanical layout

- The overall PCB envelope is 26.0 × 16.4 mm with a nominal thickness of 0.80 mm and 0.8 × 4.0 mm corner notches for the latch ribs.
- Board coordinates map to the Rev 0.3 shell as `board X = card X − 2.0 mm` and `board Y = 30.5 mm − card Y`. The laptop end is at board Y = 0 and the donor end is at Y = 16.4 mm.
- H1 and H2 are 2.2 mm non-plated holes at (1.7, 13.4) mm and (24.3, 13.4) mm. They align with the relocated Rev 0.3 shell bosses.
- P1 is the Molex 105444-0001 straddle-mount plug at (13.0, 0.96) mm and 0°. Its mating end faces negative Y. The routed edge follows the library footprint's fabrication profile, with the tip of the PCB tongue at Y = 0. The recommended PCB thickness is 0.80 ± 0.03 mm. Confirm the insertion depth and shell fit with the real plug. [Molex customer drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf)
- The routed profile leaves 0.11 mm minimum nominal clearance at the outer ground pads. The custom rule allows 0.10 mm at those four P1 pads. The rest of the board uses the project-wide 0.254 mm edge-clearance rule. Confirm the fabricator's capability for the profile and thickness before finalizing the layout.
- The donor-flex bay and PD/protection area are drawing-layer guides. The printed dummy PCB checks the package envelope and bosses. Use the KiCad profile for a plug-specific fit check.

## P1 connections

| Signal | Pads |
| --- | --- |
| VBUS | A4, A9, B4, B9 |
| GND | A1, A12, B1, B12 and both SH pads |
| CC | A5, reserved for the future PD source |
| VCONN | B5, open in this revision |
| Data and SBU | Explicit no-connects |

The plug pin assignments follow the [Molex customer drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf).

## Verification

From this directory, run with KiCad 10.0.9 and its standard symbol libraries configured.

```sh
kicad-cli sch erc -o /tmp/magsafe-erc.rpt magsafe-charge-card.kicad_sch
kicad-cli pcb drc --schematic-parity -o /tmp/magsafe-drc.rpt magsafe-charge-card.kicad_pcb
```

ERC reports zero errors and one warning for the single-ended CC label. DRC reports zero geometry or library violations, zero schematic parity mismatches, and eight unrouted VBUS/GND connections. Physical fit and electrical operation remain unverified. The local KiCad 3D model package could render the board but lacked the Molex plug model.
