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
| STCC4 | 1.20 | 5.05 | 0.25 |
| SHT40 | 0.50 | 4.35 | 0.95 |
| RP2354A QFN-60 | 0.90 | 4.75 | 0.55 |
| SOT-23-5 LDO (`AP2127K-3.3`) | 1.10–1.30 | 4.95–5.15 | 0.15–0.35 *(verify w/ calipers)* |
| SOT-723 USB ESD (`TPD2EUSB30`) | 0.50 | 4.35 | 0.95 |
| 0603 `C7` 10 µF (`C96446`) | 0.90–1.00 | 4.75–4.85 | 0.45–0.55 |
| VSSOP-8 O₂ front-end (`TLV2333`) | 1.10 | 4.95 | 0.35 |
| `PTCMW-H16B-023` rear housing (straddle) | 3.65 ± 0.15 | 5.275–5.35 | +0.35 with 0.40 mm lid relief pocket |
| Space below PCB | 1.55 | — | — |
| 0402 passives, all on top | 0.50 | 4.35 | 0.95 |
| U1 core inductor L1, on top | 1.00 | 4.85 | 0.45 |

All parts sit on the top face (`F.Cu`) and fit under the lid (with the 0.40 mm
internal lid relief pocket above `P1`'s rear housing). The bottom face carries
no assembled components — only the ten test pads (`TP1–TP10`) and `P1`'s
straddle-mount bottom contacts (`B1–B12`, `SH`).

## Placement

Coordinates are case-frame centers. KiCad coordinates are in brackets.

| Ref | Part / envelope | Center X, Y (KiCad X, Y) | Size X × Y × Z | Side |
| --- | --- | --- | --- | --- |
| P1 | USB-C plug, YWF `PTCMW-H16B-023` (`C54829850`) | shoulder 15.0, 23.64 (140.0, 133.36) | 8.25×8.19×2.40 nose + 8.55×3.39×3.65 rear | edge notch |
| U1 | RP2354A (`C41378174`) | 23.6, 23.32 (148.6, 133.68) | 7.0 × 7.0 × 0.9 | top |
| Y1 | 12 MHz crystal (`C20625731`) | 11.6, 18.2 (136.6, 138.8) | 3.2 × 2.5 × 0.8 | top |
| U2 | Diodes `AP2127K-3.3` LDO (`C156285`) | 6.2, 25.6 (131.2, 131.4) | 2.9 × 2.8 × 1.3 | top |
| D1 | `TPD2EUSB30DRTR-TP` USB ESD (`C2844720`) | 15.0, 20.65 (140.0, 136.35) | 1.2 × 0.8 × 0.5 | top |
| C7 | 10 µF 25 V 0603 VBUS bulk (`C96446`) | 6.0, 28.45 (131.0, 128.55) | 1.6 × 0.8 × 0.9 | top |
| U3 | STCC4 CO₂ sensor (`C49191471`) | 15.0, 6.2 (140.0, 150.8) | 4.0 × 3.0 × 1.2 | top |
| U4 | SHT40 temperature/RH (`C2848306`) | 15.0, 9.6 (140.0, 147.4) | 1.5 × 1.5 × 0.5 | top |
| U5 | TI `TLV2333` O₂ AFE (`C527573`) | 20.2, 9.7 (145.2, 147.3) | 3.0 × 3.0 × 1.1 | top |
| J1 | O₂ pod cable pads | X = 6.0, 8.0, 10.0, 12.0; Y = 3.0 (131.0–137.0, 154.0) | 1.2 × 2.5 pads | top |
| JP1 | Cuttable `SENSOR_PWR` net-tie (`+3V3` → `SENSOR_VCC`) | 7.4, 13.9 (132.4, 143.1) | 1.5 × 0.5 copper | top |
| L1 | 3.3 µH core inductor (`C42411119`, rot 180°) | 24.45, 28.55 (149.45, 128.45) | 2.0 × 1.6 × 1.0 | top |
| — | Remaining 0402 passives (incl. `ADC_AVDD` filter `R19/C30/C31` and `R20`) | locked BOM values | 1.0 × 0.5 × 0.5 | top |

All assembled parts sit on `F.Cu`. Test pads `TP1` to `TP10` are bare copper on
`B.Cu`. `P1` is straddle-mount (pads on both faces) and should be soldered
post-reflow if using single-sided SMT assembly.

P1 is the YWF `PTCMW-H16B-023` (`C54829850`, Drawing `P-TCM-007` Rev A0)
0.80 mm PCB straddle-mount USB-C plug. Its mating steel shell is
8.25 × 2.40 mm × 8.19 mm long, and its rear housing is 8.55 × 3.65 (±0.15) mm
× 3.39 mm long (11.58 mm total ahead of the PCB shoulder). Placing the PCB
shoulder at KiCad Y = 133.36 (case Y = 23.64) inside an 8.90 mm board-edge
notch with a 6.45 × 1.00 mm tongue aligns the mating face to the exact
Framework datum (KiCad Y = 121.78 / case Y = 35.22). `card-fit.scad` cuts an
8.3 × 2.5 mm rectangular plug opening in the end wall and a 0.40 mm internal
relief pocket in the lid over the 3.65 mm rear housing.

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

Reuse the fwair card Rev A RP2354A core architecture, updated to parts on hand
from LCSC order `SO2612206381`: P1 YWF `PTCMW-H16B-023` USB-C plug, D1
`TPD2EUSB30DRTR-TP` SOT-723 ESD, R2/R3 27 Ω series, R1 5.1 kΩ CC1 pull-down,
U1 RP2354A, Y1 12 MHz crystal with 15 pF load capacitors and 1 kΩ XOUT series
resistor, U2 Diodes `AP2127K-3.3` LDO, L1 Abracon `AOTA-B201610S3R3-101-T` core
inductor, `VREG_AVDD` (`R4/C4`) and `ADC_AVDD` (`R19/C30/C31`) RC filters,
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
| STCC4 pin 1 SCL | RP2354A GP17 (U1 pin 28), 2.0 kΩ pull-up (`R11`) to SENSOR_VCC |
| STCC4 pin 5 SDA | RP2354A GP16 (U1 pin 27), 2.0 kΩ pull-up (`R10`) to SENSOR_VCC |
| STCC4 pin 3 ADDR | GND → address 0x64 |
| STCC4 pin 2 SDA_C | SHT40 pin 1 SDA |
| STCC4 pin 8 SCL_C | SHT40 pin 2 SCL |
| STCC4 pin 6 VDDIO, pin 7 VDD | SENSOR_VCC (3V3 via cuttable net-tie `JP1`), 100 nF to GND |
| STCC4 pin 4 VSS | GND |
| SHT40 pin 3 VDD | SENSOR_VCC (3V3 via cuttable net-tie `JP1`), 100 nF to GND |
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
- U5 is a TI `TLV2333IDGKR` (`C527573`, VSSOP-8, 1.1 mm max, zero-drift
  15 µV max offset, 17 µA/ch, 1.8–5.5 V; pin-compatible alternate:
  `OPA2391DGKR` `C44383322`). Op-amp A is the potentiostat and op-amp B is the
  transimpedance stage. `R12`/`R13` (10 kΩ/10 kΩ) set `O2_VBIAS` to 1.65 V, and
  `R14`/`R15` (5.1 kΩ/10 kΩ) set `O2_VRE` to 2.185 V, so the working electrode
  sits **0.535 V below** the reference electrode (centered in the ES1-O₂ −400
  to −600 mV bias band). `R16` (100 Ω recommended load) sits in series with the
  **working electrode** (`J1.1 O2_WE_CELL → R16 → O2_WE`), while `U5.1` drives
  `O2_CE` (`J1.3`). `R18` + `R20` (two 10 kΩ in series = 20 kΩ) with `C28`
  (100 nF, `f_c ≈ 80 Hz`) form the TIA feedback, and `R17` (1 kΩ) / `C27`
  (100 nF) filter the ADC input. `RP2354A` `ADC_AVDD` (pin 44) is isolated from
  digital `+3V3` by an RC filter (`R19` 33 Ω + `C30` 4.7 µF + `C31` 100 nF).
  The 20 kΩ gain covers the full 0–25 % vol. range (57.5 µA typ / 67.5 µA max →
  1.35 V swing inside the 1.65 V half rail). Confirm the bias polarity and load
  placement against EC Sense's reference schematic before connecting a bare
  cell.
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

## Production BOM and sourcing

The card BOM (21 unique lines, 58 placed SMD parts) maximizes reuse of parts
already purchased in LCSC order `SO2612206381` (17 lines owned) so only **4
active parts** remain to order for the PCB:

- **To buy for card PCB:** `U3` Sensirion `STCC4-D-R3` (`C49191471`, Taobao /
  distributor), `U4` Sensirion `SHT40-AD1B-R3`/`-R2` (`C2848306`/`C2909890`,
  Taobao / distributor), `U5` TI `TLV2333IDGKR` (`C527573`, 644 pcs live on
  LCSC/JLC + Taobao stock), and `L1` Abracon `AOTA-B201610S3R3-101-T`
  (`C42411119`, 3,955 pcs live on LCSC/JLC — required by RP2350 SMPS `Isat ≥
  1.5 A` / ±20% spec; do not substitute `C98035`).
- **Already owned (`SO2612206381`):** `U1` (`C41378174`), `U2` (`C156285`,
  Diodes `AP2127K-3.3TRG1`), `Y1` (`C20625731`), `P1` (`C54829850`, YWF
  `PTCMW-H16B-023`), `D1` (`C2844720`, `TPD2EUSB30DRTR-TP` SOT-723), `C7`
  (`C96446`, 0603 10 µF), `C1–C4/C30` (`C368809`), `C5/C6/C25` (`C52923`),
  `C8–C19/C22–C29/C31` (`C60474` / alt `C307331`), `C20–C21` (`C86285`),
  `R2–R3` (`C2483156`), `R4/R19` (`C138002`), `R16` (`C106232`), `R7/R8/R17`
  (`C11702`), `R10–R11` (`C4109`, 2.0 kΩ), `R1/R6/R14` (`C25905`),
  `R12/R13/R15/R18/R20` (`C25744`), plus `C160404` (`JST SM04B-SRSS-TB`) for
  the external O₂ pod PCB.
- **Removed / zero-BOM:** `D2` LED and `R5` omitted (saves 1.5 mA / heat);
  `R9` 0 Ω replaced by cuttable copper net-tie `JP1`.
- **Assembly rules:** No-clean solder paste ONLY — **never wash or
  ultrasonically clean** boards populated with `STCC4` or `SHT40`. Solder
  straddle-mount `P1` post-reflow if ordering single-sided SMT.
- **Off-board O₂ pod BOM:** EC Sense `01-ES1-O2-25-01` cell, 3× female pin
  receptacles/sockets (do not solder directly to sensor pins), 4-wire shielded
  cable (mates with owned `C160404` JST SH 4P on pod PCB), 2× M2 screws, and
  3D-printed card base/lid + pod housing.

Run `make bom` in `pcb/` to export the exact CSV (`build/o2-co2-card-bom.csv`).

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
- U5 was switched from `OPA2391DGKR` (`C44383322`, only 122 pcs / $3.47) to
  pin-compatible TI `TLV2333IDGKR` (`C527573`, 644 pcs live on LCSC/JLC at
  $1.80, plus good Taobao stock; zero-drift 15 µV max offset, 17 µA/ch).
- `STCC4-D-R3` and `SHT40-AD1B-R2`/`-R3` both have good Taobao stock in
  addition to DigiKey/Mouser.

## One-side layout

Every assembled part is on F.Cu, so the card can be soldered by hand on one
face. The earlier two-sided layout put 23 parts under the 7 × 7 mm RP2354A,
where the top face had only 1.3 mm strips free between U1, the USB-C plug, the
crystal block and the O₂ analog row.

- The O₂ front-end sits south of the thermal slots, beside the J1 pads:
  U5 at (145.2, 147.3), R12–R18, R20, and C25–C29 in rows at y = 149.9,
  151.35, 152.8, and 154.25 (R20), x = 143.8 to 150.88. That keeps it 0.3 mm
  clear of the STCC4 courtyard and 0.5 mm clear of the H2 boss.
- North of the thermal slots, the passives are grouped by function with
  hand-solderable spacing (2.4 mm pitch along rows, ≥ 1.45 mm between rows):
  - y = 135.6–139.3, x = 129.6–134.4: `ADC_AVDD` filter (`R19`, `C30`, `C31`),
    `C22` on nRST, `C8` on +3V3, and crystal load caps `C20`/`C21` next to `Y1`.
  - y = 139.95, x = 142.0–151.6: I²C pull-ups `R10`/`R11`, `SENSOR_VCC` caps
    `C23`/`C24`, and `C9` on +3V3 (leaving the south edge of `U1` completely
    open for QFN escape).
  - y = 141.6, x = 130.0–149.2: `C1` and `C10–C17`, all +3V3 and GND, tied
    together by a clean horizontal +3V3 bus at y = 140.80.
  - y = 143.1, x = 130.0–151.6: signal and core-power parts: `R7` on BOOT,
    `JP1` cuttable net-tie on SENSOR_VCC, `R6` on nRST, `R8` on XOUT, `+1V1`
    caps `C2`, `C3`, `C18`, `C19`, plus `C4` and `R4` on `VREG_AVDD`.
  `L1` sits above `U1` at `(149.45, 128.45)` rotated 180° for a 1.82 mm
  straight `VREG_LX` run from `U1.48` to `L1.2`.
- Hand-soldering rules, held by every row above: 2.4 mm pitch along a row,
  1.45 mm or more between rows, so 0402 courtyards keep 0.5 mm or more of
  gap, and all parts sit at 0° or 180° so an iron comes in from the same
  side. The 12 parts of the O₂ front-end keep their 2.36 mm pitch because
  that block has no room to grow.
- The 10 test pads are on B.Cu. They are bare copper, so they add nothing to
  the assembly, and the bottom face is otherwise empty.
- Every top part is 1.2 mm or less tall, and L1 is 1.0 mm, so all fit the
  1.45 mm gap under the lid.

The board is now fully routed across 4 layers by `pcb/route_board.py`:
- `F.Cu`: all 58 assembled components, short local tracks, and `GND` pour (with
  STCC4 and SHT40 keepouts).
- `In1.Cu`: solid `GND` reference plane (zero signal tracks, SHT40/STCC4
  keepouts).
- `In2.Cu`: primary signal & power routing layer (with `U1` QFN-60 inward vias
  in the 1.30 mm ring around the thermal pad).
- `B.Cu`: secondary routing, `TP1–TP10`, `P1` bottom pads, and `GND` pour.

`make check` passes strictly with **0 ERC errors, 0 DRC errors/warnings,
0 unconnected items, and 0 schematic parity errors**. `make fab` generates the
ready-to-order Gerbers, drill files, BOM, placement CSV, and fabrication ZIP
under `pcb/build/fab/`.

Notes to verify on the first prototype bring-up:

- Measure `U2` (`AP2127K-3.3`) seated height with calipers against the 1.45 mm
  lid gap, and verify `P1` (`PTCMW-H16B-023`) rear housing clearance in the
  0.40 mm lid relief pocket.
- `TLV2333` draws only ~34 µA total (~0.1 mW), so self-heating near `STCC4` is
  negligible; still check `STCC4`/`SHT40` offset once assembled in the laptop.
- Confirm `ES1-O2-25-01` bias polarity and 100 Ω load placement against EC
  Sense's reference schematic before plugging in the bare cell.
- The test pads face the floor, so the card must come out of the laptop to
  probe them.

## Pre-order verification gates

1. ~~Route the one-side board and add the GND fills on F.Cu, In1.Cu, and B.Cu,
   with the rule areas under SHT40 and STCC4.~~ **Done** — `make check` passes
   with 0 ERC, 0 DRC, 0 unconnected items, 0 parity errors.
2. Confirm `PTCMW-H16B-023` physical PCB tongue (6.45 × 1.00 mm, 0.80 mm thick)
   and `STCC4`/`SHT40` land patterns on a 1:1 paper printout or sample part.
3. Confirm the ES1-O2-25-01 bias circuit, load placement (`R16` on WE), and TIA
   span against EC Sense's reference schematic before connecting a bare cell.
4. Print `card-fit.scad` base + lid and check `PTCMW-H16B-023` mating depth,
   lid relief pocket, vent grille, and exposed-end air path in the laptop.
5. Design the small passive O₂ pod carrier PCB (3× female pin sockets for the
   ES1 cell + owned `C160404` JST SH 4P header) and pod enclosure.
6. Measure `STCC4` and `SHT40` self-heating and O₂ ADC noise on the first
   assembled card.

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
| USB-C plug YWF `PTCMW-H16B-023` (`C54829850`), 0.80 mm PCB, 6.50×1.00 mm tongue, 3.65 mm rear | [YWF Drawing P-TCM-007 Rev A0](https://datasheet.lcsc.com/datasheet/pdf/167dbaa26556fcca8862ab0e0cb8868f.pdf?productCode=C54829850) |
| Diodes `AP2127K-3.3TRG1` (`C156285`), 300 mA LDO, 60 µVrms, SOT-23-5 | [Diodes AP2127 datasheet](https://www.diodes.com/assets/Datasheets/AP2127.pdf) |
| Tech Public `TPD2EUSB30DRTR-TP` (`C2844720`), 2-ch USB ESD, 0.4 pF, SOT-723 ≤ 0.50 mm | [LCSC C2844720](https://www.lcsc.com/product-detail/C2844720.html) |
| RP2354A QFN-60 pin numbers (GP16 = 27, GP17 = 28, GP26/ADC0 = 40, ADC_AVDD = 44) | [RP2350 datasheet](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-3-rp2350-datasheet.pdf) |
| 12 MHz crystal, 10 pF load | [Abracon ABM8-272-T3](https://abracon.com/datasheets/ABM8-272-T3.pdf) |
| 3.3 µH SMPS core inductor, 2.4 A Isat, ±20%, 1.0 mm | [Abracon AOTA-B201610S3R3-101-T](https://abracon.com/Magnetics/inductors/AOTA-B201610S3R3-101-T.pdf) |
| CO₂ range 400–5,000 ppm, address 0x64, pin map, 950 µA / 4.2 mA, 10 kΩ on SDA_C/SCL_C, SHT4x at 0x44, ASC 400 ppm weekly | [Sensirion STCC4 datasheet D1](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf) |
| SHT40 pins, 0.4 µA average, 1.5 × 1.5 × 0.5 mm, no copper under the sensor | [Sensirion SHT4x datasheet](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf) |
| I²C pull-ups, STCC4 + SHT40 wiring | [SparkFun STCC4/SHT40 schematic](https://cdn.sparkfun.com/assets/3/a/7/a/2/SparkFun_Qwiic_CO2_Sensor_STCC4.pdf) |
| O₂ bias −400 to −600 mV, 100 Ω load, −40 to −55 µA in air, 0–25 % vol., 5.8 mm body | [EC Sense ES1-O₂-25-01 datasheet](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf) |
| TI `TLV2333IDGKR` (`C527573`) dual zero-drift op-amp, VSSOP-8, 15 µV max offset, 1.8–5.5 V, 17 µA/ch | [TI TLV2333 datasheet](https://www.ti.com/lit/ds/symlink/tlv2333.pdf) |

Two numbers come from a drawing image or a live listing, not a text table.
Confirm them before ordering. The ES1 pin length (3.5 mm), tab width, pin
pitch, and the C/S/R contact labels are read from the datasheet dimension
drawing. The JLCPCB stock count is a dated snapshot.
