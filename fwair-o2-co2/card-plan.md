# O2 and CO2 card: placement and fit plan (rev A)

This is the card design for the Framework expansion card envelope. The card
holds the RP2354A USB block, the STCC4 CO₂ sensor, the SHT40 compensation
sensor, and the O₂
analog front-end. The bare ES1-O2 cell does not fit in the card; it sits in
an external pod on a 4-wire cable. The fit numbers below come from
[card-fit.scad](mechanical/card-fit.scad). The ES1 body, tab, and pin sizes in
that model are read from the dimension drawing in its datasheet.

## Envelope and frames

The model uses the [Framework reference card](../magnetic-charging/design/framework_expansion_card_reference.scad):
30 × 32 × 6.8 mm card body, 26 × 30 × 0.8 mm PCB, 1.5 mm floor and lid, M2
mounting bosses.

| Item | Case frame (X, Y, Z) |
| --- | --- |
| Card body | X 0–30, Y 0–32, Z 0–6.8 |
| Interior (floor to lid underside) | X 1.5–28.5, Y 0–30.5, Z 1.5–5.3 |
| PCB | X 2–28, Y 0–30, Z 3.05–3.85 |
| Mounting holes H1, H2 | (3.7, 10.5), (26.3, 10.5), Ø2.2 |
| USB-C plug P1 | center (15.0, 31.8), 8.25 × 6.84 × 2.40 mm, Z 2.25–4.65 |

Y = 0 is the exposed end (outside the laptop when inserted). Y = 32 is the
USB-C plug end. F.Cu faces the lid (+Z).

KiCad frame mapping (same as the [fwair card](../fwair/pcb/placement-plan.md)):
`Kx = case_x + 125`, `Ky = 157 − case_y`. H1 and H2 map to (128.7, 146.5) and
(151.3, 146.5).

## Height budget

| Item | Height (mm) | Top Z (mm) | Clearance to lid underside (Z = 5.3) |
| --- | ---: | ---: | ---: |
| Space above PCB | 1.45 | — | — |
| STCC4 | 1.2 | 5.05 | 0.25 |
| SHT40 | 0.5 | 4.35 | 0.95 |
| RP2354A QFN-60 | 0.9 | 4.75 | 0.55 |
| SOT-23-5 LDO / ESD | 1.2 | 5.05 | 0.25 |
| VSSOP-8 O₂ front-end (OPA2391) | 1.1 | 4.95 | 0.35 |
| Space below PCB | 1.55 | — | — |
| 0402 passives, all on top | 0.5 | 4.35 | 0.95 |
| U1 core inductor L1, now on top | 1.0 | 4.85 | 0.45 |

All parts sit on the top face and fit under the lid with the stock 1.5 mm
roof. The STCC4 and the LDO have the smallest margin, 0.25 mm. Do not place
any part higher than 1.2 mm on the top face. The bottom face carries no part:
only the ten test pads.

## Placement

Coordinates are case-frame centers. KiCad coordinates are in brackets.

| Ref | Part / envelope | Center X, Y (KiCad X, Y) | Size X × Y × Z | Side |
| --- | --- | --- | --- | --- |
| P1 | USB-C plug, Molex 105444 | 15.0, 31.8 (140.0, 129.0) | 8.25 × 6.84 × 2.40 | edge notch |
| U1 | RP2354A | 23.6, 23.32 (148.6, 133.68) | 7.0 × 7.0 × 0.9 | top |
| Y1 | 12 MHz crystal | 16.8, 21.0 (141.8, 136.0) | 3.2 × 2.5 × 0.8 | top |
| U2 | AP2112K-3.3 LDO | 6.2, 25.6 (131.2, 131.4) | 2.9 × 2.8 × 1.2 | top |
| D1 | SRV05-4 USB ESD | 11.9, 24.1 (136.9, 132.9) | 2.9 × 2.8 × 1.2 | top |
| D2 | Status LED 0603 | 4.8, 22.7 (129.8, 134.3) | 1.6 × 0.8 × 0.8 | top |
| U3 | STCC4 CO₂ sensor | 15.0, 6.2 (140.0, 150.8) | 4.0 × 3.0 × 1.2 | top |
| U4 | SHT40 temperature/RH | 15.0, 9.6 (140.0, 147.4) | 1.5 × 1.5 × 0.5 | top |
| U5 | O₂ analog front-end | 20.2, 9.7 (145.2, 147.3) | 3.0 × 3.0 × 1.1 | top |
| J1 | O₂ pod cable pads | X = 6.0, 8.0, 10.0, 12.0; Y = 3.0 (131.0–137.0, 154.0) | 1.2 × 2.5 pads | top |
| L1 | 3.3 µH core inductor | 24.95, 28.55 (149.95, 128.45) | 2.0 × 1.6 × 1.0 | top |
| — | Remaining passives | fwair card Rev A values | — | top |

All parts are on top, because the card is assembled and soldered by hand on
one face. Test pads TP1 to TP10 are bare copper on the bottom face.

P1 is the Molex 1054440001 board-edge plug. Its shell is 8.25 × 2.40 mm and
6.84 mm long, and the whole part is 9.18 mm from the mating face to the rear.
The footprint puts the PCB edge 2.92 mm ahead of the rear end, so the shell
stands 6.26 mm past the PCB edge and 3.2 mm past the 32 mm card body. The
card therefore enters the laptop through this plug, and the case needs a
matching opening. The stock reference base has a round-ended slot 8.49 mm wide
and 2.63 mm tall, centred at Z = 3.515. At the top of this shell that slot
leaves 7.19 mm of width, so it cuts 1 mm into the shell corners. The base view
of the fit model cuts a rectangular 8.3 × 2.5 mm opening through the end wall;
print it and check the plug before you rely on it.

Two 1.0 mm wide thermal-relief slots cut through the PCB at Y = 12.0–13.0
(KiCad Y = 144.0–145.0), from X = 3.2–10.8 and X = 19.2–26.8. The ends are
round with a 0.5 mm radius: the fab routes slots, so it cannot cut a square
corner. The slots leave a 1.2 mm rail at each board edge and an 8.4 mm center
bridge for the STCC4 traces. The sensor island keeps the two mounting holes
and the vent.

The lid has a vent grille centered at (15.0, 7.4) (KiCad 140.0, 149.6):
3 columns × 4 rows of Ø1.4 mm holes at 2.0 mm pitch. The hole columns are at
X = 13, 15, 17 and the rows are at Y = 4.4, 6.4, 8.4, 10.4. The first two rows
cover the STCC4 opening (center Y = 6.2) and the last two cover the SHT40
opening (center Y = 9.6).
Leave the exposed end (Y = 0) open or slotted over X = 11–19 so room air can
enter through the end face.

## Air path and heat

- Both sensors face the lid and share the one vent window. The STCC4 inlet
  is at the center of its package; center the vent rows on both openings.
- The STCC4 and SHT40 sit 3.4 mm apart at the exposed end. U1 is 19.2 mm
  away (center to center), with the thermal slots in between. Keep the MCU,
  crystal, LDO, and LED on the far side of the slots.
- The card has a GND pour on the front and back copper. Rule areas keep all
  copper, the pour included, off the SHT40 body except its four pad stubs
  (datasheet rule), and keep the pour off the STCC4 cap. No traces across the
  sensor island unless needed for the two I²C lines and 3V3/GND.
- When the card is inserted, the lid faces the laptop interior. The 21VOC
  card also vents through the lid. For room-air readings, prefer the slots in
  the exposed end cap and test the air path in the target laptop model.
- The STCC4 infers CO₂ from thermal conductivity. The lid vent and thermal
  slots reduce heat, not cross-sensitivity to changing O₂. Keep the
  ambient-air validity limit from the [README](README.md#measurement-limits).

## Electrical blocks

Reuse the fwair card Rev A RP2354A block unchanged: P1 USB-C plug, D1 ESD,
R2/R3 27 Ω series, CC pull-downs, U1 RP2354A, Y1 crystal with 15 pF load
capacitors and 1 kΩ XOUT series resistor, U2 AP2112K-3.3, L1 core inductor,
decoupling, and test pads. Replace the 21VOC wire pads (J3) with the blocks
below.

```text
USB-C plug P1 ── ESD/logic ── RP2354A U1 ── USB CDC to laptop
                                   │
       3V3 ├── STCC4 U3 (I²C0: GP16 SDA, GP17 SCL, 0x64)
           │      └── SHT40 U4 on STCC4 SDA_C/SCL_C (compensation bus)
           │
           └── O2 AFE U5 ── ADC0/GP26
                  │
             J1 pads: CELL_W, CELL_R, CELL_C, GUARD ── cable ── O2 pod (ES1 cell)
```

### STCC4 and SHT40 (from the STCC4 datasheet Table 5 and the SparkFun schematic)

| Part pin | Connect to |
| --- | --- |
| STCC4 pin 1 SCL | RP2354A GP17 (U1 pin 28), 2.2 kΩ pull-up to SENSOR_VCC |
| STCC4 pin 5 SDA | RP2354A GP16 (U1 pin 27), 2.2 kΩ pull-up to SENSOR_VCC |
| STCC4 pin 3 ADDR | GND → address 0x64 |
| STCC4 pin 2 SDA_C | SHT40 pin 1 SDA |
| STCC4 pin 8 SCL_C | SHT40 pin 2 SCL |
| STCC4 pin 6 VDDIO, pin 7 VDD | SENSOR_VCC (3V3 via R9), 100 nF to GND |
| STCC4 pin 4 VSS | GND |
| SHT40 pin 3 VDD | SENSOR_VCC (3V3 via R9), 100 nF to GND |
| SHT40 pin 4 VSS | GND |

No pull-ups on the SHT40 bus; the STCC4 drives SCL_C and has 10 kΩ pull-ups on
that bus, and the datasheet does not recommend extra ones. The STCC4 expects
the SHT4x at I²C address 0x44. STCC4 supply current is 950 µA average in
continuous mode and 4.2 mA peak maximum at 3.3 V. SHT40 average current is
0.4 µA. Add one 100 nF capacitor at each sensor.

### O2 channel

- J1 is four 1.2 × 2.5 mm solder pads at the exposed end. Order: 1 CELL_W
  (working electrode), 2 CELL_R (reference), 3 CELL_C (counter), 4 GUARD/GND.
  A 4-wire cable exits through the open exposed end. Check the end cover for
  a cable notch.
- U5 reserves one dual low-offset op-amp (VSSOP-8, about 1.1 mm high) for the
  potentiostat and transimpedance stage. Reserve room around it for the bias
  divider, the 100 Ω load, and the feedback resistor and capacitor. Guard the
  CELL_R and CELL_W traces with GND copper. The layout uses OPA2391 (VSSOP-8
  3.0 × 3.0 mm) as the candidate part: op-amp A is the potentiostat and
  op-amp B is the transimpedance stage. R12/R13 set VBIAS to 1.65 V, and
  R14/R15 set VRE to 2.12 V, so the working electrode sits 0.47 V below the
  reference electrode. R16 is the 100 Ω load, R18 is the 20 kΩ TIA feedback
  resistor with C28 10 nF, and R17/C27 filter the ADC input. The 20 kΩ gain
  covers the range: 25 % vol. is 57.5 µA at 0.23 nA/ppm, and even the 67.5 µA
  of a high-sensitivity cell at 25 % gives only 1.35 V across the resistor,
  inside the 1.65 V half rail. Confirm these values with the vendor before
  ordering.
- The datasheet gives a −400 to −600 mV bias, a 100 Ω recommended load, and
  a −40 to −55 µA cell current in air. The board puts the working electrode
  below the reference electrode, the usual convention for these oxygen cells
  ([Honeywell OP19](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-ca/products/sensors/gas-sensors/common/documents/hon-ia-hss-op19-4oxll-5oxll-citicel.pdf?download=false)
  and the SGX AN2 table both give −600 mV for O₂). Confirm it with the vendor
  before you connect a bare cell.
- ADC: route the transimpedance output to RP2354A ADC0 (GP26, U1 pin 40) through
  an RC filter. If the noise check needs 16-bit resolution, replace the RC
  filter with a small I²C ADC on GP2/GP3 (or keep the footprint as a DNP
  option) and record cell-specific calibration.
- The analog front-end stays on the card, so the pod holds only the ES1 cell
  on a small passive carrier PCB. The pod adds no active parts and needs no
  extra supply pin.


## O2 cell fit: why the cell is outside the card

| Measure | Value (mm) |
| --- | ---: |
| Card outer height | 6.8 |
| Interior height (floor 1.5 to lid underside 5.3) | 3.8 |
| ES1 body height, no pins | 5.8 |
| ES1 pin length | 3.5 |
| ES1 overall height, pin tip to top | 9.3 |
| ES1 overall over the card height | 2.5 |
| ES1 overall over the interior height | 5.5 |
| Floor-seated body top Z (floor 1.5 + body 5.8) | 7.3 (0.5 above the card top) |
| Body above the pins, on a 0.8 mm carrier (1.5 + 0.8 + 3.5 + 5.8) | 11.6 top Z |

Options considered:

1. **External pod (chosen).** The card keeps the stock shell. The cell sits
   on its own carrier PCB in a printed pod with the pins intact. The inlet
   faces the pod roof hole. The pod envelope in the model is
   16.5 × 16.5 × 12.0 mm. The cell sits at Z = 5.3 in the pod, inlet under a
   Ø6 mm roof hole. The pod design is a separate, later task.
2. **Flush cell in a custom base and lid.** The body top can be flush with
   the lid only if the body bottom is at Z = 1.0. That leaves 1.0 mm below
   the body for the floor and the cell carrier: about 0.2 mm floor membrane
   and a 0.8 mm carrier. The 3.5 mm pins must be cut to about 0.7 mm, and the
   lid needs a 13 × 13 mm window. The vendor does not specify a cut-pin
   mount, and the inlet faces the laptop interior when inserted. Not chosen.

## Card BOM change from fwair Rev A

Add: U3 STCC4, U4 SHT40, two 100 nF decoupling capacitors, two 2.2 kΩ I²C
pull-ups, U5 dual op-amp (OPA2391DGKR) and its passive network, J1 pads
(copper only, no part), and the O₂ pod PCB, ES1 cell, cable, and pod housing.
Remove: the 21VOC J3 wire pads. The board keeps R9 as a 0 Ω link, so
SENSOR_VCC is 3V3 until you fit a shunt there to measure sensor current.
The O₂ network on the board: R12/R13 10 kΩ give VBIAS 1.65 V, R14 10 kΩ and
R15 18 kΩ give VRE 2.12 V, R16 is the 100 Ω load, R18 20 kΩ with C28 10 nF is
the TIA feedback, and R17 1 kΩ with C27 100 nF filter the ADC input. Gate 2
below still applies to these values.
Confirm STCC4 and SHT40 land patterns from their datasheets before layout.

## Sensor choice and stock (checked 23 December 2026)

The card height sets the CO₂ choice. Only 1.45 mm is free above the PCB, and
no top part may be taller than 1.2 mm.

| Part | JLCPCB # | Stock at JLCPCB | Size (mm) | CO₂ principle and accuracy | Fits the card |
| --- | --- | --- | --- | --- | --- |
| STCC4-D-R3 (U3) | C49191471 | pre-order, no stock count on the page | 4.0 × 3.0 × 1.2 | thermal conductivity, ±(100 ppm + 10 %) | yes |
| SCD40-D-R1 | C3037696 | 758, $15.58 | 10.1 × 10.1 × 6.5 | photoacoustic, ±(50 ppm + 5 %) | no, too tall |
| SCD41-D-R1 | C3659362 | 215, $21.09 | 10.1 × 10.1 × 6.5 | photoacoustic, ±(50 ppm + 5 %) | no, too tall |

- The SCD40 and SCD41 are the better sensors: they measure CO₂ by light
  absorption and do not shift when O₂ changes. They are 6.5 mm tall, so they
  do not fit on the card. They need a taller pod if you move to them.
- The STCC4 is the only CO₂ sensor that fits the card envelope. Keep it. It
  measures by thermal conductivity, so its reading depends on the background
  gas. The air-only limit in [README.md](README.md#measurement-limits) still
  applies.
- STCC4 stock is the risk. LCSC does not list C49191471. Pre-order U3 with
  the board order, or buy it from Mouser or DigiKey (about 450 and 2,900
  pieces on the same date) and hand-place it. It is an 8-pin 4 × 3 mm part
  and needs reflow.
- The O₂ cell is not a JLCPCB part. The O₂ entries in the JLCPCB gas sensor
  list are only the Aosong AOF1010 (C3012649, 5 V UART) and the AO-07
  (C3012640, two pieces). Both are too large. Buy the ES1-O2 from EC Sense or
  a distributor; JLC never places it, because it sits in the pod.
- U5 OPA2391DGKR is the other stock risk. The README note gives 122 pieces.
  Check it again before ordering, or use an OPA2333 or TLV333 dual op-amp.

## One-side layout

Every assembled part is on F.Cu, so the card can be soldered by hand on one
face. The earlier two-sided layout put 23 parts under the 7 × 7 mm RP2354A,
where the top face had only 1.3 mm strips free between U1, the USB-C plug, the
crystal block and the O₂ analog row.

- The O₂ front-end sits south of the thermal slots, beside the J1 pads:
  U5 at (145.2, 147.3), R12–R18 and C25–C29 in three rows at y = 149.9,
  151.35 and 152.8, x = 143.8 to 150.88. That keeps it 0.3 mm clear of the
  STCC4 courtyard and 0.5 mm clear of the H2 boss.
- The two analog rows that frees, plus U5's old place, hold the 22 passives
  that were on B.Cu, grouped by the net each one serves:
  - y = 138.45, x = 145.4–150.2: C22 on nRST, C8 and C9 on +3V3, next to
    U1's bottom pins.
  - y = 139.95, x = 142.0–149.2: the I²C pull-ups R10 and R11 and the two
    SENSOR_VCC caps C23 and C24.
  - y = 141.6, x = 130.0–149.2: C1 and C10–C17, all +3V3 and GND, so each
    needs only two vias to the pours.
  - y = 143.1, x = 130.0–151.6: the signal parts, in pin order from left to
    right: R7 on BOOT, R9 on SENSOR_VCC, R6 on nRST, R8 on XOUT, the +1V1
    caps C2, C3, C18 and C19, then C4 and R4 on VREG_AVDD.
  L1 keeps its place above U1.
- Hand-soldering rules, held by every row above: 2.4 mm pitch along a row,
  1.45 mm or more between rows, so 0402 courtyards keep 0.5 mm or more of
  gap, and all parts sit at 0° or 180° so an iron comes in from the same
  side. The 12 parts of the O₂ front-end keep their 2.36 mm pitch because
  that block has no room to grow.
- The 10 test pads are on B.Cu. They are bare copper, so they add nothing to
  the assembly, and the bottom face is otherwise empty.
- Every top part is 1.2 mm or less tall, and L1 is 1.0 mm, so all fit the
  1.45 mm gap under the lid.

The board holds no copper yet. The two-sided board was routed, but the parts
moved, so every track and pour has to be drawn again in the GUI. Until that
is done, DRC reports 153 unconnected items and `make check` prints that the
board is an unrouted placement. No GND pour exists either: add the front and
back fills after routing, with the sensor rule areas from
[README.md](README.md#card-design-summary).

Costs to weigh while routing it:

- The decoupling sits 3 to 5 mm from U1 instead of directly under it. Keep
  the via stubs short and check the core-supply ripple.
- The O₂ front-end sits on the sensor island, about 5 mm from the STCC4. The
  OPA2391 draws about 1 mA. Check the STCC4 self-heating after assembly.
- The test pads face the floor, so the card must come out of the laptop to
  probe them.

## Layout gates before ordering

1. Route the one-side board and add the GND fills on F.Cu and B.Cu, with the
   rule areas under the SHT40 and the STCC4 cap. `make check` stays strict
   once the board holds a track, and the unconnected count must reach zero.
2. Confirm STCC4 and SHT40 footprints and the no-copper rule under the SHT40.
3. Confirm the ES1 bias circuit, load placement, and TIA values with the
   vendor, then choose U5 and the ADC.
4. Check the lid vent and exposed-end slots air path in a printed shell and
   in the target laptop.
5. Confirm the cable notch in the end cover and the strain relief at J1.
6. Measure STCC4 and SHT40 self-heating next to U1/LDO on the assembled card.
7. The card KiCad project is in [pcb/](pcb/): `o2-co2-card.kicad_pcb`,
   `o2-co2-card.kicad_sch`, and `o2-co2-card.kicad_sym`. `build_board.py`
   starts from the routed [fwair card](../fwair/pcb/fwair-21voc-card.kicad_pcb)
   block, swaps the 21VOC relief and J3 for the slots, sensors, and O₂
   front-end, and keeps the new copper in the open sensor area.
   `build_schematic.py` generates the schematic from the board. The routing
   is done by hand in the GUI, so running `build_board.py` again discards it.
   That script builds the earlier two-sided placement, so do not run it on the
   one-side board.
   `make check` runs ERC, DRC with schematic parity, the BOM, the 3D model
   check, and the one-side check; `make fab` writes gerbers, drill data, and
   the assembly files to `pcb/build/fab/`.
8. The CO₂ I²C pair runs from GPIO16/GPIO17 (U1 pins 27 and 28), which have a
   clear south escape. GPIO4/GPIO5 on the left column stay unused: one 0.4 mm
   escape channel is the only exit from that corner, and the +3V3 via, the
   crystal tracks, and the bottom-side caps fill it.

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
The base is the stock Framework reference base, with a 8.3 × 2.5 mm
rectangular plug opening cut through the end wall (see the P1 note above).
The pod in the model is a size envelope only.

## Sources

The numbers in this plan come from these documents. Check them again before
ordering, because vendors change parts and datasheets.

| Fact used | Source |
| --- | --- |
| Card 30 × 32 × 6.8 mm, walls 1.5 mm, PCB 26 × 30 × 0.8 mm at Z 3.05, bosses at 3.7/10.5 | [Framework ExpansionCards reference](https://github.com/FrameworkComputer/ExpansionCards) |
| USB-C plug Molex 105444, 0.8 mm PCB | [Molex 105444 series](https://www.molex.com/en-us/products/part-detail/1054440011) |
| RP2354A QFN-60 pin numbers (GP16 = 27, GP17 = 28, GP26/ADC0 = 40) | [RP2350 datasheet](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-3-rp2350-datasheet.pdf) |
| 12 MHz crystal, 10 pF load | [Abracon ABM8-272-T3](https://abracon.com/datasheets/ABM8-272-T3.pdf) |
| CO₂ range 400–5,000 ppm, address 0x64, pin map, 950 µA / 4.2 mA, 10 kΩ on SDA_C/SCL_C, SHT4x at 0x44, ASC 400 ppm weekly | [Sensirion STCC4 datasheet D1](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf) |
| SHT40 pins, 0.4 µA average, 1.5 × 1.5 × 0.5 mm, no copper under the sensor | [Sensirion SHT4x datasheet](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf) |
| 2.2 kΩ I²C pull-ups, STCC4 + SHT40 wiring | [SparkFun STCC4/SHT40 schematic](https://cdn.sparkfun.com/assets/3/a/7/a/2/SparkFun_Qwiic_CO2_Sensor_STCC4.pdf) |
| O₂ bias −400 to −600 mV, 100 Ω load, −40 to −55 µA in air, 0–25 % vol., 5.8 mm body | [EC Sense ES1-O₂-25-01 datasheet](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf) |
| OPA2391 dual, VSSOP-8, 45 µV offset, 1.7–5.5 V, 24 µA | [TI OPA2391 datasheet](https://www.ti.com/lit/ds/symlink/opa2391.pdf) |

Two numbers come from a drawing image or a live listing, not a text table.
Confirm them before ordering. The ES1 pin length (3.5 mm), tab width, pin
pitch, and the C/S/R contact labels are read from the datasheet dimension
drawing. The JLCPCB stock count is a dated snapshot.
