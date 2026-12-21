# fwair

Air-quality sensing in a Framework Laptop Expansion Card form factor.

See the [21VOC module literature review](docs/literature-review.md) for the
source review, MCU comparison, and design questions to resolve before layout.

The first prototype targets RP2354A. See [prototype 1](docs/prototype-1.md),
the [BOM with JLCPCB stock](docs/bom.md), and the
[firmware project](firmware/21voc-rp2354a/README.md).

The Framework card's [PCB placement plan](pcb/placement-plan.md), native
KiCad project (`pcb/fwair-21voc-card.kicad_pcb` and
`pcb/fwair-21voc-card.kicad_sch`), and
[parametric fit model](mechanical/21voc-fit.scad) are preliminary. The board is
a 4-layer, 0.8 mm native KiCad layout. `pcb/build_board.py` generates the
outline, placement, and unrouted board; the saved board is fully routed.
`pcb/build_schematic.py` generates the schematic and symbol library from the
board, so the schematic pin nets match the PCB. The USB-C plug shield pads are
tied to GND. Copper, edge, hole, track-width, and hole-clearance DRC checks
pass with 0 unconnected connections. Silkscreen graphics and reference labels were removed to avoid
overlap warnings; use the placement plan and fab assembly files for reference
locations. The 21VOC connects to J3 with four short wires hand-soldered to its
castellated edge pads. The [soldering views](pcb/placement-plan.md#21voc-soldering-views)
show both module orientations and their shared J3 pinout. The carrier's F.Cu
faces the lid. In KiCad, `F.Fab` shows the module outline and edge contacts
in the cutout. The PCB Editor's 3D Viewer shows the installed module. Both
views default to the sensing can facing the lid vents. Run `pcb/generate_fab.sh` to create
fabrication outputs locally; generated outputs are ignored by git, and order
notes are in [pcb/fab/README.md](pcb/fab/README.md). The remaining electrical
and fabrication limits are the sensor orientation on the physical module,
startup current, and the need for a plugged/filled via at the C9/U1 pad-54
connection. Re-check JLCPCB stock before ordering. See the placement plan for
the exact state.

The fit model uses Framework reference geometry and the 21VOC manual's nominal
18 × 15 × 3 mm module envelope. It places the module on the case floor under a
PCB relief and aligns lid vents over the sensing can. Set `sensor_face` to
`"up"` or `"down"` for the two fit views. Generate the printable base and lid
locally with the [OpenSCAD commands](pcb/placement-plan.md#layout-gate).
