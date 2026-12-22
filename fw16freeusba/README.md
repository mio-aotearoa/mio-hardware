# FW16 dual USB expansion card recreation

This repository is a **concept recreation, not fabrication-ready hardware**.
It models the Framework Laptop 16 forum concept with a USB-C expansion-card
plug and an additional USB 2.0 Type-A port fed by an unused Input Module
interface. The source post's five images are saved in `reference/`.

Do not order the current PCB outlines or machine the case from these files.
Exact connector positions, trimmed connector footprints, the flex cable
orientation and stack-up, and several internal clearances are not established
by the available source material.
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
schematic. That schematic draws the USB-C plug to receptacle pins 1:1, like
the open-hardware GoARKS USB-C-thru design. It uses the Framework Input Module
pogo function order, which matches the cscott SpringAdapter and BBBSnowball
reference adapters, and marks the BOARD_ID resistor DNP. The choke, ESD array,
and fuse are now proposed real parts: Coilcraft 0805USB-901MLC (500 mA),
ST USBLC6-2SC6, and Littelfuse 0805L050WR (500 mA PTC). These are design
proposals, not the forum author's BOM. Connector footprints, placement, and
copper are still missing. A local footprint library now holds the Coilcraft
0805USB land pattern and a copy of the Framework pogo footprint; the other
connector footprints (including the UNE USB402 candidate plug) are not built.
`flex_pcb.kicad_pcb` is a photo-derived shape study,
not a flex circuit: it has no copper, pads, or connector footprint. Its project
and schematic files use the same pogo function order, but the physical pad
orientation is still unverified. See
[`MEASUREMENTS.md`](MEASUREMENTS.md) for evidence and uncertainty. The forum
author names Mid Plate cable connector parts 10156000-051100LF and
10156001-051100LF. A USB-relevant pinout for the `10156000-051100LF` Mid
Plate connector is now recorded in `MEASUREMENTS.md` from the Framework
Laptop 16 mainboard interface schematic PDF. It is a sourced reading, not a
continuity-verified mapping for this build. The flex orientation, custom cable,
and trimmed receptacle footprints remain unverified.

Internet research notes and additional references are collected in
[`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md).

## Prototype readiness

The supported parts and measurements are not enough to place the two
receptacles or lay out the flex. The pogo function order is supported by
Framework's pin map and two independent reference adapters, but the pad
orientation on the custom flex and the Mid Plate cable's laptop-side mapping
still need physical checks. The forum author trimmed the outer limbs of both
female receptacles, and the trimmed footprint is not published. Trimming and
connector placement remain the main mechanical blockers. Amphenol lists the
`12402075E512A` receptacle as USB4 Gen3 (40 Gbit/s), but GCT lists the
`USB4155-03-C` host plug as USB 3.2 Gen 2 (10 Gbit/s), so the passive USB-C path
is rated at 10 Gbit/s unless another plug is used. Straight-through USB-C wiring
is supported by an open-hardware paddle-card design, but high-speed signal
integrity and E-marked-cable behavior still need tests. The model and schematic
files are still concept studies, not fabrication data. See
[`DESIGN_STATUS.md`](DESIGN_STATUS.md) for the concrete checks required before
fabrication.

## Build checks and outputs

`Makefile` holds the checks and the export commands. Run `make check` before
sharing a change. Generated files go to `build/`, which git ignores.

```sh
make check     # KiCad ERC + DRC on both boards, OpenSCAD STL export
make fab       # Gerbers, drill files and schematic PDF into build/fab
make stl       # Shell, cover and PCB placeholder STL into build/stl
make clean
```

`make fab` stops on a board with no footprints, because that board cannot be
made. Add `FORCE=1` only to test the export path. Regenerate fabrication
outputs with `make fab`; do not commit them.

## Reference images

- `reference/fw16-fats1-model.jpeg`
- `reference/fw16-fats1-ribbon.jpeg`
- `reference/fw16-fats1-underside.jpeg`
- `reference/fw16-fats1-side.jpeg`
- `reference/fw16-fats1-charging.jpeg`
