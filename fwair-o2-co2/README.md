# Framework O₂ and CO₂ card concept

An alternative to the [fwair 21VOC card](../fwair/README.md) for logging
room-air CO₂ in ppm and O₂ in percent by volume. The first revision is a
routed bench carrier for a Raspberry Pi Pico 2 and two sensor modules. The
card design for the Framework expansion card envelope is in the
[card placement and fit plan](card-plan.md) and the
[card fit model](mechanical/card-fit.scad).

## Build files

- [Card placement and fit plan](card-plan.md) and
  [OpenSCAD card fit model](mechanical/card-fit.scad). The model uses the
  Framework reference 30 × 32 × 6.8 mm card and a 26 × 30 × 0.8 mm PCB.
  It places the RP2354A block, the STCC4 and SHT40 sensors at the vented
  exposed end, and the O₂ front-end. The bare ES1-O2 cell does not fit in
  the card; it goes in an external pod on a 4-wire cable.
- [KiCad project](pcb/o2-co2-bench.kicad_pro), [schematic](pcb/o2-co2-bench.kicad_sch),
  and [routed PCB](pcb/o2-co2-bench.kicad_pcb). The 48 × 58 mm carrier uses
  two copper layers, a 1.6 mm board, and four 2.7 mm mounting holes.
- [OpenSCAD assembly and printable tray](bench-tray.scad). The 105 × 67 mm
  tray has four pilot-hole bosses for the carrier and open nests for the two
  sensor modules. The board and module solids are nominal fit models.
- [Expansion card clearance study](clearance.scad).

Mount a Pico 2 with its micro-USB connector toward U1 pins 1 and 40. Solder
it to the carrier with two straight 1 × 20 headers at 2.54 mm pitch. Fit
two vertical 1 × 4 2.54 mm male headers at J1 and J2. Secure the carrier to
the tray bosses with M2.5 × 5 mm thread-forming screws.
Use removable mounting tape on the underside of the sensor boards in their
nests. Leave the sensing ports exposed. J1 and J2 use pin headers, so use a
Qwiic-to-header pigtail for the CO₂ board and a harness adapter for the O₂ module.

To regenerate fabrication files and the tray from the repository root:

```sh
board=fwair-o2-co2/pcb/o2-co2-bench.kicad_pcb
fab=fwair-o2-co2/pcb/fab
mkdir -p "$fab/gerbers" "$fab/drill"
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o "$fab/gerbers/" "$board"
kicad-cli pcb export drill --format excellon --excellon-separate-th -o "$fab/drill/" "$board"
openscad -o "$fab/o2-co2-bench-tray.stl" -D 'view="tray"' fwair-o2-co2/bench-tray.scad
```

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

## Bench prototype

Use the SparkFun SEN-31536 breakout for STCC4 and SHT40. Its SHT40 is wired
to the STCC4's dedicated compensation bus. For oxygen, use the UART version
of the factory-calibrated TB200B module containing the ES1 cell, part
`04-TB200B-ES1-O2-25%-01`. This lets the bench prototype exercise both sensor
channels while the card's analog interface is still being evaluated.
[SparkFun reference schematic](https://cdn.sparkfun.com/assets/3/a/7/a/2/SparkFun_Qwiic_CO2_Sensor_STCC4.pdf),
[EC Sense TB200B datasheet, ordering and electrical sections](https://ecsense.com/wp-content/uploads/2021/03/TB200B-ES1ES4-O2_Datasheet_V3.0_20250812.pdf)

| Carrier pin | Pico 2 source or signal | Sensor connection |
| --- | --- | --- |
| J1.1 | GND | STCC4 breakout GND |
| J1.2 | Pin 36, 3V3 OUT | STCC4 breakout 3.3 V |
| J1.3 | Pin 6, GP4 / I²C0 SDA | STCC4 breakout SDA |
| J1.4 | Pin 7, GP5 / I²C0 SCL | STCC4 breakout SCL |
| J2.1 | Pin 40, USB VBUS | Red, module VCC |
| J2.2 | GND | Black, module GND |
| J2.3 | Pin 1, GP0 / UART0 TX | Yellow, module RX |
| J2.4 | Pin 2, GP1 / UART0 RX | Green, module TX |

The schematic and PCB nets follow the Pico 2 pins: `O2_TX` is UART0 TX on GP0
(J2.3, module RX) and `O2_RX` is UART0 RX on GP1 (J2.4, module TX).

Use the breakout's pull-ups for the initial I²C connection and verify address
`0x64`. The TB200B UART uses 9600 baud, 8 data bits, no parity, and one stop
bit. It starts in query/response mode. Verify command and frame format on the
purchased module before parsing O₂. Keep the UART signals at 3.3 V with the
module powered from Pico USB VBUS. J2.1 is a power output when USB is plugged
in. Power the assembled carrier through the Pico's micro-USB port.
[Raspberry Pi Pico 2 datasheet](https://pip-assets.raspberrypi.com/categories/1005-raspberry-pi-pico-2/documents/RP-008299-DS-2-pico-2-datasheet.pdf#page=9),
[SparkFun STCC4 driver notes](https://github.com/sparkfun/SparkFun_STCC4_Arduino_Library),
[EC Sense UART protocol](https://ecsense.com/wp-content/uploads/2021/03/TB200B-O2-25-01Technical-Specification_V1.0_20200416.pdf#page=11)

1. Verify the adapter pinout against the square pin 1 pads at J1 and J2.
   With both modules disconnected, verify J1.2 is 3.3 V and J2.1 is near
   5 V when powered from USB. Disconnect USB before fitting the harnesses.
2. Bring up the CO₂ breakout using its vendor example and record CO₂,
   temperature, and RH.
3. Bring up the oxygen module independently and verify its query response
   with the correct gas type, units, and framing.
4. Log timestamped CO₂ and O₂ readings with temperature, RH, and per-sensor
   validity. Flag each channel independently during warm-up or faults.
5. Compare each channel against its reference instrument. For any planned
   non-ambient gas mixture, measure STCC4 error against the optical reference
   at fixed CO₂ while O₂ changes.

## Card integration

See the [card placement and fit plan](card-plan.md) for the envelope,
placement coordinates, height budget, air path, pin map, and O₂ cell fit
study.

- Reuse the RP2354A USB architecture from [fwair](../fwair/pcb/placement-plan.md). Run the STCC4 and SHT40 at 3.3 V with the dedicated compensation bus from the reference schematic. Place both near the same air opening and thermally isolate them from the MCU and laptop chassis.
- For the bare ES1, reserve a three-electrode potentiostat, a low-offset transimpedance stage, and ADC. Confirm the vendor's bias and load circuit before picking feedback gain or assigning the footprint. Establish headroom from the measured span and record cell-specific calibration.
- The TB200B is about 40 × 30 × 12 mm and is the bench implementation. The bare ES1 has an 11.5 mm square body, reaches 12.5 mm across its side tabs, and is 5.8 mm high before the 3.5 mm leads. With the existing 6.8 mm card envelope and 1.5 mm floor and roof, only 3.8 mm remains between the inner faces. Even a floor-seated body needs another 2 mm before accounting for its leads. The cell with its pins is 9.3 mm tip to top, 2.5 mm over the card height. Keep the O₂ cell in an external pod on a 4-wire cable from the exposed end, and keep the analog front-end on the card. The [card fit model](mechanical/card-fit.scad) shows the card and the pod envelope.
[EC Sense package drawings](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf#page=2),
[Existing fwair fit model](../fwair/mechanical/21voc-fit.scad)

Open [clearance.scad](clearance.scad) in OpenSCAD for a section through the
case and the bare O₂ sensor. It illustrates the height conflict using the
existing case wall assumptions.

```sh
openscad -o /tmp/fwair-o2-co2-clearance.csg fwair-o2-co2/clearance.scad
```
