# Design status and fabrication gate

**Status: rev 1.1 routed design; not verified on hardware.** Both PCBs are
placed and routed. `make check` passes: ERC 0 errors on both schematics, DRC
0 violations with full severity and schematic parity on both boards, and STL
export succeeds. The design is still not a fabrication release because the
trimmed receptacle fit, flex orientation and stack-up, and several connector
and laptop interface questions need physical checks.

## Rev 1.1 production package pass (2026-12-27)

- **J4 Molex 503480-0800 footprint and placement corrected against
  SD-503480-001.** The two nail pads (0.30 x 1.00 mm) were on the contact pad
  row; they are now offset 2.50 mm toward the cable entry side, with the body
  and courtyard corrected to the 5.70 x 3.60 mm housing. The old placement at
  (20.8, 23.0) put the real housing over the mounting hole at (24.3, 19.5);
  J4 is now at (20.8, 24.0), and the affected J4 fan-out tracks on `F.Cu` and
  `B.Cu` and one `GND` via were rerouted. Library and embedded footprint now
  match. DRC: 0 violations, 0 unconnected pads, 0 schematic parity issues.
- **J6 flex insertion end corrected to the Molex FPC dimensions.** The outline
  at `y = 0` was 9 mm wide; it is now a 4.50 mm wide tongue with 2-R0.3 tip
  corners that tapers to the 9 mm neck. The eight fingers are now
  `0.35 x 2.00 mm` at `0.50 mm` pitch, spanning `y = 0` to `2.00 mm` from the
  tip; the routes to them start at `y = 1.0`. The `F.Fab` note and schematic
  now state `0.30 ± 0.05 mm` total thickness including the `4.50 x 3.00 mm`
  polyimide stiffener (3 mm minimum), not "0.30 mm stiffener". A new
  `flex_pcb.kicad_dru` rule lets the `J6` fingers reach the insertion edge and
  applies to `J6` only. DRC: 0 violations, 0 unconnected pads, 0 schematic
  parity issues.
- **Pogo footprint cleanup.** `PogoPads_2x4_P2.0mm` was rewritten in current
  KiCad format with unique UUIDs (the eight pads previously shared one ID).
- **Mechanical placeholder and documentation.** `dual_usb_expansion.scad`
  `fpc_w` is now 4.5 mm and the side slot is at `y = 23` (24 mm in card
  coordinates), and the PCB mounting holes are 2.2 mm to match the board and
  template. `BOM.csv`, `README.md`, `MEASUREMENTS.md` and the schematic title
  blocks were updated to rev 1.1 (2026-12-27).
- **Fab package verified.** `make fab` regenerates Gerbers, drill files, drill
  report/map, assembly BOM/position files, schematic PDFs and zips under
  `build/fab/`; these outputs are git-ignored and regenerated, not committed.

## Fabrication readiness pass (2026-12-26)

- **Copper-to-edge rule.** Raised `min_copper_edge_clearance` from `0.10 mm`
  to the routed-edge limit of `0.20 mm` on both boards. On `normal_pcb`, the
  `/GND` track at the `(11.6, 8.87)` board corner now bends via `(11.0, 8.9)`,
  the two `/GND` vias at `(15.8, 28.0)` and `(10.2, 28.0)` moved `0.02 mm`
  inward, and the `/VBUS_C` and `/GND` track runs at `y = 28.70` moved to
  `y = 28.67`. All other copper is at least `0.20 mm` from the edge. The four
  corner pads of `J1` stay `0.11 mm` from the plug tab edge because that edge
  follows the `Molex 105444` footprint profile; `normal_pcb.kicad_dru` holds a
  `0.10 mm` rule for `J1` only. The flex board already met `0.20 mm`.
- **Schematic cleanup.** Removed a dangling `/GND` wire and label stub left at
  the removed `J3` shield pin position `(45.72, 157.48)`. Full ERC now shows
  only the `lib_symbol_issues` warnings for stock symbol libraries absent on
  this machine (8 on `normal_pcb`, 2 on `flex_pcb`).
- **Makefile checks.** The `erc` and `drc` violation greps used an over-escaped
  pattern that never matched; they now match. `drc` runs at full severity.
  `fab` now depends on `check` and `preflight`, exports a fixed layer set,
  separated PTH/NPTH drills with maps and a report, and writes BOM, position
  CSV, schematic PDF and a zip per board under `build/fab/`.

## Rev 1.0 changes (2026-12-22; J4/J6 superseded by rev 1.1)

- **Trimmed receptacle footprints.** J2 Amphenol 12402075E512A removes the
  outer-upper, outer-lower, and lower-inner shield slot rows; it keeps the
  two upper-inner slots. J3 Heling UB21F-B011-HLRG23-P removes all four
  shield slots. This is a design decision, not a measured result. Check the
  trimmed samples.
- **Normal board placed and routed.** 26 x 30 x 0.8 mm outline with front
  connector cutouts, inboard rail step, J1 plug tab, and two 2.2 mm mounting
  cutouts at (1.7, 19.5) and (24.3, 19.5) mm. The PCB has no lock-pin hole.
  Placements:
  - J1 Molex 1054440001 USB-C plug at (13, 28), rotation 180.
  - J2 Amphenol receptacle at (5.4, 6.85), rotation 0.
  - J3 Heling USB-A receptacle at (18.5, 9.68), rotation 0.
  - J4 Molex 503480-0800 FPC connector at (20.8, 23.0), rotation 270.
  - L1 Coilcraft 0805USB at (21.2, 17.8), D2 SOT-23-6 at (16.8, 15.3),
    R1 0402 DNP at (17.6, 22.75), F1 0805 PTC at (21.5, 14.3).
- **Normal board routing.** All nets are routed with 0.15 mm tracks,
  0.4/0.2 mm vias, 0.12 mm clearance, 0.1 mm edge clearance, and 0.2 mm hole
  clearance. Six short J4 fan-out stubs on F.Cu were trimmed to their last
  connection to remove dangling copper. Schematic and board pass schematic
  parity.
- **Flex board placed and routed.** `flex_pcb.kicad_pcb` keeps the
  low-confidence 32 x 38 mm photo-estimated outline. J5 uses the published
  Framework `PogoPads_2x4_P2.0mm` footprint at (16, 31), rotation 180. J6
  uses the new `FPC_ContactFingers_8P_0.5mm` footprint at (15.5, 0), rotation
  0: eight 0.30 x 1.80 mm pads at 0.50 mm pitch, 4.5 mm cable width note, and
  0.30 mm stiffener note on the fab layer. Eight single-layer F.Cu routes
  connect `/FPC_1` to `/FPC_8`. The J5 and J6 orientation is a routing choice
  and needs physical verification.
- **Project rules.** `normal_pcb.kicad_pro` and `flex_pcb.kicad_pro` set
  clearance 0.12 mm, edge clearance 0.1 mm, track width 0.15 mm, via
  0.4/0.2 mm, through-hole 0.2 mm, and hole clearance 0.2 mm.
- **Schematics and BOM.** Both schematics are rev 1.0 with updated notes.
  J3 has no SH pin because its trimmed footprint has no shield pad.
  `BOM.csv` marks J2 and J3 as trimmed and adds the custom flex board line.
  `fp-lib-table` includes the standard Fuse, Package_TO_SOT_SMD, and
  Resistor_SMD libraries used by F1, D2, and R1.
- **Mechanical study.** `dual_usb_expansion.scad` removes the lock-pin hole
  from the PCB model to match the board. It remains a visual placeholder,
  not a dimensioned case design.

## Remaining blockers before fabrication

1. **Trimmed receptacle fit.** Buy or obtain samples of the Amphenol
   12402075E512A and Heling UB21F-B011-HLRG23-P receptacles. Measure the
   actual trimmed shells and check pad contact, shield grounding, insertion
   force, and clearance on the routed board and in the case. The trims are
   not published by the forum author.
2. **Flex interface.** Confirm the 503480-0800 pin 1 orientation, J4 pad
   side, J5 pogo orientation, and the Mid Plate connector mapping with a
   continuity check on the target laptop. Verify the flex stack-up, 0.30 ± 0.05 mm
   total thickness at the insertion end (4.50 x 3.00 mm stiffener), 4.50 mm
   cable width, bend radius, tail length, and clearance to the enclosure and
   Mid Plate. The photo-estimated outline is about ±3 mm.
3. **Heling drawing.** The UB21F footprint is based on a family drawing.
   Check it against the purchased UB21F-B011-HLRG23-P sample.
4. **Electrical tests.** The Molex 1054440001 plug is rated 10 Gbit/s USB
   3.2 Gen 2; the passive USB-C path is not USB4/40 Gbit/s. Verify VBUS
   current, CC behavior, ESD and fuse protection, the 500 mA Input Module
   limit, and USB 2.0 enumeration on the Type-A port. High-speed signal
   integrity and E-marked-cable behavior are not validated by layout alone.
5. **Laptop port choice.** Confirm that the selected Input Module / Mid Plate
   interface is an unused hub port on the target FW16 configuration.
6. **Mechanical fit.** Measure the port opening centers and heights against
   a physical card or dimensioned Framework drawing, and check the PCB,
   connector shells, host plug, flex, and lid in a nonconductive mock-up.

## What is not established by the sources

- The forum post has no board, schematic, CAD files, Gerbers, or trimmed
  shell dimensions.
- The photos do not fix connector centers, flex bend radius, pad orientation,
  cable copper routing, or exact internal clearances.
- The schematic is a connector-level design. The USB-C 1:1 pass-through
  follows open-hardware GoARKS USB-C-thru practice, but high-speed routing
  and E-marked-cable behavior are not tested. The FPC function order matches
  two published reference adapters, but physical orientation is not verified.
- The ESD array, choke, and fuse are proposed parts, not the forum author's
  BOM; BOARD_ID R1 is DNP per the reference adapters.

## Checks and outputs

Run `make check` before sharing a change. `make fab` runs `make check` and
preflight, then writes per-board Gerber and drill packages with a zip,
schematic PDFs, and BOM and position CSV files under `build/fab/`. These are
generated outputs: do not commit them. Regenerate them with `make fab`.
`BOM.csv` holds the sourced parts, MPNs, footprints, ratings, and verification
notes. The fabrication order notes are in
[README.md](README.md#fabrication-order-notes).

## References

- [Original community concept and BOM](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437)
- [Framework Expansion Cards repository and board template](https://github.com/FrameworkComputer/ExpansionCards)
- [Framework InputModules repository and pogo footprint](https://github.com/FrameworkComputer/InputModules)
- [Amphenol 12402075E512A USB4 Gen3 USB-C receptacle](https://www.amphenol-cs.com/product/12402075e512a.html) and [drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402075.pdf)
- [Heling UB21F-B011-HLRG23-P listing](https://www.lcsc.com/product-detail/C17702063.html)
- [Molex 1054440001 host plug](https://www.molex.com/en-us/products/part-detail/1054440001)
- [Molex 503480-0800 FPC connector](https://www.molex.com/en-us/products/part-detail/5034800800)
- [Framework Input Modules README and pinout](https://github.com/FrameworkComputer/InputModules/blob/main/README.md)
- [cscott ExternalEnclosureFW16 SpringAdapter](https://github.com/cscott/ExternalEnclosureFW16) and [BBBSnowball FW16 adapter2](https://github.com/BBBSnowball/fw16/tree/main/electrical/adapter2)
- [GoARKS USB-C-thru open-hardware USB-C paddle card](https://github.com/GoARKS/USB-C-thru)
- [ST USBLC6-2SC6 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf), [Coilcraft 0805USB datasheet](https://www.coilcraft.com/getmedia/ce4aa2f5-bab8-483b-8648-08c605ae7422/0805usb.pdf), and [Littelfuse 0805L050WR listing](https://www.digikey.com/en/products/detail/littelfuse-inc/0805L050WR/1212822)
- Additional source links and caveats: [`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md)
