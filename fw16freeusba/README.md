# FW16 dual USB expansion card recreation

This repository is **rev 1.1 of a routed, two-board design**. It is not yet
verified on hardware. The design models the Framework Laptop 16 forum concept
with a USB-C expansion-card plug and an additional USB 2.0 Type-A port fed
from an unused Input Module interface. The source post's five images are in
`reference/`.

Do not order boards or machine the case until the hardware checks in
`DESIGN_STATUS.md` are complete. In particular, the trimmed receptacle fit,
the flex pad orientation on the target Mid Plate, the flex stack-up and bend
path, and the USB-C signal integrity are not verified.

## Boards

`normal_pcb.kicad_pcb` is the 26 x 30 x 0.8 mm card board. It has placed and
routed footprints for the framework Molex 1054440001 USB-C host plug (J1),
the trimmed Amphenol 12402075E512A USB-C receptacle (J2), the trimmed Heling
UB21F-B011-HLRG23-P USB-A receptacle (J3), the Molex 503480-0800 8-pin FPC
connector (J4, Molex SD-503480-001 land pattern with the nail pads offset 2.5 mm toward the cable entry), the Coilcraft 0805USB-901MLC common-mode choke (L1), the ST
USBLC6-2SC6 ESD array (D2), the Littelfuse 0805L050WR PTC fuse (F1), and the
DNP BOARD_ID pull-down R1. The board uses 0.15 mm tracks, 0.4/0.2 mm vias,
0.12 mm clearance, 0.2 mm copper-to-edge clearance, and 0.8 mm thickness. Both
boards pass KiCad ERC and DRC with 0 errors, 0 unconnected pads, and 0
schematic parity issues.

J2 and J3 use trimmed shield land patterns. J2 keeps the two upper-inner
shield slots and removes the outer-upper, outer-lower, and lower-inner slot
rows. J3 removes all four shield slots. Both trimmed footprints need a
physical fit check on purchased samples. The board outline has the front
connector cutouts, the inboard rail step and J1 plug tab, and two 2.2 mm
mounting cutouts at (1.7, 19.5) and (24.3, 19.5) mm. It has no lock-pin hole.

`flex_pcb.kicad_sch` and `flex_pcb.kicad_pcb` are rev 1.1 of the flex cable.
The board uses the low-confidence 32 x 38 mm photo-estimated perimeter, a
2 x 4 pogo pad footprint at the wide end (J5, 2.0 mm pitch, 1.5 mm pads), and
a 4.50 mm wide insertion tongue at the narrow end (J6) with eight
0.35 x 2.00 mm gold contact fingers at 0.50 mm pitch. Eight single-layer
F.Cu traces connect the nets `/FPC_1` to `/FPC_8`. The flex is 0.12 mm thick
in KiCad; the required 0.30 ± 0.05 mm total thickness including a
4.50 x 3.00 mm polyimide stiffener at J6 is marked on the fab layer but is
not modeled. The pogo orientation, flex stack-up, bend
radius, and insertion direction are not verified.

## Model

Open `dual_usb_expansion.scad` in OpenSCAD. The default exploded assembly
shows the tray, USB-C and USB-A connector placeholders, the inboard host
USB-C plug placeholder, PCB placeholder, FPC path, and separate inset lid.
Change `exploded = false` for an installed arrangement, or toggle `show_board`,
`show_connectors`, `show_fpc`, and `show_cover`. Set the `part` parameter to
`"shell"`, `"cover"`, `"pcb"`, or `"connectors"` to export one piece.

The shell uses Framework's 30 x 32 x 6.8 mm envelope, 1.5 mm side walls and
floor, and an inset lid with 0.25 mm clearance. The PCB model uses the official
template hole positions: 2.2 mm holes at x = 1.7 and 24.3 mm, 19.5 mm from the
front edge, with matching standoff bosses at y = 20.5 mm in card coordinates.
The port opening centers and connector body envelopes remain photo-scaled
estimates. The SCAD PCB is a simplified placeholder and does not reproduce the
routed board copper or every outline feature. The hard-coded latch-pin
clearance is in the shell only; the PCB model has no lock-pin hole.

`case.scad` exports the shell, lid, or PCB separately. See `DESIGN_STATUS.md`
and `MEASUREMENTS.md` for the checks still required before fabrication.

## Build checks and outputs

`Makefile` holds the checks and export commands. Generated files go to
`build/`, which git ignores.

```sh
make check     # KiCad ERC + DRC on both boards, OpenSCAD STL export
make bom       # Schematic BOMs into build/
make fab       # Gerbers, drill, BOM, position CSV, schematic PDFs and zips into build/fab
make stl       # Shell, cover and PCB placeholder STL into build/stl
make clean
```

`make check` runs ERC with errors only and DRC at full severity plus schematic
parity on both boards. `make fab` runs `make check` first, stops on a board
with no footprints or no routed copper (`FORCE=1` is only for testing the
export path), and writes:

- `build/fab/normal_pcb-fabrication.zip` and `build/fab/flex_pcb-fabrication.zip`:
  Gerbers, drill files and drill report, plus a drill map.
- `build/fab/normal_pcb-schematic.pdf` and `build/fab/flex_pcb-schematic.pdf`.
- `build/fab/assembly/`: `<board>-bom.csv` (DNP excluded) and `<board>-pos.csv`
  (SMD parts only).

Do not commit fabrication outputs; regenerate them with `make fab`. `BOM.csv`
records the parts, MPNs, footprints, ratings and verification notes.

## Fabrication order notes

These notes describe the files, not a release. Do not order until the hardware
checks below are complete.

- **Normal board:** 2 layers, `0.80 mm` thick, `1 oz` copper, `26 × 30 mm`.
  Lead-free HASL or ENIG; ENIG is safer for the fine-pitch mid-mount `J2` and
  straddle-mount `J1` pads.
- **Normal board clearances:** tracks `0.15 mm`, clearance `0.12 mm`, vias
  `0.40/0.20 mm` (annular ring `0.10 mm`, which meets the manufacturer rule of
  a via diameter at least `0.10 mm` larger than the hole). Copper stays
  `0.20 mm` from the routed edge, except the four corner pads of `J1` at
  `0.11 mm`, which follow the `Molex 105444` footprint tab profile
  (`normal_pcb.kicad_dru`). Ask the fab to confirm that clearance.
- **Normal board routed and drilled features:** the front connector cutouts,
  the inboard rail step, the `J1` plug tab, and two `2.2 mm` mounting holes
  are on `Edge.Cuts`. Drills: 22 × `0.20 mm` vias and 6 × `0.70 mm` plated
  holes (two of them `0.70 × 1.90 mm` slots at `J2`). There are no non-plated
  holes.
- **Normal board assembly:** the BOM and position files cover the 6 SMT parts
  on `F.Cu` (`D2`, `F1`, `J1`, `J2`, `J4`, `L1`). `R1` is DNP. `J3` is
  through-hole. `J1` and `J2` have pads on both faces: order double-sided SMT
  or hand-solder those two. Use `BOM.csv` for the MPNs; the schematic BOM has
  no manufacturer part numbers.
- **Flex board:** one `F.Cu` copper layer, `0.12 mm` body, 32 × 38 mm
  photo-estimated outline, no holes. Order a polyimide stiffener
  `4.50 × 3.00 mm` (3 mm minimum length) on the back at the `J6` contact
  fingers so the insertion end is `0.30 ± 0.05 mm` total thickness. The
  insertion cable width is `4.50 ± 0.05 mm` with `2-R0.3` tip corners; the
  eight fingers are `0.35 × 2.00 mm` exposed/gold-plated pads at `0.50 mm`
  pitch, flush with the insertion edge by design (Molex SD-503480-001
  applicable FPC dimension). `flex_pcb.kicad_dru` exempts only `J6` from the
  edge-clearance rule. The stiffener note is on the `F.Fab` Gerber
  (`flex_pcb-F_Fab.gbr`). The flex is bare copper with no parts; the position
  CSV lists `J6` only and is for reference.
- **Verify the flex before ordering:** the outline, `J5`/`J6` orientation, pin
  1, stack-up and bend path are not verified. See the blockers below.

## Remaining hardware checks

- Measure purchased trimmed J2 and J3 samples in the case and on the board.
- Verify the flex pogo orientation, pin 1, Mid Plate mapping, bend path,
  stiffener, and stack-up on the target laptop.
- Verify the Heling drawing against the purchased UB21F-B011-HLRG23-P sample.
- Test USB-C charging, USB 2.0 data, and the passive high-speed path; the
  Molex 105444 plug limits the USB-C path to 10 Gbit/s.
- Confirm that the chosen port is an unused hub port on the target FW16.

## Reference images

- `reference/fw16-fats1-model.jpeg`
- `reference/fw16-fats1-ribbon.jpeg`
- `reference/fw16-fats1-underside.jpeg`
- `reference/fw16-fats1-side.jpeg`
- `reference/fw16-fats1-charging.jpeg`

Internet research notes are collected in `LITERATURE_RESEARCH.md`.
