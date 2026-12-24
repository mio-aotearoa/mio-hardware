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
  `pcb/build_board.py` rebuilds the earlier two-sided placement from the
  fwair card, so it must not run on the one-side board; `pcb/build_schematic.py`
  generates the schematic and symbol library from the board. `pcb/Makefile`
  holds the check and fabrication targets.
- [Board review](board-review.md): the checks that pass on the earlier
  two-sided routed board, the problems it found, and how to repeat them.
- [One-side layout](card-plan.md#one-side-layout): every assembled part is on
  F.Cu, so the card is soldered on one face. The ten test pads are bare copper
  on B.Cu.
- [OpenSCAD card fit model](mechanical/card-fit.scad). The model uses the
  Framework reference 30 × 32 × 6.8 mm card and a 26 × 30 × 0.8 mm PCB. It
  places the RP2354A block, the STCC4 and SHT40 sensors at the vented exposed
  end, and the O₂ front-end. The pod is a size envelope only.
- [Expansion card clearance study](clearance.scad): a section through the
  case and the bare O₂ sensor that shows the height conflict.

The board is a fully routed 4-layer one-side placement (solid `In1.Cu` GND
plane, `F.Cu`/`B.Cu` GND pours, `In2.Cu` signal/power layer, SHT40 & STCC4
copper keepouts) passing strict `make check` with **0 ERC errors, 0 DRC errors
or warnings, 0 unconnected items, and 0 schematic parity errors**. The CO₂ I²C
pair runs from GPIO16/GPIO17 (U1 pins 27 and 28) to the sensor test pads.
GPIO4/GPIO5 on the left column stay unused.

Checks and fabrication outputs:

```sh
cd pcb
make check   # ERC, DRC with schematic parity, BOM, 3D models, one-side check
make fab     # gerbers, drill, schematic PDF, BOM, placement, zip -> build/fab/
```

`build/fab/` is not committed. Run `make fab` to regenerate it.

All 21 assembly BOM rows carry an LCSC part number (58 placed parts, all on
`F.Cu`). Seventeen rows reuse parts already on hand from LCSC order
`SO2612206381` (including `P1` YWF `PTCMW-H16B-023` `C54829850`, `U2` Diodes
`AP2127K-3.3TRG1` `C156285`, `D1` `TPD2EUSB30DRTR-TP` `C2844720`, and `C7`
0603 10 µF `C96446`). Only four active parts need to be ordered for the card
PCB: `U3` (`STCC4-D-R3` `C49191471`), `U4` (`SHT40-AD1B-R3`/`-R2`
`C2848306`/`C2909890`), `U5` (`TLV2333IDGKR` `C527573`), and `L1`
(`AOTA-B201610S3R3-101-T` `C42411119`). Do **not** substitute `muRata
LQM2MPN3R3NG0L` (`C98035`) for `L1` (multilayer ferrite fails RP2350 SMPS
`Isat ≥ 1.5 A` / ±20% spec). Both `STCC4` and `SHT40` require **no-clean
solder paste only — never board-wash or ultrasonically clean**. See
[card-plan.md](card-plan.md#production-bom-and-sourcing) for the full table
and off-board O₂ pod parts.

The placement file lists 58 parts, all on the top side. `J1`, `JP1` (cuttable
`+3V3` → `SENSOR_VCC` net-tie), the ten bottom test pads (`TP1–TP10`), and the
mounting holes (`H1`, `H2`) are excluded from the BOM and placement files. The
bench test pads are TP1 +3V3, TP2 GND, TP3 VBUS, TP4 SENSOR_VCC, TP5 nRST,
TP6 BOOT_PAD, TP7 SWCLK, TP8 SWDIO, TP9 CO2_SDA, and TP10 CO2_SCL. The
reference designators must not end in a letter: `kicad-cli` then treats the
part as unannotated and refuses the BOM export.

## Measurement limits

| Channel | Candidate | Specified range | Interface |
| --- | --- | --- | --- |
| CO₂ | Sensirion STCC4 with SHT40 | 400–5,000 ppm | I²C at 0x64 by default |
| O₂ | EC Sense 01-ES1-O2-25-01 | 0–25% vol. | Three-electrode amperometric cell |

The STCC4 infers CO₂ from thermal conductivity and assumes an air-like gas
mixture. If O₂ or another background gas varies, the reported CO₂ can shift
even at constant actual CO₂. Treat its CO₂ output as valid only within the
ambient-air conditions verified on the bench. The built-in automatic self
calibration assumes the sensor sees fresh air of about 400 ppm at least once
per week (datasheet §1.1.2). Compare against an independent
optical CO₂ reference before using the two readings in variable-O₂ air.
[Sensirion STCC4 datasheet D1, §§1.1.1 and 2.5](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf)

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
- Pour GND on the front and back copper. Rule areas keep the pour and all
  traces off the SHT40 body, and keep the pour off the STCC4 cap, so the two
  sensors do not couple to the board.
- For the bare ES1 cell, keep a three-electrode potentiostat, a low-offset
  transimpedance stage, and an ADC on the card. J1 is a 4-pad cable pigtail to
  the passive cell carrier in the external pod. Confirm the vendor's bias and
  load circuit before picking feedback gain or assigning the footprint.

See the [card placement and fit plan](card-plan.md) for the envelope,
placement coordinates, height budget, air path, pin map, and O₂ cell fit
study.

## Rebuild the card board and schematic

Run from the repository root with a Python that can import KiCad's `pcbnew`
module. KiCad ships one: on macOS it is
`/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9`.

```sh
KI_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9
$KI_PY fwair-o2-co2/pcb/build_board.py
$KI_PY fwair-o2-co2/pcb/build_schematic.py
```

`build_board.py` reads the routed fwair card board and writes the card as an
unrouted **two-sided** placement. Do not run it on the current board: it would
put the parts back on both faces and drop the one-side layout. Use it only if
you go back to two-sided assembly. The 3D bodies for the STCC4, SHT40, RP2350A, L1, USB-C plug P1
(`PTCMW_H16B_023.wrl`), and SOT-723 ESD diode D1 (`SOT_723.wrl`) are in
`pcb/o2-co2.3dshapes/`; the KiCad libraries have no model for those parts.
`build_schematic.py` reads the card board and writes the schematic.
`route_board.py` routes the 4-layer one-side board and fills the `GND` pours;
then `make check` verifies ERC, DRC (slot cutouts, hole clearance, sensor
copper keepouts, schematic parity), BOM, 3D models, and that every assembled
part is on `F.Cu`.

Every placed part has a 3D body, so the KiCad 3D viewer shows the whole card.
The six local WRL bodies serve U3, U4, U1, L1, P1, and D1; the other parts use
the stock KiCad models by their `.step` names, as KiCad 10 ships them. J1, JP1,
the test pads, and the mounting holes are bare copper or holes, so they have no
body. `make models` checks that every model file exists. It warns when the
local stock library is compressed to `.stpZ` (Nix, Gentoo with the `stpz`
flag): there the names miss and the stock parts do not show in the 3D viewer,
though the board is correct for a standard KiCad 10.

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
The base is the stock Framework reference base with a rectangular 8.3 × 2.5 mm
opening through the plug end wall, and the lid includes a 0.40 mm internal
relief pocket above the `PTCMW-H16B-023` rear housing (3.65 ± 0.15 mm tall).
The pod in the model is a size envelope only.

Open [clearance.scad](clearance.scad) in OpenSCAD for a section through the
case and the bare O₂ sensor. It illustrates the height conflict using the
existing case wall assumptions.

```sh
openscad -o /tmp/fwair-o2-co2-clearance.csg fwair-o2-co2/clearance.scad
```
