# O2 and CO2 card: placement and fit plan (rev B, all-in-one Option A)

This is the all-in-one card design for the Framework expansion card envelope
(30 × 32 mm footprint, 8.75 mm total height — protruding **1.95 mm** below the
card floor `Z = 0`, staying ~0.85–1.05 mm above the Framework laptop's
~2.8–3.0 mm rubber feet). The card holds the RP2354A USB block, the STCC4 CO₂
sensor, the SHT40 compensation sensor, the O₂ analog front-end (`TLV2333`), and
the EC Sense `ES1-O2-25-01` O₂ cell recessed through a front PCB U-cutout via a
0.60 mm thick `F.Cu` socket bridge (`pcb/o2-bridge/`) carrying a JLCPCB in-stock
Harwin `M50-3150542` (`C6293298`, `1.27 mm 2×5P H = 2.20 mm` dual-entry /
bottom-entry SMD female header). The fit numbers
below come from [card-fit.scad](mechanical/card-fit.scad) and the official
`ES1-O2-25-01` datasheet (V1.4, Page 3).

## Envelope and frames

The model uses the [Framework reference card](../../magnetic-charging/design/framework_expansion_card_reference.scad):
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

KiCad frame mapping (same as the [fwair card](../../fwair/pcb/placement-plan.md)):
`Kx = case_x + 125`, `Ky = 157 − case_y`. H1 and H2 map to (128.7, 146.5) and
(151.3, 146.5).

## Height budget

| Item | Height (mm) | Z span (mm) | Clearance / margin |
| --- | ---: | ---: | --- |
| Space above PCB to stock lid underside | 1.45 | 3.85 → 5.30 | — |
| STCC4 (left wing) | 1.20 | 3.85 → 5.05 | 0.25 mm to lid underside |
| SHT40 (left wing) | 0.50 | 3.85 → 4.35 | 0.95 mm to lid underside |
| RP2354A QFN-60 | 0.90 | 3.85 → 4.75 | 0.55 mm to lid underside |
| SOT-23-5 LDO (`AP2127K-3.3`) | 1.10–1.30 | 3.85 → 4.95–5.15 | 0.15–0.35 mm *(verify w/ calipers)* |
| SOT-723 USB ESD (`TPD2EUSB30`) | 0.50 | 3.85 → 4.35 | 0.95 mm to lid underside |
| 0603 `C7` 10 µF (`C96446`) | 0.90–1.00 | 3.85 → 4.75–4.85 | 0.45–0.55 mm to lid underside |
| VSSOP-8 O₂ front-end (`TLV2333`, right wing) | 1.10 | 3.85 → 4.95 | 0.35 mm to lid underside |
| `PTCMW-H16B-023` rear housing (straddle) | 3.65 ± 0.15 | 1.625 → 5.275–5.35 | +0.35 mm w/ 0.40 mm lid relief pocket |
| `o2-bridge` PCB (0.60 mm FR4 flat on `F.Cu`) | 0.60 | 3.85 → 4.45 | 0.85 mm clear under stock lid (`Z = 5.30`) |
| Harwin `M50-3150542` (`C6293298`) dual-entry SMD socket | 2.20 | 4.45 → 6.65 | insulated PA6T top (`0.15 mm` to bay roof; live trimmed pins at `Z = 6.05`) |
| 0402 passives, all on `F.Cu` | 0.50 | 3.85 → 4.35 | 0.95 mm to lid underside |
| U1 core inductor L1, on `F.Cu` | 1.00 | 3.85 → 4.85 | 0.45 mm to lid underside |
| `ES1-O2-25-01` square body (11.5 × 11.5 mm) | 4.80 | +3.85 → −0.95 | cradled by 1.0 mm shroud floor (`Z = −1.95..−0.95`) |
| `ES1-O2-25-01` `Ø6.0 mm` circular inlet boss | 1.00 | −0.95 → **−1.95** | flush with bottom shroud (`−2.05 mm` max tol) |
| **Total protrusion below card floor (`Z = 0`)** | **1.95** | **0.00 → −1.95** | **~0.85–1.05 mm** above ~2.8–3.0 mm rubber feet |

All assembled main-board parts sit on `F.Cu`. The `0.60 mm` `o2-bridge` PCB
flat-solders onto `J1` on `F.Cu` across the front U-cutout, and the
`ES1-O2-25-01` sensor plugs upward from underneath through three `Ø0.58 mm`
NPTH holes into the **Harwin `M50-3150542` (`C6293298`, `H = 2.20 mm`)**
dual-entry SMD female header (live pins sit recessed `0.60 mm` inside the
insulated PA6T housing, `0.75 mm` below the aluminum bay roof; shave the
`0.10 mm` locating-peg nub flush on the underside of the `0.60 mm` bridge PCB).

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
| U3 | STCC4 CO₂ sensor (`C49191471`, rot 0°) | 5.00, 2.90 (130.00, 154.10) | 3.0 × 4.0 × 1.2 | top (left wing) |
| U4 | SHT40 temperature/RH (`C2848306`) | 5.00, 6.80 (130.00, 150.20) | 1.5 × 1.5 × 0.5 | top (left wing) |
| U5 | TI `TLV2333` O₂ AFE (`C527573`) | 24.45, 6.10 (149.45, 150.90) | 3.0 × 3.0 × 1.1 | top (right wing) |
| J1 | O₂ bridge land (`O2_BRIDGE`, 16.0 × 3.8 mm span) | 14.45, 10.90 (139.45, 146.10) | 3 right signal pads + 1 left GND anchor | top (straddles cutout) |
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

A **12.90 × 12.90 mm front U-cutout** (`case X = 8.00–20.90`, `Y = 0.00–12.90`;
KiCad `X = 133.00–145.90`, `Y = 144.10–157.00`) with `R = 0.80 mm` internal
rear fillets replaces the earlier horizontal thermal slots. It clears the
11.5 × 11.5 mm `ES1-O2-25-01` square body (0.70 mm per side) and its 12.5 mm
side tabs (0.20 mm per side), while splitting the exposed end into two rigid
wings anchored by `H1` / `H2` and tied structurally across the top by the
1.6 mm `o2-bridge` PCB:
- **Left wing (`case X = 2.00–8.00`, 6.0 mm wide):** holds `U3` (`STCC4`, rot 0°)
  and `U4` (`SHT40`). The `H1` mounting hole + U-cutout neck the copper down to
  a **2.80 mm thermal bridge** carrying only `CO2_SDA`, `CO2_SCL`, `SENSOR_VCC`,
  and `GND` — tighter thermal isolation from the RP2354A than the old 8.4 mm
  center bridge.
- **Right wing (`case X = 20.90–28.00`, 7.1 mm wide):** holds `U5` (`TLV2333`)
  and its 13 `0402` AFE passives directly beside `J1`'s 3 signal pads (< 8 mm
  from the `ES1-O2-25-01` working electrode pin).

The lid has a 3 × 3 vent grille centered at `case (5.00, 5.00)` (KiCad `130.0,
152.0`): Ø1.4 mm holes at 2.0 mm pitch (X = 3, 5, 7; Y = 3, 5, 7) directly
covering `STCC4` (Y = 2.90) and `SHT40` (Y = 6.80), plus a localized 1.40 mm
internal relief pocket over the `6.86 × 3.40 mm` insulated PA6T Harwin
`M50-3150542` header (leaving 0.15 mm clearance to the bay roof / flush Kapton
window; the 0.60 mm bridge PCB stays completely under the stock 1.50 mm lid). The `ES1-O2-25-01` inlet points straight down
into open under-laptop air through a Ø6.40 mm aperture in the bottom shroud
flush at `Z = −1.95 mm`.

## Air path and heat

- Both sensors face the lid and share the one vent window. The STCC4 inlet
  is at the center of its package; center the vent rows on both openings.
- The STCC4 and SHT40 sit 3.9 mm apart on the left wing (`Y = 2.90` and
  `Y = 6.80`). U1 is 27.6 mm away from STCC4 (center to center), separated by
  the 12.9 mm front U-cutout and the 2.8 mm left thermal neck beside `H1`. Keep
  the MCU, crystal, and LDO on the far side of the cutout.
- The card has a GND pour on the front and back copper. Rule areas keep all
  copper, the pour included, off the SHT40 body except its four pad stubs
  (datasheet rule), and keep the pour off the STCC4 cap. No traces across the
  sensor island unless needed for the two I²C lines and 3V3/GND.
- When the card is inserted, the lid faces the laptop interior. The 21VOC
  card also vents through the lid. For room-air readings, prefer the slots in
  the exposed end cap and test the air path in the target laptop model.
- The STCC4 infers CO₂ from thermal conductivity. The lid vent and front
  U-cutout reduce heat, not cross-sensitivity to changing O₂. Keep the
  ambient-air validity limit from the [README](../README.md#measurement-limits).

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
       3V3 ├── STCC4 U3 (left wing, I²C0: GP16 SDA, GP17 SCL, 0x64)
           │      └── SHT40 U4 on STCC4 SDA_C/SCL_C (compensation bus)
           │
           └── O2 AFE U5 (right wing) ── ADC0/GP26
                  │
             J1 F.Cu bridge land ── o2-bridge PCB (Harwin M50-3150542 C6293298) ── recessed ES1-O2-25-01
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

- `J1` (`O2_BRIDGE`, `o2-co2:O2_Bridge_Land_16.0x3.8mm`) sits at KiCad
  `(139.45, 146.10)` straddling the front U-cutout: pads `1` (`O2_WE_CELL`),
  `2` (`O2_RE`), and `3` (`O2_CE`) sit on the right wing at `X = 146.70`
  (`Y = 147.30, 146.10, 144.90`, `1.00 × 0.85 mm`), and pad `4` (`GND`
  mechanical anchor, `1.00 × 2.80 mm`) sits on the left wing at `(132.20,
  146.10)`. The separate `0.60 mm` 2-layer `o2-bridge` PCB (16.0 mm wing span,
  8.4 × 6.0 mm center island) flat-solders onto `J1` using PTH-linked dual-side
  pads (no castellated-hole surcharge) and carries one JLCPCB in-stock
  **Harwin `M50-3150542` (`C6293298`, `1.27 mm 2×5P H = 2.20 mm` dual-entry /
  bottom-entry SMD female header)** (pins 1, 5, 9 of Row 1 over three `Ø0.58 mm`
  NPTH holes = exact `2.54 mm` `C / S / R` pitch, plus `2× Ø0.70 mm` locating-peg
  NPTH holes at `X = ±1.905 mm`). Trim the sensor's 3.5 mm pins to **~2.20 mm**
  so they engage `1.60 mm` inside the socket (well past `M50-315`'s `0.95 mm`
  contact point) while staying recessed `0.60 mm` below the PA6T top
  (`Z = +6.05 mm`). Shave the `0.10 mm` locating-peg nub flush on the underside
  of the `0.60 mm` bridge PCB before plugging in the cell. Never solder directly
  to sensor pins.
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
- Keeping the analog front-end (`U5`) right on the right wing puts the
  working-electrode trace length under 8 mm (far lower noise pickup than an
  external cable).


## O2 cell fit: recessed Option A (all-in-one, 1.95 mm below card floor)

| Measure | Value (mm) |
| --- | ---: |
| Card upper height (bay roof) | 6.80 |
| Main PCB top (`F.Cu`) / bottom (`B.Cu`) | 3.85 / 3.05 |
| `ES1-O2-25-01` square body (11.5 × 11.5 mm) | 4.80 (`Z = +3.85 → −0.95`) |
| `ES1-O2-25-01` circular inlet boss (`Ø6.0 mm`) | 1.00 (`Z = −0.95 → −1.95`) |
| 1.0 mm bottom protective shroud around square body | 0.00 extra Z (flush at `Z = −1.95`) |
| `o2-bridge` PCB (`0.60 mm` FR4 on `F.Cu`) | `Z = +3.85 → +4.45` (clears stock lid) |
| Harwin `M50-3150542` (`C6293298`) dual-entry SMD header | `Z = +4.45 → +6.65` (PA6T insulator; pins at `+6.05`) |
| Total card height (`+6.80` to `−1.95`) | **8.75** (**1.95 mm** below `Z = 0`) |
| Framework laptop rubber-feet desk gap (typical) | ~2.8–3.0 (~0.85–1.05 mm safety margin) |

Options considered:

1. **Recessed `ES1-O2-25-01` via front U-cutout + `F.Cu` socket bridge (chosen, Option A).**
   Because the `ES1-O2-25-01` square body is only 4.8 mm tall and only the
   `Ø6.0 mm` circular inlet boss extends the final 1.0 mm to 5.8 mm, recessing
   the sensor back up to the `F.Cu` plane (`Z = +3.85 mm`) puts the bottom
   inlet + flush 1.0 mm shroud at **`Z = −1.95 mm`** — ~1 mm clear above
   Framework's rubber feet, with exact 30 × 32 mm footprint, no external cable,
   and bottom-facing inlet in open desk-gap air.
2. **Direct `B.Cu` mount (no cutout, Option B).** Seating the sensor back on
   `B.Cu` (`Z = +3.05 mm`) puts the inlet at `Z = −2.75 mm` (`−2.85 mm` max
   tol) — razor-thin against ~2.8–3.0 mm rubber feet.
3. **External pod (previous Rev A).** Keeps a stock 6.8 mm shell, but requires
   a dangling cable and external enclosure. Replaced by Option A.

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
  `R12/R13/R15/R18/R20` (`C25744`).
- **Removed / zero-BOM:** `D2` LED and `R5` omitted (saves 1.5 mA / heat);
  `R9` 0 Ω replaced by cuttable copper net-tie `JP1`.
- **Assembly rules:** No-clean solder paste ONLY — **never wash or
  ultrasonically clean** boards populated with `STCC4` or `SHT40`. Solder
  straddle-mount `P1` post-reflow if ordering single-sided SMT.
- **O₂ bridge & sensor BOM (100% Taobao / domestic-friendly):**
  - `o2-bridge` PCB (`pcb/o2-bridge/`, 0.60 mm thick 2-layer FR4, 16.0 mm wing
    span × 6.0 mm center island): order on JLCPCB's standard 0.6 mm 2-layer tier
    as a **1 × 2 V-cut / mouse-bite panel (`16.0 × 12.0 mm` ≥ JLCPCB's 10 × 10 mm
    minimum board size)**.
  - 1× **Harwin `M50-3150542`** (**LCSC/JLCPCB `C6293298`**, `1.27 mm 2×5P
    H = 2.20 mm` dual-entry / bottom-entry SMD female header, in stock for
    JLCPCB SMT; pegless drop-ins on the same pads: GCT `BD050-10-A-0-0500-L-D`
    or Taobao `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插` / `双面插`).
  - EC Sense `01-ES1-O2-25-01` bare O₂ cell (Taobao in stock; trim 3.5 mm pins
    to ~2.20 mm before plugging into `o2-bridge` — never solder directly to
    sensor pins).
  - 2× M2 screws, small square of `0.05 mm` Kapton tape for the lid header
    pocket, and 3D-printed card base (with bottom shroud) + ventilated lid.

Run `make bom` and `make bridge-check` in `pcb/` to export both exact BOM CSVs
(`build/o2-co2-card-bom.csv` and `build/o2-bridge-bom.csv`).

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
  gas. The air-only limit in [README.md](../README.md#measurement-limits) still
  applies.
- STCC4 stock is the risk. LCSC does not list C49191471. Pre-order U3 with
  the board order, or buy it from Mouser or DigiKey (about 450 and 2,900
  pieces on the same date) and hand-place it. It is an 8-pin 4 × 3 mm part
  and needs reflow.
- The O₂ cell is not a JLCPCB part. The O₂ entries in the JLCPCB gas sensor
  list are only the Aosong AOF1010 (C3012649, 5 V UART) and the AO-07
  (C3012640, two pieces). Both are too large. Buy the ES1-O2 from EC Sense or
  a distributor; JLC never places it, because it plugs into the `1.27 mm 2×5P`
  bottom-entry header on `o2-bridge` after assembly.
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

- The O₂ front-end sits on the right wing beside `J1`'s 3 signal pads:
  `U5` at `(149.45, 150.90)`, `R16` vertical at `(147.95, 148.10)`, and
  `R12–R15`, `R17–R18`, `R20`, `C25–C29` in a 3 × 4 grid at `x = 147.25, 149.45,
  151.65`, `y = 153.20–156.35`. `U3` (`STCC4`, rot 0°) at `(130.00, 154.10)` and
  `U4` (`SHT40`) at `(130.00, 150.20)` occupy the thermally isolated left wing.
- All 10 `B.Cu` test pads (`TP1–TP10`) sit cleanly in the MCU half (clear of
  both sensor wings and the `SHT40`/`STCC4` keepouts).
- North of the front U-cutout, the passives are grouped by function with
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
  side. The 13 passives of the O₂ front-end sit on the right wing (2.20 mm
  column pitch, 1.05 mm row pitch).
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

1. ~~Route the one-side main card and `o2-bridge` carrier PCB with full GND
   fills and sensor keepouts.~~ **Done** — `make check` passes on both boards
   with 0 ERC, 0 DRC, 0 unconnected items, 0 parity errors.
2. **Verify `ES1-O2-25-01` pin-row edge offset on a physical sample** (or from
   EC Sense's STEP CAD): the datasheet Page 3 drawing scales to `1.75 mm` from
   the rear edge (`4.00 mm` from body center) but does not print a numerical
   callout for that offset. Confirm before ordering the final PCBs.
3. **Measure your Framework laptop's underside desk gap** at the intended front
   or rear slot to confirm it clears the card's `1.95 mm` bottom shroud (with
   tolerance, max `2.05 mm`).
4. Confirm `PTCMW-H16B-023` physical PCB tongue (6.45 × 1.00 mm, 0.80 mm thick)
   and `STCC4`/`SHT40` land patterns on a 1:1 paper printout or sample part.
5. Confirm the `ES1-O2-25-01` bias circuit, load placement (`R16` on WE), and
   TIA span against EC Sense's reference schematic before plugging in the cell.
6. Print `card-fit.scad` base (with bottom shroud) + lid and check
   `PTCMW-H16B-023` mating depth, `o2-bridge` lid pocket clearance (apply
   `0.05 mm` Kapton tape liner), and `ES1-O2-25-01` flush bottom fit.
7. Measure `STCC4`/`SHT40` self-heating and O₂ ADC noise on the first assembled
   card.

## Generate views and print files

Run from the repository root:

```sh
# Check the fit model and print the height budget.
openscad -o /tmp/o2-co2-card.csg fwair-o2-co2/two-pcb/mechanical/card-fit.scad

# Print base and ventilated lid (put STLs in a git-ignored folder).
mkdir -p fwair-o2-co2/two-pcb/mechanical/stl
openscad -o fwair-o2-co2/two-pcb/mechanical/stl/o2-co2-base.stl \
    -D 'print_part="base"' fwair-o2-co2/two-pcb/mechanical/card-fit.scad
openscad -o fwair-o2-co2/two-pcb/mechanical/stl/o2-co2-lid.stl \
    -D 'print_part="lid"' fwair-o2-co2/two-pcb/mechanical/card-fit.scad

# View the interior with the shell hidden.
openscad -D 'show_shell=false' fwair-o2-co2/two-pcb/mechanical/card-fit.scad
```

The STL files are nominal fit models; they are not a finished enclosure.
The base is the Framework reference base with an 8.3 × 2.5 mm rectangular plug
opening cut through the end wall (see the P1 note above) and the integrated
1.95 mm bottom protective shroud flush with the `ES1-O2-25-01` `Ø6 mm` inlet
boss.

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
| O₂ bias −400 to −600 mV, 100 Ω load, −40 to −55 µA in air, 0–25 % vol., 4.8 mm body + 1.0 mm Ø6 boss | [EC Sense ES1-O₂-25-01 datasheet](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf) |
| Harwin `M50-3150542` (`C6293298`) `1.27 mm 2×5P H = 2.20 mm` dual-entry SMD female header (`4.65 mm` lead span, `2× Ø0.55 mm` pegs, `0.40 mm` pins) | [Harwin M50-315 drawing](https://biakom.com/pdf/M50-315.pdf) |
| Pegless alternate: `1.27 mm 2×5P H = 2.15 mm` dual-entry SMD female header (`D = 4.5–5.0 mm`) | [GCT BD050 drawing](https://gct.co/files/drawings/bd050.pdf) |
| TI `TLV2333IDGKR` (`C527573`) dual zero-drift op-amp, VSSOP-8, 15 µV max offset, 1.8–5.5 V, 17 µA/ch | [TI TLV2333 datasheet](https://www.ti.com/lit/ds/symlink/tlv2333.pdf) |

Two numbers come from a drawing image or a live listing, not a text table.
Confirm them before ordering. The ES1 pin length (3.5 mm), tab width, pin
pitch, and the C/S/R contact labels are read from the datasheet dimension
drawing. The JLCPCB stock count is a dated snapshot.
