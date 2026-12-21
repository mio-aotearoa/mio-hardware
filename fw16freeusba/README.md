# FW16 dual USB expansion card recreation

This repository is a **concept recreation, not fabrication-ready hardware**.
It models the Framework Laptop 16 forum concept with a USB-C expansion-card
plug and an additional USB 2.0 Type-A port fed by an unused Input Module
interface. The source post's five images are saved in `reference/`.

Do not order the current PCB outlines or machine the case from these files.
Exact connector positions, the flex cable pin mapping and stack-up, and several
internal clearances are not established by the available source material.
`DESIGN_STATUS.md` lists the facts, assumptions, and physical measurements
needed before a functional prototype can be laid out.

## Model

Open `dual_usb_expansion.scad` in OpenSCAD. The default exploded assembly shows
the tray, USB-C and USB-A connector placeholders, the inboard host USB-C plug
placeholder, PCB placeholder with mounting holes, FPC path, and separate inset
lid. Change `exploded = false` for an installed arrangement, or toggle
`show_board`, `show_connectors`, `show_fpc`, and `show_cover`. Set the `part`
parameter near the top to `"shell"`, `"cover"`, `"pcb"`, or `"connectors"` to
export or inspect one piece. Main dimensions, port positions, and the
host-plug tongue length are at the top of the file. The shell uses Framework's
1.5 mm side walls and floor, and the lid fits inside the cavity with 0.25 mm
clearance. The placeholder connector bodies pass through the PCB plane, so the
PCB placeholder has edge cutouts for the USB-C and USB-A bodies, an inboard
notch for the host-plug body, and a round hole for the lock pin. The low USB-A
body sits in a floor pocket. The standoff bosses use placeholder positions at
x = 3.7 mm and 26.3 mm, y = 18 mm. They are not Framework's reference boss
positions, which sit under the USB-A body, and the photographed prototype has
no PCB fixtures at all; recheck the retention layout for a real board. See
`DESIGN_STATUS.md`.

`case.scad` exports the shell, lid, or PCB separately. `normal_pcb.kicad_pcb`
follows the PCB placeholder outline only, with no footprints or copper;
`normal_pcb.kicad_pro` and `normal_pcb.kicad_sch` add a connector-level concept
schematic. That schematic draws the USB-C plug to receptacle pins 1:1 and
assumes the FPC pin order follows the Input Module pogo table. Both are
unverified assumptions, and the choke, ESD, fuse, and BOARD_ID values are TBD.
`flex_pcb.kicad_pcb` is a photo-derived shape study, not a flex circuit: it has
no copper, pads, or connector footprint. Its project and schematic files are
straight 1:1 placeholders with unverified pad orientation. See
[`MEASUREMENTS.md`](MEASUREMENTS.md) for evidence and uncertainty. The forum
author names Mid Plate cable connector parts 10156000-051100LF and
10156001-051100LF; that does not establish their mapping to the custom flex
or the laptop-side pinout.

Internet research notes and additional references are collected in
[`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md).

## Prototype readiness

The supported parts and measurements are not enough to assign a safe flex
pinout or place the two receptacles. The Input Module pogo pad map is known,
but its orientation on the custom flex and the Mid Plate cable's laptop-side
mapping are not. The forum author trimmed the outer limbs of both female
receptacles, and the trimmed footprint is not published. Amphenol lists the
`12402075E512A` receptacle as USB4 Gen3 (40 Gbit/s), but GCT lists the
`USB4155-03-C` host plug as USB 3.2 Gen 2 (10 Gbit/s), so the passive USB-C path
is rated at 10 Gbit/s unless another plug is used. The model and schematic
files are still concept studies, not fabrication data. See
[`DESIGN_STATUS.md`](DESIGN_STATUS.md) for the concrete checks required before
fabrication.

## Reference images

- `reference/fw16-fats1-model.jpeg`
- `reference/fw16-fats1-ribbon.jpeg`
- `reference/fw16-fats1-underside.jpeg`
- `reference/fw16-fats1-side.jpeg`
- `reference/fw16-fats1-charging.jpeg`
