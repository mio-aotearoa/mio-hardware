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
locations. The 21VOC manual confirms two pin styles: left-edge through-hole
pins at 2.0 mm pitch (VCC, TXD, RXD, GND) and top/bottom edge pads at 2.54 mm
pitch. The board has J2 wire pads for the through-hole row and J3 wire pads for
the edge pads, both tied to the same sensor nets. Use J3 for the edge-pad
connection. The board has one fixed orientation: F.Cu faces the lid, the module
sits on the case floor under the exposed-end cutout, and the sensing can faces
up to the lid vents. It is not designed to be flipped. Run `pcb/generate_fab.sh` to create
fabrication outputs locally; generated outputs are ignored by git, and order
notes are in [pcb/fab/README.md](pcb/fab/README.md). The remaining electrical
and fabrication limits are the sensor orientation on the physical module,
startup current, and the need for a plugged/filled via at the C9/U1 pad-54
connection. Re-check JLCPCB stock before ordering. See the placement plan for
the exact state.

The fit model uses Framework reference geometry and the 21VOC manual's nominal
18 × 15 × 3 mm module envelope. It places the module on the case floor under a
PCB relief and aligns lid vents over the sensing can. Printable STLs are in
`mechanical/stl/`: `21voc-base.stl` (base with integrated sensor cradle) and
`21voc-lid.stl` (vented lid). The manual and image confirm the pin orders and the two
pitches; check pad access and orientation on the physical module before ordering.
