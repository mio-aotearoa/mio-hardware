# O2 and CO2 card: placement and fit plan (single-PCB)

This is the **single-PCB** all-in-one Framework expansion card design (`30 × 32 mm`
footprint, **`9.55 mm` total height** — protruding **`2.75 mm`** below the card
floor `Z = 0`). The card holds the `RP2354A` USB block, `STCC4` CO₂ sensor,
`SHT40` compensation sensor, O₂ analog front-end (`TLV2333`), and the `EC Sense
ES1-O2-25-01` O₂ cell plugged directly upward against `B.Cu` into a JLCPCB
in-stock **Harwin `M50-3150542`** (`C6293298`, `1.27 mm 2×5P H = 2.20 mm`
dual-entry / bottom-entry SMD female header) mounted on `F.Cu`.

The fit numbers below come from [card-fit.scad](mechanical/card-fit.scad) and
the official `ES1-O2-25-01` datasheet (V1.4, Page 3).

- **One 4-layer `0.80 mm` PCB**, 100% single-sided SMT (`F.Cu` only — 59 placed
  SMD parts including `J1`; `P1` is straddle-mount).
- **`J1` sits directly on `F.Cu` (`Z = +3.85..+6.05 mm`):** Harwin
  `M50-3150542` (`C6293298`, `2× Ø0.70 mm` locating-peg NPTH holes; the `0.70 mm`
  plastic pegs stay `0.10 mm` recessed inside the `0.80 mm` PCB). Pegless
  alternates on the same pads: GCT `BD050-10-A-0-0500-L-D` or Taobao
  `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插`.
- **`ES1-O2-25-01` plugs directly upward against `B.Cu` (`Z = +3.05 mm`)**
  through three `Ø0.58 mm` NPTH bottom-entry holes on Row 1 pins `1 / 5 / 9`
  (`C / S / R` at `2.54 mm` pitch). Trim pins from `3.5 mm` to `~2.50 mm` so
  tips end at `Z = +5.55 mm` (`0.50 mm` recessed inside the PA6T plastic header
  and `1.25 mm` below the `6.80 mm` aluminum bay roof; well past `M50-315`'s
  `0.95 mm` contact point).
- **Desk-gap check:** Protrudes **`2.75 mm`** (`2.85 mm` max tol) below `Z = 0`
  — close to a Framework 13's `~2.8–3.0 mm` desk gap (fine on `≥ 3.0 mm` rear
  slots / FW16, tight on front slots or soft desk mats). Measure your laptop's
  desk gap at the intended slot before ordering.

## Envelope and frames

The model uses the [Framework reference card](../magnetic-charging/design/framework_expansion_card_reference.scad):
`30 × 32 × 6.8 mm` upper card body, `26 × 30 × 0.8 mm` PCB, `1.5 mm` floor and
lid, M2 mounting bosses.

| Item | Case frame (X, Y, Z) |
| --- | --- |
| Upper card body | X 0–30, Y 0–32, Z 0–6.8 |
| Interior (floor to lid underside) | X 1.5–28.5, Y 0–30.5, Z 1.5–5.3 |
| PCB | X 2–28, Y 0–30, Z 3.05–3.85 |
| Mounting holes H1, H2 | (3.7, 10.5), (26.3, 10.5), Ø2.2 |
| USB-C plug P1 | shoulder (15.0, 23.64), mating shell 8.25 × 8.19 × 2.40 mm, Z 2.25–4.65 |

`Y = 0` is the exposed end (outside the laptop when inserted). `Y = 32` is the
USB-C plug end. `F.Cu` faces the lid (`+Z`).

KiCad frame mapping (same as the [fwair card](../fwair/pcb/placement-plan.md)):
`Kx = case_x + 125`, `Ky = 157 − case_y`. `H1` and `H2` map to `(128.7, 146.5)`
and `(151.3, 146.5)`.

## Height budget (from [card-fit.scad](mechanical/card-fit.scad))

| Item | Height (mm) | Z span (mm) | Clearance / margin |
| --- | ---: | ---: | --- |
| Main PCB (`0.80 mm` 4-layer) | 0.80 | +3.05 → +3.85 | fixed by owned straddle plug `P1` (`C54829850`) |
| Space above PCB to stock lid underside | 1.45 | +3.85 → +5.30 | — |
| `J1` Harwin `M50-3150542` (`C6293298`) SMD header | 2.20 | +3.85 → +6.05 | **`0.75 mm`** to bay roof (`0.70 mm` solid lid roof + `0.05 mm` gap) |
| Trimmed `ES1-O2-25-01` pins (`~2.50 mm`) | 2.50 | +3.05 → +5.55 | `0.50 mm` inside PA6T housing, `1.25 mm` to bay roof |
| `STCC4` (left sensor island) | 1.20 | +3.85 → +5.05 | `0.25 mm` to stock lid underside |
| `SHT40` (left sensor island) | 0.50 | +3.85 → +4.35 | `0.95 mm` to stock lid underside |
| `RP2354A` QFN-60 | 0.90 | +3.85 → +4.75 | `0.55 mm` to stock lid underside |
| SOT-23-5 LDO (`AP2127K-3.3`) | 1.10–1.30 | +3.85 → +4.95–5.15 | `0.15–0.35 mm` *(verify w/ calipers)* |
| SOT-723 USB ESD (`TPD2EUSB30`) | 0.50 | +3.85 → +4.35 | `0.95 mm` to stock lid underside |
| 0603 `C7` 10 µF (`C96446`) | 0.90–1.00 | +3.85 → +4.75–4.85 | `0.45–0.55 mm` to stock lid underside |
| VSSOP-8 O₂ front-end (`TLV2333`) | 1.10 | +3.85 → +4.95 | `0.35 mm` to stock lid underside |
| `PTCMW-H16B-023` rear housing (straddle) | 3.65 ± 0.15 | +1.625 → +5.275–5.35 | `+0.35 mm` w/ `0.40 mm` lid relief pocket |
| 0402 passives, all on `F.Cu` | 0.50 | +3.85 → +4.35 | `0.95 mm` to stock lid underside |
| `U1` core inductor `L1`, on `F.Cu` | 1.00 | +3.85 → +4.85 | `0.45 mm` to stock lid underside |
| `ES1-O2-25-01` square body (`11.5 × 11.5 mm`) | 4.80 | +3.05 → −1.75 | cradled by `1.0 mm` bottom shroud (`Z = −2.75..−1.75`) |
| `ES1-O2-25-01` `Ø6.0 mm` circular inlet boss | 1.00 | −1.75 → **−2.75** | flush with bottom shroud (`−2.85 mm` max tol) |
| **Total protrusion below card floor (`Z = 0`)** | **2.75** | **0.00 → −2.75** | verify laptop rubber-feet gap ≥ `2.9 mm` |

## Placement

Coordinates are case-frame centers. KiCad coordinates are in brackets.

| Ref | Part / envelope | Center X, Y (KiCad X, Y) | Size X × Y × Z | Side |
| --- | --- | --- | --- | --- |
| `P1` | USB-C plug, YWF `PTCMW-H16B-023` (`C54829850`) | shoulder 15.00, 23.64 (140.00, 133.36) | 8.25×8.19×2.40 nose + 8.55×3.39×3.65 rear | edge notch |
| `U1` | `RP2354A` (`C41378174`) | 23.60, 23.32 (148.60, 133.68) | 7.0 × 7.0 × 0.9 | top |
| `Y1` | 12 MHz crystal (`C20625731`) | 11.60, 18.20 (136.60, 138.80) | 3.2 × 2.5 × 0.8 | top |
| `U2` | Diodes `AP2127K-3.3` LDO (`C156285`) | 6.20, 25.60 (131.20, 131.40) | 2.9 × 2.8 × 1.3 | top |
| `D1` | `TPD2EUSB30DRTR-TP` USB ESD (`C2844720`) | 15.00, 20.65 (140.00, 136.35) | 1.2 × 0.8 × 0.5 | top |
| `C7` | 10 µF 25 V 0603 VBUS bulk (`C96446`) | 6.00, 28.45 (131.00, 128.55) | 1.6 × 0.8 × 0.9 | top |
| `U3` | `STCC4` CO₂ sensor (`C49191471`, rot 0°) | 5.00, 2.90 (130.00, 154.10) | 3.0 × 4.0 × 1.2 | top |
| `U4` | `SHT40` temperature/RH (`C2848306`) | 5.00, 6.80 (130.00, 150.20) | 1.5 × 1.5 × 0.5 | top |
| `U5` | TI `TLV2333` O₂ AFE (`C527573`) | 24.45, 6.10 (149.45, 150.90) | 3.0 × 3.0 × 1.1 | top |
| `J1` | Harwin `M50-3150542` (`C6293298`) O₂ socket | 15.00, 10.115 (140.00, 146.885) | 6.86 × 3.40 × 2.20 | top |
| `JP1` | Cuttable `SENSOR_PWR` net-tie (`+3V3` → `SENSOR_VCC`) | 7.40, 13.90 (132.40, 143.10) | 1.5 × 0.5 copper | top |
| `L1` | 3.3 µH core inductor (`C42411119`, rot 180°) | 24.45, 28.55 (149.45, 128.45) | 2.0 × 1.6 × 1.0 | top |
| — | Remaining 0402 passives (incl. `ADC_AVDD` filter `R19/C30/C31` and `R20`) | locked BOM values | 1.0 × 0.5 × 0.5 | top |

All assembled parts sit on `F.Cu`. Test pads `TP1` to `TP10` are bare copper on
`B.Cu`. `P1` is straddle-mount (pads on both faces) and should be soldered
post-reflow if using single-sided SMT assembly.

- **Thermal-relief slots:** Two horizontal `1.0 mm` rounded-end slots (`case
  Y = 12.0–13.0`, `X = 3.2–10.8` and `19.2–26.8`) isolate the entire sensor
  island from `U1` (`RP2354A`), leaving an `8.4 mm` center bridge carrying `J1`.
- **`J1` socket holes:** `J1` sits dead-center at `case (15.00, 10.115)`
  (`KiCad (140.00, 146.885)`), with Row 1 `Ø0.58 mm` NPTH bottom-entry holes at
  `case Y = 10.75`, `X = 12.46 / 15.00 / 17.54` (`C = O2_CE`, `S = O2_WE_CELL`,
  `R = O2_RE`) and `2× Ø0.70 mm` locating-peg NPTH holes at `case Y = 10.115`,
  `X = 13.095 / 16.905`.
- **USB-C plug `P1`:** YWF `PTCMW-H16B-023` (`C54829850`, Drawing `P-TCM-007`
  Rev A0) `0.80 mm` PCB straddle-mount plug (`8.25 × 2.40 × 8.19 mm` mating
  steel shell, `8.55 × 3.65 (±0.15) × 3.39 mm` rear housing, `11.58 mm` total
  ahead of shoulder). Placed inside an `8.90 mm` board-edge notch with a
  `6.45 × 1.00 mm` tongue so the mating face aligns to the exact Framework
  datum (`KiCad Y = 121.78` / `case Y = 35.22`). `card-fit.scad` cuts an
  `8.3 × 2.5 mm` rectangular plug opening in the end wall and a `0.40 mm`
  internal relief pocket in the lid over the `3.65 mm` rear housing.
- **Lid & shroud:** The lid has a `3 × 3` vent grille centered at `case (5.00,
  5.00)` (`Ø1.4 mm` holes at `2.0 mm` pitch) directly over `STCC4` (`Y = 2.90`)
  and `SHT40` (`Y = 6.80`), plus a `0.80 mm` internal relief pocket over `J1`
  (leaving `0.70 mm` solid plastic lid roof below the `Z = 6.80 mm` bay roof).
  The `ES1-O2-25-01` inlet points straight down into open under-laptop air
  through a `Ø6.40 mm` aperture in the bottom shroud flush at `Z = −2.75 mm`.

## Air path and heat

- Both `STCC4` and `SHT40` face the lid and share the `3 × 3` vent window on
  the left side of the sensor island (`3.9 mm` apart, `27.6 mm` center-to-center
  from `U1`), thermally separated from the MCU/LDO/crystal half by the two
  `1.0 mm` horizontal slots.
- The card has a `GND` pour on `F.Cu` and `B.Cu` plus a solid `GND` plane on
  `In1.Cu`. Rule areas keep all copper (pour, tracks, vias) off the `SHT40`
  body except its four pad stubs (datasheet rule), and keep pours off the
  `STCC4` cap.
- `STCC4` infers CO₂ from thermal conductivity. The lid vent and thermal slots
  reduce self-heating, not cross-sensitivity to changing O₂. Keep the
  ambient-air validity limit from [README.md](README.md#measurement-limits).

## Electrical blocks

Reuses the `fwair` Rev A `RP2354A` core architecture, updated to parts on hand
from LCSC order `SO2612206381`: `P1` YWF `PTCMW-H16B-023`, `D1`
`TPD2EUSB30DRTR-TP` SOT-723 ESD, `R2/R3` 27 Ω series, `R1` 5.1 kΩ CC1
pull-down, `U1` `RP2354A`, `Y1` 12 MHz crystal with 15 pF load capacitors and
1 kΩ XOUT series resistor, `U2` Diodes `AP2127K-3.3` LDO, `L1` Abracon
`AOTA-B201610S3R3-101-T` core inductor, `VREG_AVDD` (`R4/C4`) and `ADC_AVDD`
(`R19/C30/C31`) RC filters, decoupling, and `B.Cu` test pads `TP1–TP10`.

```text
USB-C plug P1 ── ESD/logic ── RP2354A U1 ── USB CDC to laptop
                                   │
       3V3 ├── STCC4 U3 (left, I²C0: GP16 SDA, GP17 SCL, 0x64)
           │      └── SHT40 U4 on STCC4 SDA_C/SCL_C (compensation bus)
           │
           └── O2 AFE U5 (right) ── ADC0/GP26
                  │
             J1 F.Cu Harwin M50-3150542 (C6293298) ── direct B.Cu ES1-O2-25-01
```

### STCC4 and SHT40 (from STCC4 datasheet Table 5 and SparkFun schematic)

| Part pin | Connect to |
| --- | --- |
| `STCC4` pin 1 `SCL` | `RP2354A` `GP17` (`U1` pin 28), 2.0 kΩ pull-up (`R11`) to `SENSOR_VCC` |
| `STCC4` pin 5 `SDA` | `RP2354A` `GP16` (`U1` pin 27), 2.0 kΩ pull-up (`R10`) to `SENSOR_VCC` |
| `STCC4` pin 3 `ADDR` | `GND` → address `0x64` |
| `STCC4` pin 2 `SDA_C` | `SHT40` pin 1 `SDA` |
| `STCC4` pin 8 `SCL_C` | `SHT40` pin 2 `SCL` |
| `STCC4` pin 6 `VDDIO`, pin 7 `VDD` | `SENSOR_VCC` (`+3V3` via cuttable net-tie `JP1`), 100 nF to `GND` |
| `STCC4` pin 4 `VSS` | `GND` |
| `SHT40` pin 3 `VDD` | `SENSOR_VCC` (`+3V3` via cuttable net-tie `JP1`), 100 nF to `GND` |
| `SHT40` pin 4 `VSS` | `GND` |

No pull-ups on the `SHT40` bus; `STCC4` drives `SCL_C` and includes internal
10 kΩ pull-ups (`SHT4x` address `0x44`).

### O2 channel

- `J1` (`o2-co2:PinSocket_2x05_P1.27mm_H2.15_BottomEntry_SMD`, populated with
  **Harwin `M50-3150542` `C6293298`**) sits on `F.Cu` at `KiCad (140.00,
  146.885)` with Row 1 pins `1` (`O2_CE`), `5` (`O2_WE_CELL`), and `9`
  (`O2_RE`) directly over three `Ø0.58 mm` NPTH bottom-entry holes at exact
  `2.54 mm` pitch. Trim the sensor's `3.5 mm` pins to **`~2.50 mm`** and plug
  straight upward from `B.Cu` after reflow — never solder directly to sensor
  pins.
- `U5` is a TI `TLV2333IDGKR` (`C527573`, VSSOP-8, `1.1 mm` max, zero-drift
  `15 µV` max offset, `17 µA/ch`, `1.8–5.5 V`; pin-compatible alternate:
  `OPA2391DGKR` `C44383322`). Op-amp A is the potentiostat and op-amp B is the
  transimpedance stage. `R12`/`R13` (`10 kΩ`/`10 kΩ`) set `O2_VBIAS` to
  `1.65 V`, and `R14`/`R15` (`5.1 kΩ`/`10 kΩ`) set `O2_VRE` to `2.185 V`, so
  the working electrode sits **`0.535 V` below** the reference electrode
  (centered in the `ES1-O2` −400 to −600 mV bias band). `R16` (`100 Ω`
  recommended load) sits in series with the **working electrode** (`J1.5
  O2_WE_CELL → R16 → O2_WE`), while `U5.1` drives `O2_CE` (`J1.1`). `R18` +
  `R20` (two `10 kΩ` in series = `20 kΩ`) with `C28` (`100 nF`, `f_c ≈ 80 Hz`)
  form the TIA feedback, and `R17` (`1 kΩ`) / `C27` (`100 nF`) filter the
  `ADC0` (`GP26`, `U1` pin 40) input. `ADC_AVDD` (`U1` pin 44) is isolated from
  digital `+3V3` by `R19` (`33 Ω`) + `C30` (`4.7 µF`) + `C31` (`100 nF`). The
  `20 kΩ` gain covers the full `0–25%` vol. range (`57.5 µA` typ / `67.5 µA`
  max → `1.35 V` swing inside the `1.65 V` half rail).
- Confirm bias polarity (`WE` below `RE`, per [Honeywell OP19](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-ca/products/sensors/gas-sensors/common/documents/hon-ia-hss-op19-4oxll-5oxll-citicel.pdf?download=false)
  and SGX AN2) and `R16` load placement against EC Sense's reference schematic
  before plugging in a bare cell.

## Production BOM and sourcing

The card BOM (22 unique lines, 59 placed SMD parts) maximizes reuse of parts
already purchased in LCSC order `SO2612206381` (17 lines owned), leaving only
**5 parts** to buy for the PCB plus the bare O₂ sensor:

- **To buy for card PCB (4 active parts + 1 socket):**
  - `U3` Sensirion `STCC4-D-R3` (`C49191471`, Taobao / DigiKey / Mouser)
  - `U4` Sensirion `SHT40-AD1B-R3`/`-R2` (`C2848306`/`C2909890`, Taobao / DigiKey / Mouser)
  - `U5` TI `TLV2333IDGKR` (`C527573`, LCSC/JLCPCB + Taobao)
  - `L1` Abracon `AOTA-B201610S3R3-101-T` (`C42411119`, LCSC/JLCPCB — required by RP2350 SMPS `Isat ≥ 1.5 A` / ±20% spec; do **not** substitute `C98035`)
  - `J1` **Harwin `M50-3150542`** (**LCSC/JLCPCB `C6293298`**, `1.27 mm 2×5P H = 2.20 mm` dual-entry / bottom-entry SMD female header; pegless drop-ins on the same pads: GCT `BD050-10-A-0-0500-L-D` or Taobao `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插` / `双面插`)
- **Already owned (`SO2612206381`, 17 lines):** `U1` (`C41378174`), `U2`
  (`C156285`, Diodes `AP2127K-3.3TRG1`), `Y1` (`C20625731`), `P1` (`C54829850`,
  YWF `PTCMW-H16B-023`), `D1` (`C2844720`, `TPD2EUSB30DRTR-TP` SOT-723), `C7`
  (`C96446`, 0603 10 µF), `C1–C4/C30` (`C368809`), `C5/C6/C25` (`C52923`),
  `C8–C19/C22–C29/C31` (`C60474` / alt `C307331`), `C20–C21` (`C86285`),
  `R2–R3` (`C2483156`), `R4/R19` (`C138002`), `R16` (`C106232`), `R7/R8/R17`
  (`C11702`), `R10–R11` (`C4109`, 2.0 kΩ), `R1/R6/R14` (`C25905`),
  `R12/R13/R15/R18/R20` (`C25744`).
- **Removed / zero-BOM:** `D2` LED and `R5` omitted (saves 1.5 mA / heat);
  `R9` 0 Ω replaced by cuttable copper net-tie `JP1`.
- **O₂ sensor & mechanical:**
  - EC Sense `ES1-O2-25-01` bare O₂ cell (Taobao in stock; trim `3.5 mm` pins
    to `~2.50 mm` before plugging into `J1` from `B.Cu`).
  - 2× M2 screws and 3D-printed card base (with `2.75 mm` bottom shroud) +
    ventilated lid.
- **Assembly rules:** No-clean solder paste ONLY — **never wash or
  ultrasonically clean** boards populated with `STCC4` or `SHT40`. Solder
  straddle-mount `P1` post-reflow if ordering single-sided SMT.

Run `make bom` in `pcb/` to export the exact BOM CSV
(`pcb/build/o2-co2-card-bom.csv`).

## Sensor choice and stock (checked 23 December 2026)

Only `1.45 mm` is free above the PCB under the stock lid, so `STCC4` (`4.0 × 3.0 × 1.2 mm`)
is the only CO₂ sensor that fits the card envelope (`SCD40`/`SCD41` are `6.5 mm`
tall). `STCC4` and `SHT40` are available on Taobao as well as DigiKey/Mouser.
See [o2-sensor-options.md](o2-sensor-options.md) for the full O₂ sensor survey.

## One-side 4-layer layout

Every assembled component sits on `F.Cu`, routed across 4 layers by
`pcb/route_board.py`:
- **`F.Cu`:** all 59 assembled components, short local tracks, and `GND` pour
  (with `STCC4` and `SHT40` keepouts).
- **`In1.Cu`:** solid `GND` reference plane (zero signal tracks, `SHT40`/`STCC4`
  keepouts).
- **`In2.Cu`:** primary signal & power routing layer (with `U1` QFN-60 inward
  vias in the `1.30 mm` ring around the thermal pad).
- **`B.Cu`:** secondary routing, bare copper test pads `TP1–TP10`, `P1` bottom
  pads, and `GND` pour.

## Pre-order verification gates

1. ~~Route the single-PCB 4-layer card with full GND fills and sensor keepouts.~~
   **Done** — `make check` passes with 0 ERC, 0 DRC, 0 unconnected items, 0
   schematic parity errors.
2. **Measure your Framework laptop's underside desk gap** at the intended slot
   to confirm it clears the card's `2.75 mm` bottom shroud (`2.85 mm` max tol).
3. **Verify `ES1-O2-25-01` pin-row edge offset on a physical sample** (or from
   EC Sense's STEP CAD): the datasheet Page 3 drawing scales to `1.75 mm` from
   the rear edge (`4.00 mm` from body center) without a printed numeric callout.
4. Confirm `PTCMW-H16B-023` physical PCB tongue (`6.45 × 1.00 mm`, `0.80 mm`
   thick) and `STCC4`/`SHT40` land patterns on a 1:1 paper printout or sample
   part.
5. Confirm `ES1-O2-25-01` bias polarity and `R16` (`100 Ω`) load placement
   against EC Sense's reference schematic before plugging in the bare cell.
6. Print `card-fit.scad` base + lid and check `PTCMW-H16B-023` mating depth,
   `U2` (`AP2127K-3.3`) height against the `1.45 mm` lid gap, `J1` lid pocket
   clearance, and `ES1-O2-25-01` flush bottom fit.
7. Measure `STCC4`/`SHT40` self-heating and O₂ ADC noise on the first assembled
   card.

## Checks & fabrication

```sh
cd fwair-o2-co2/pcb
make check   # ERC, DRC with parity, BOM, 3D models, one-side check
make fab     # gerbers, drill, schematic PDF, BOM, pos, zip -> build/fab/
```

Run OpenSCAD from the repository root:

```sh
# Check the fit model and print the height budget.
openscad -o /tmp/o2-co2-card.csg fwair-o2-co2/mechanical/card-fit.scad

# Export base and ventilated lid STLs into the git-ignored stl/ folder.
mkdir -p fwair-o2-co2/mechanical/stl
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-base.stl \
    -D 'print_part="base"' fwair-o2-co2/mechanical/card-fit.scad
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-lid.stl \
    -D 'print_part="lid"' fwair-o2-co2/mechanical/card-fit.scad

# View the interior with the shell hidden.
openscad -D 'show_shell=false' fwair-o2-co2/mechanical/card-fit.scad
```

## Sources

The numbers in this plan come from these documents (see also
[references.md](references.md)). Check them again before ordering, because
vendors change parts and datasheets.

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
Confirm them before ordering. The ES1 pin length (`3.5 mm`), tab width, pin
pitch, and the `C/S/R` contact labels are read from the datasheet dimension
drawing. The JLCPCB stock count is a dated snapshot.
