# MagSafe charge card PCB · Rev 0.4

Open the project for either candidate in KiCad 10 using the links below. Both folders use the [shared footprint library](magsafe.pretty/) and the standard KiCad Connector, Connector_Generic, and Mechanical symbol libraries.

This revision captures the laptop-side USB-C plug, J1 donor solder lands, and the two mounting holes. It is an unrouted interface prototype. Do not fabricate or energize it. The KiCad board stackup declares the nominal 0.80 mm rigid and 0.20 mm flex thicknesses; the fit-build exporter verifies the STEP plan envelopes and checks the Z extent stays within the nominal thickness plus a small pad/mask allowance. The donor-side termination mapping, input protection, power conversion, and USB-C PD source depend on the [donor measurements](../research/measurement-checklist.md) and [power-path research](../research/power-path.md).

## Candidate KiCad files

| Candidate | Editable design | What the board implements |
| --- | --- | --- |
| [A · PCB only](pcb-only/) | [KiCad project](pcb-only/magsafe-rigid-tongue.kicad_pro) · [PCB](pcb-only/magsafe-rigid-tongue.kicad_pcb) · [schematic](pcb-only/magsafe-rigid-tongue.kicad_sch) | One rigid board with a 13.7 mm wide tongue extending 1.7 mm beyond the base board outline. J1 is centred at (13.0, 16.55) mm. It uses a generic six-land row to test access and alignment. The final version must place the lands at the measured donor terminals and clear the receptacle body. |
| [B · PCB and flex](pcb-and-flex/) | [Main-board project](pcb-and-flex/magsafe-charge-card.kicad_pro) · [Flex project](pcb-and-flex/magsafe-flex-tail.kicad_pro) · [Flex PCB](pcb-and-flex/magsafe-flex-tail.kicad_pcb) · [Flex schematic](pcb-and-flex/magsafe-flex-tail.kicad_sch) | The 14 × 9 mm flex coupon has two rows of six lands, 5 mm apart. Each pad routes one-to-one between rows on the front copper. The donor row is a sequence of solder points for a verified attachment, independent of the Apple termination spacing. |

The flex uses a 0.20 mm mechanical stack-up assumption, with no copper on the back layer. Its six routes are separate, including both raw-power and both return paths. Route widths are provisional fit-study values and carry no current rating. Specify copper thickness, coverlay openings, stiffeners if needed, bend limits, and solder access with the flex fabricator before release. Keep pad numbers aligned if doing a face-down lap joint at the main-board J1. The donor end needs a verified hand-solder or lap-joint geometry before it can replace the fixture leads.

The PCB outlines sit near the center of their A4 drawing sheets. Coordinates below are relative to the grid and drill origin, at (135.5, 96.5) mm on the sheet for the rigid boards and (141.5, 100.5) mm for the flex. The fit-build STEP exports use the drill origin. The rigid boards declare a 0.80 mm FR4 stackup and the flex declares a 0.20 mm polyimide stackup. The dielectric thickness carries the nominal overall board thickness because KiCad's STEP exporter uses the dielectric as the board body and adds pad/mask protrusions on top; this keeps the fit-gauge exports consistent with the KiCad board thickness. Treat the stackup as a fit-check simplification, not a fabrication stackup.

## Donor symbol and 3D model

Both candidate projects load [`magsafe-donor:MagSafe_3_Donor_No_Flex`](magsafe-donor.kicad_sym). It represents the salvaged 821-03504 / 821-03838 assembly after removal of the Apple flex and press connector. View the mating face with the mounting ears down. `FACE_1` through `FACE_5` run left to right, and `SH` is the metal shell. This is the project's observation convention. Match the rear terminals to the face contacts with a continuity test before wiring them to J1. The symbol represents an external part and has no PCB footprint assignment.

The [parametric donor model](../design/magsafe_donor_no_flex.scad) shares that orientation. Its X origin is the contact-row center, the mating face is at Y = 0, the assembly extends in +Y, and the carrier-PCB / mounting-ear underside is Z = 0. The fit build exports a millimetre STL, a KiCad VRML mesh, and an SVG preview of the symbol. The carrier PCB, two front mounting ears and holes, raised receptacle shell, recessed face opening, and rear tail use photo-derived approximations. There is no Apple flex, proprietary socket, or assumed rear solder-pad geometry in the model.

## Mechanical layout

- The overall PCB envelope is 26.0 × 16.4 mm with a nominal thickness of 0.80 mm and 0.8 × 4.0 mm corner notches for the latch ribs.
- Board coordinates map to the default Rev 0.4 extended shell as `board X = card X − 2.0 mm` and `board Y = 30.5 mm − card Y`. The laptop end is at board Y = 0 and the donor end is at Y = 16.4 mm.
- H1 and H2 are 2.2 mm non-plated holes at (1.7, 13.4) mm and (24.3, 13.4) mm, measured from the laptop/inboard edge of the board. They align with the relocated bosses in the default Rev 0.4 shell at card Y = 17.1 mm; the stock Framework bosses at card Y = 10.5 mm fall inside the donor bay.
- P1 is the Molex 105444-0001 straddle-mount plug at (13.0, 0.96) mm and 0°. Its mating end faces negative Y. The routed edge follows the library footprint's fabrication profile, with the tip of the PCB tongue at Y = 0. The recommended PCB thickness is 0.80 ± 0.03 mm. Confirm the insertion depth and shell fit with the real plug. [Molex customer drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf)
- The routed profile leaves 0.11 mm minimum nominal clearance at the outer ground pads. The custom rule allows 0.10 mm at those four P1 pads. The rest of the board uses the project-wide 0.254 mm edge-clearance rule. Confirm the fabricator's capability for the profile and thickness before finalizing the layout.
- The custom interconnect entry and PD/protection area are drawing-layer guides. The printed dummy PCB checks the package envelope and bosses. Use the KiCad profile for a plug-specific fit check. The stock-length comparison in OpenSCAD leaves 11.4 mm of PCB depth and uses a shorter dummy board.

## J1 direct-solder donor entry

Remove the Apple flex and retain the receptacle and its flange. This PCB is Candidate B. Its custom flex terminates directly on the six J1 lands. Short insulated leads can stand in for the flex on the bench. Candidate A would extend the rigid PCB to the donor terminations after the [tongue fit check](../design/README.md#two-candidates). J1 is centred at (13.0, 14.2) mm. The 1.5 × 2.5 mm top-side lands use a 2.2 mm pitch, span 12.5 mm across the copper, and have solder mask openings for hand assembly. Their spacing uses the [photo estimates](../research/photo-measurements.md#direct-solder-design-remeasurement) as a packaging check. The footprint has no paste apertures or separate connector component.

| J1 pad | Board X (mm) | Reserved signal |
| --- | ---: | --- |
| 1 | 7.5 | MAG_RETURN_1 |
| 2 | 9.7 | MAG_RAW_1 |
| 3 | 11.9 | MAG_SENSE |
| 4 | 14.1 | MAG_RAW_2 |
| 5 | 16.3 | MAG_RETURN_2 |
| 6 | 18.5 | MAG_SHIELD |

These assignments describe the custom PCB. They do not establish the donor pinout. Route each assigned function only after continuity mapping proves the exposed donor terminations. All six nets remain separate and unrouted. Verify current capacity, insulation, strain relief, and height on the assembled interconnect. See the [measurement checklist](../research/measurement-checklist.md).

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

From `magnetic-charging/`, run the release gate with KiCad 10.0.9 and its standard symbol libraries configured:

```sh
make check
make prototypes
```

`make check` runs ERC and DRC on the main rigid board, the flex coupon, and the rigid-tongue candidate, then verifies the expected prototype baseline: the two main boards have zero errors, seven single-ended-label warnings, zero layout or library violations, zero schematic parity mismatches, and eight intentional unrouted USB-C VBUS/GND connections; the flex coupon is clean. `make prototypes` additionally checks the generated STL and STEP envelopes and board thicknesses. Physical fit and electrical operation remain unverified. The local KiCad 3D model package could render the board but lacked the Molex plug model.
