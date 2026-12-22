# Framework O₂ and CO₂ card

A Framework expansion card that logs room-air CO₂ in ppm and O₂ in percent
by volume. It is an alternative to the [fwair 21VOC card](../fwair/README.md).
The card holds an RP2354A USB block, a Sensirion STCC4 CO₂ sensor with its
SHT40 compensation sensor, and the O₂ analog front-end. The bare ES1-O2 cell
does not fit in the card envelope. It sits in an external pod on a 4-wire
cable.

## Build files

- [Card placement and fit plan](card-plan.md): envelope, placement
  coordinates, height budget, air path, pin map, BOM change, and O₂ cell fit
  study.
- [KiCad card project](pcb/o2-co2-card.kicad_pro), [schematic](pcb/o2-co2-card.kicad_sch),
  and [PCB](pcb/o2-co2-card.kicad_pcb). The 4-layer, 0.8 mm board reuses the
  fwair card Rev A RP2354A and USB-C block. It adds the thermal slots, STCC4
  U3, SHT40 U4, O2 front-end U5, J1 pod pads, and the sensor passives.
  `pcb/build_board.py` builds the board; `pcb/build_schematic.py` generates
  the schematic and symbol library from the board. `pcb/Makefile` holds the
  check and fabrication targets.
- [OpenSCAD card fit model](mechanical/card-fit.scad). The model uses the
  Framework reference 30 × 32 × 6.8 mm card and a 26 × 30 × 0.8 mm PCB. It
  places the RP2354A block, the STCC4 and SHT40 sensors at the vented exposed
  end, and the O₂ front-end. The pod is a size envelope only.
- [Expansion card clearance study](clearance.scad): a section through the
  case and the bare O₂ sensor that shows the height conflict.

The PCB is routed except for two connections: the CO₂ I²C pair from U1 pads 7
and 8. DRC reports no clearance, hole, edge, or parity violations under the
JLCPCB rule set in `pcb/o2-co2-card.kicad_dru`, and it reports exactly those two
unconnected pads. The QFN-60 0.4 mm escape at x ≈ 144.2–144.7 mm is the only
channel out of that pad corner. It fits one track and is closed by the +3V3
via, the XIN/XOUT crystal tracks, and the bottom-side decoupling caps, so the
second net has no path in this placement. Close it by moving C19 or by
re-spinning U1; see the layout gates in the plan.

Checks and fabrication outputs:

```sh
cd pcb
make check   # ERC, DRC with schematic parity, BOM; fails on the two open pads
make fab     # gerbers, drill, schematic PDF, BOM, placement, zip -> build/fab/
```

`build/fab/` is not committed. Run `make fab` to regenerate it. Add
`ALLOW_UNROUTED=1` to produce review files before the two open pads are closed;
those files must not be used to order boards.

## Measurement limits

| Channel | Candidate | Specified range | Interface |
| --- | --- | --- | --- |
| CO₂ | Sensirion STCC4 with SHT40 | 400–5,000 ppm | I²C at 0x64 by default |
| O₂ | EC Sense 01-ES1-O2-25-01 | 0–25% vol. | Three-electrode amperometric cell |

The STCC4 infers CO₂ from thermal conductivity and assumes an air-like gas
mixture. If O₂ or another background gas varies, the reported CO₂ can shift
even at constant actual CO₂. Treat its CO₂ output as valid only within the
ambient-air conditions verified on the bench. Compare against an independent
optical CO₂ reference before using the two readings in variable-O₂ air.
[Sensirion STCC4 datasheet, §§1.1 and 2.5](https://sensirion.com/media/documents/6AED4B15/684A889C/CD_DS_STCC4_D1_3.pdf)

The ES1-O₂ is a biased cell. Its datasheet lists a −400 to −600 mV bias,
a 100 Ω recommended load, and a −40 to −55 µA current in air. Use the exact
cell suffix when requesting the manufacturer's analog circuit. The mechanical
drawing labels the three contacts C, S, R from left to right in bottom view.
Confirm the bias polarity, load placement, and current span against the
reference circuit before connecting the bare cell.
[EC Sense ES1-O₂-25-01 datasheet, technical specifications and dimensions](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf)

## Card design summary

- Reuse the RP2354A USB architecture from [fwair](../fwair/pcb/placement-plan.md).
  Keep the Framework USB-C plug, ESD protection, series resistors, RP2354A,
  crystal, 3.3 V regulator, and core inductor.
- Run the STCC4 and SHT40 at 3.3 V. The SHT40 sits on the STCC4 dedicated
  compensation bus (`SDA_C`, `SCL_C`), with no pull-ups on that bus. Place
  both near the same lid vent and thermally isolate them from the MCU and the
  laptop chassis with the PCB thermal-relief slots.
- For the bare ES1 cell, keep a three-electrode potentiostat, a low-offset
  transimpedance stage, and an ADC on the card. J1 is a 4-pad cable pigtail to
  the passive cell carrier in the external pod. Confirm the vendor's bias and
  load circuit before picking feedback gain or assigning the footprint.

See the [card placement and fit plan](card-plan.md) for the envelope,
placement coordinates, height budget, air path, pin map, and O₂ cell fit
study.

## Rebuild the card board and schematic

Run from the repository root with KiCad's pcbnew Python module:

```sh
python3 fwair-o2-co2/pcb/build_board.py
python3 fwair-o2-co2/pcb/build_schematic.py
```

`build_board.py` reads the routed fwair card board and writes
`o2-co2-card.kicad_pcb`. To re-route, export Specctra DSN from the board, run
FreeRouting (`-de board.dsn -do board.ses`), and import the SES back into the
board. Check the result with DRC after every route: FreeRouting does not see
the slot cutouts, hole clearance, or the sensor copper keepouts.

## Generate views and print files

Run from the repository root:

```sh
# Check the fit model and print the height budget.
openscad -o /tmp/o2-co2-card.csg fwair-o2-co2/mechanical/card-fit.scad

# Print base and ventilated lid (put STLs in a git-ignored folder).
mkdir -p fwair-o2-co2/mechanical/stl
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-base.stl \
    -D 'print_part="base"' fwair-o2-co2/mechanical/card-fit.scad
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-lid.stl \
    -D 'print_part="lid"' fwair-o2-co2/mechanical/card-fit.scad

# View the interior with the shell hidden.
openscad -D 'show_shell=false' fwair-o2-co2/mechanical/card-fit.scad
```

The STL files are nominal fit models; they are not a finished enclosure.
The base is the stock Framework reference base. The pod in the model is a
size envelope only.

Open [clearance.scad](clearance.scad) in OpenSCAD for a section through the
case and the bare O₂ sensor. It illustrates the height conflict using the
existing case wall assumptions.

```sh
openscad -o /tmp/fwair-o2-co2-clearance.csg fwair-o2-co2/clearance.scad
```
