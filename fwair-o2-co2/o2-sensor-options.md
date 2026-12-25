# O₂ Sensor Options Survey (`fwair-o2-co2`)

A comprehensive survey of O₂ sensor technologies, commercial parts, mounting
architectures, sockets, and analog front-end choices evaluated for the
Framework Expansion Card envelope (`30.0 × 32.0 × 6.8 mm` nominal body,
`26.0 × 30.0 × 0.8 mm` PCB, `~2.8–3.0 mm` desk clearance under a Framework
laptop).

---

## Why Retail SMD MEMS O₂ Chips Do Not Exist Today

Unlike CO₂ (`STCC4`, `SCD4x`) or VOC/RH/T (`SGP4x`, `SHT4x`), none of the major
SMD MEMS gas-sensor vendors (**Sensirion**, **Bosch**, **SPEC Sensors /
Interlink**, **Winsen MEMS**, **Renesas**, **ScioSense**) sell an off-the-shelf
SMD O₂ sensor chip for ambient air:

- **MOx (metal-oxide) films** struggle to quantify absolute O₂ in ambient air
  because air is already ~20.9% O₂, swamping small percent-level variations.
- **Thermal-conductivity MEMS** (the principle used by `STCC4` for CO₂) cannot
  separate O₂ from N₂ because their thermal conductivities are nearly identical.
- **SPEC Sensors / Interlink**'s 3 mm printed electrochemical cells cover
  pollutant/toxic gases (CO, O₃, NO₂, H₂S, SO₂, EtOH) only — no O₂ cell is in
  their catalog ([Interlink / SPEC Sensors](https://www.interlinkelectronics.com/subsidiaries/spec-sensors)).

As a result, compact room-air O₂ sensing comes down to **solid-polymer
electrochemical cells**, **miniature wet/capillary electrochemical cells**,
**optical fluorescence-quenching**, or **emerging B2B MEMS solid-electrolyte
chips**.

---

## 1. Sensor Hardware Candidates

### Tier 1 — Ultra-Compact Solid-Polymer Electrochemical (All-in-One Card Capable)

These are the smallest retail-buyable O₂ sensors on the market (`~5.8 mm`
body height), and the only ones that fit inside the `30 × 32 mm` footprint with
a modest under-card shroud (`1.95 mm` recessed / `2.75 mm` direct):

| Sensor | Size (mm) | Principle & Specs | Sourcing & Reference URLs |
| --- | --- | --- | --- |
| **EC Sense `ES1-O2-25-01`** *(Selected)* | `11.5 × 11.5 × 5.8` (`4.8` square body + `1.0` `Ø6.0` inlet boss; `12.5` w/ side tabs; `3.5` pins; `<0.7 g`) | Solid-polymer 3-electrode biased EC (`−400 to −600 mV`, `100 Ω` load, `−40 to −55 µA` in air, `0–25%` vol.). **Never solder directly to pins.** Do not confuse with `ES4-O2-25%` (`Ø20 × 16.6 mm`). | Taobao (in stock); LCSC `C528678` (usually 0 global stock). [Datasheet V1.4 (PDF)](https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf), [LCSC C528678 PDF](https://datasheet.lcsc.com/datasheet/pdf/1028fc7daf892e13dad1cfa18bd61b2c.pdf?productCode=C528678) |
| **Amphenol SGX `PS1-O2-25%`** *(Western drop-in class)* | `11.5 × 11.5 × ~5.5–5.8` (`<0.7 g`) | Solid-polymer 3-electrode EC (`0–25%` vol., `0.2 ± 0.03 nA/ppm`, `>5 yr` life, `T90 < 10 s`). Western OEM-badged sister to the `ES1-O2-25%` platform. Confirm exact pinout/bias on SGX datasheet (`DS-409-PS1&PS4-O2-25.pdf`) before plugging into an `ES1` socket. | Western retail stock via Mouser, DigiKey, RS (`254-1544`), Farnell (`4036486`). [SGX Product Page](https://sgxsensortech.com/sensor/ps1-o2-25), [RS Components](https://au.rs-online.com/web/p/environmental-sensor-ics/2541544), [Farnell UK](https://uk.farnell.com/amphenol-sgx-sensortech/ps1-o2-25/gas-detection-sensor-oxygen/dp/4036486) |
| **Euro-Gas `O2 SS MICRO`** | Micro solid-state pin package (`~11.5 × 11.5` class) | Solid-state/solid-polymer EC (`T90 < 10 s`), optional mini I²C/voltage transmitter board. | UK/EU industrial distributor. [Euro-Gas Product Page](https://euro-gasman.com/product/oxygen-o2-ss-gas-sensor-micro-version/) |

### Tier 2 — True Chip-Scale MEMS O₂ (Zero-Protrusion Potential, B2B Only)

| Sensor | Size (mm) | Principle & Specs | Sourcing & Reference URLs |
| --- | --- | --- | --- |
| **FaradaIC `Faraday-Ox`** (MECS-Technology®) | **Bare chip: `2 × 2 × ~1`**; packaged module: `~10 × 25 × 5` or `20 × 20 × 10` | Microfabricated solid-electrolyte electrochemical cell on silicon, `<5 µW`, `<1 s` response, digital UART/I²C + temp/RH compensation, no liquid electrolyte. | **B2B / quote-only** (no public retail cart pricing). Request eval kit/quote directly from [FaradaIC](https://faradaic.io/) or North American distributor [Electro Optical Components](https://www.eoc-inc.com/o2-sensors-worlds-smallest-oxygen-gas-sensor/). |

### Tier 3 — Sub-12 mm Miniature Industrial Electrochemical Cells (OEM / Protruding / Pod)

Smaller than standard `Ø20 × 16.6 mm` 4-series cans, but still taller than
`ES1-O2-25-01` and generally restricted to industrial/OEM channels:

| Sensor | Size (mm) | Principle & Notes | Reference URLs |
| --- | --- | --- | --- |
| **Teledyne DD-Scientific `MceL OXLF`** | **`8.3 × 14.4`** footprint (~75% less volume than 4-series; check OEM datasheet for exact height) | Lead-free ultra-compact rectangular EC cell. Narrow `8.3 mm` width is notable if mounted sideways in a thicker shell; OEM distribution. | [DD-Scientific MceL Collection](https://ddscientific.com/collections/mcel) |
| **Teledyne DD-Scientific `DceL OX` / `OXLF`** | `Ø20 × ~8.5–9` (half-height 4-series) | Half-height circular EC; still protrudes ~4–5 mm below a `6.8 mm` card. | [DD-Scientific DceL Collection](https://ddscientific.com/collections/dcel) |
| **Alphasense `O2-G2`** | `~Ø20 × ~8.4` (`<7 g`, Molex-style PCB socket) | Compact G-series wearable EC cell; industrial distributors only. | [Alphasense Store](https://store.alphasense.com/o2-g2/), [O2-G2 Datasheet (PDF)](https://www.alphasense.com/-/media/project/oneweb/oneweb/alphasense/products/datasheets/alphasense_o2-g2_datasheet.pdf?revision=73b07e28-db76-4593-aee0-79302a85fe11) |
| **Honeywell / City Tech `MICROceL`** & **`1-Series`** | `MICROceL`: `~14–17 × 10–12`; `1-Series`: `Ø20 × 10–17.4` | Miniature capillary EC used in BW MicroClip wearable detectors; OEM supply only. | [MICROceL Datasheet (PDF)](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/ja/products/sensors/gas-sensors/microcel/documents/sps-siot-citytech-microcel-cf-sensor-datasheet.pdf), [1-Series Brochure (PDF)](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/fr-fr/products/sensors/gas-sensors/1-series/documents/sps-ast-citytech-1-series-analogue-gas-sensors-brochure.pdf) |
| **Dräger `DrägerSensor XXS O2`** | `~20–25` wide flat plug-in | Proprietary personal-monitor EC cell (Dräger Pac / X-am); proprietary connector/pricing. | [Dräger XXS Product Page](https://www.draeger.com/en_aunz/Products/DraegerSensor-XXS) |

### Tier 4 — Optical Fluorescence-Quenching (Non-Depleting, 5+ yr Life)

Optical sensors measure luminescence lifetime/phase quenching of an O₂-sensitive
dye (`PtTFPP` or `Ru(dpp)`). They do not consume O₂, have no consumable
electrolyte, and last 5+ years:

| Option | Size (mm) | Interface & Specs | Feasibility & Reference URLs |
| --- | --- | --- | --- |
| **DIY Phase Fluorometry + Commercial Optical Spot** (`PreSens SP-PSt3` / `PyroScience OXSP5`) | **Spot: `Ø5 × 0.023–1.0`** + SMD LED (`405`/`450 nm`), SMD PIN photodiode, red long-pass filter, TIA on your `0.8 mm` PCB | Modulate excitation LED (`~5–50 kHz`) and compute phase shift (`tan θ = 2πfτ`) via digital lock-in on `RP2354A`. | **Only DIY path to fit 100% flush inside `6.8 mm` with buyable parts today.** High optical/analog R&D and calibration effort; spots cost `~€300`/pack of 8 (`OXSP5`) or MOQ 10 (`SP-PSt3`). [PyroScience Price List (PDF)](https://www.pyroscience.com/en/ADVIAL20T?file=files/website_data/Downloads/Price%20lists/PriceList%20FireSting_Sensors.pdf&cid=22083), [PreSens SP-PSt3 (WPI)](https://www.wpi-europe.com/products/biosensing/fiber-optic-oxygen-system/optical-oxygen-sensors--accessories-for-presens-meters/pst3-optical-oxygen-sensors-for-presens-meters.aspx), [Phase-Shift Sensor Paper (ResearchGate)](https://www.researchgate.net/publication/283525919_A_new_optical_sensor_for_sensing_oxygen_based_on_phase_shift_detection) |
| **SST Sensing `LuminOx LOX-02-S`** *(Best external-pod sensor)* | `Ø20 × 12.5` (sealed diffusion version) | `4.5–5.5 V` supply, `3.3 V` TTL UART streaming `ppO₂`, `%O₂`, barometric pressure, and temperature; 5+ yr life. | **Best off-the-shelf O₂ sensor if an external pod is acceptable.** Retail stock on Mouser/DigiKey/AliExpress (`~$120–160`). [SST LOX-02 Datasheet (PDF)](https://sstsensing.com/wp-content/uploads/2025/06/DS0030REV17_LuminOx-LOX-02.pdf), [PST LOX-02-S Datasheet (PDF)](https://www.processsensing.com/docs/datasheet/DS0144rev4_LOX-02-S.pdf) |
| **PyroScience `FDO2` / `FDO2-G2`** | `Ø28.5 × 28` (M16 thread) | UART/USB optical O₂ gas sensor. | Scientific/industrial pricing (`$300–1,000+`), far too large for card. [FDO2 Datasheet (PDF)](https://www.pyroscience.com/en/downloads/legacy?file=files/website_data/Downloads/Manuals/Meters/Datasheet_FDO2.pdf&cid=24471) |
| **PyroScience `Pico-O2`** & **PreSens `EOM-O2-mini`** | `Ø17 × 59` / `100 × 40 × 22` | OEM fiber-optic / spot reader modules. | Far too large for the card. [Pico-O2 Specs (PDF)](https://www.pyroscience.com/en/downloads/oem-devices?file=files/website_data/Downloads/Specifications/Meters/Specifications_PICO-O2.pdf&cid=10693), [PreSens EOM-O2-mini](https://www.presens.de/products/detail/electro-optical-module-eom-o2-mini) |

### Tier 5 — Standard 4-Series Cylindrical & Other Physics (Pod-Only or Unsuitable)

| Category | Representative Models | Size (mm) | Why Pod-Only or Unsuitable | Reference URLs |
| --- | --- | --- | --- | --- |
| **Standard 4-Series Galvanic EC** (2-pin, no bias needed) | Winsen `ME2-O2-Φ20` / `D20`, Figaro `SK-25F` / `TGS4260`, Alphasense `O2-A2` / `A3` / `M2`, City Tech `4OXV` / `7OX`, `AO-07` (`C3012640`) | `Ø20 × 16.4–17.4` | ~3× taller than `ES1-O2`; external pod only. Simpler AFE (just load resistor + op-amp, no bias). | [Winsen ME2-O2](https://www.winsen-sensor.com/sensors/o2-sensor/me2-o2.html), [Figaro Industrial Safety](http://www.figaro.co.jp/en/product/sensor/application/industrial-safety/index.html), [Alphasense O2-A2 (PDF)](https://www.alphasense.com/-/media/project/oneweb/oneweb/alphasense/products/datasheets/alphasense_o2-a2-datasheet_may26.pdf?la=en&revision=7500ee31-4a14-44b8-a0e3-10a74c29ae2e&hash=617FC5A66F5FB26D9AF6A00481E2E19E) |
| **Standard 4-Series Lead-Free Biased EC** (3-pin, `−600 mV`) | Honeywell `4OXLL`, SemeaTech `4O2-LF`, EURsense `mini O2-LF`, Membrapor `O2/M-100`, Sensorix `O2 30`, EC Sense `ES4-O2-25%`, Amphenol `PS4-O2-25%` | `Ø20 × 16.5–17.4` | External pod only. | [Honeywell OP19/4OXLL Note (PDF)](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-ca/products/sensors/gas-sensors/common/documents/hon-ia-hss-op19-4oxll-5oxll-citicel.pdf?download=false), [SemeaTech 4O2-LF](https://semeatech.com/m/view.php?aid=405), [EURsense](https://www.eursense.com/p/world-s-smallest-oxygen-gas-sensor-3252.html), [Membrapor](https://www.membrapor.ch/en/oxygen-sensors/), [Sensorix](https://sensorix.com/sensorix-o2-30-family-electrochemical-oxygen-sensors/) |
| **Ready-Made EC UART/I²C Modules** | EC Sense `TB200B-ES1-O2-25%-01` / SGX `PS1-O2-25%-MOD`, Winsen `ZE03-O2` | `40 × 30 × 12` / `Ø23.5 × 24.5` | Great for bench validation/calibration, too large for expansion card. | [EC Sense TB200B (PDF)](https://ecsense.com/wp-content/uploads/2021/03/TB200B-ES1ES4-O2_Datasheet_V3.0_20250812.pdf), [Winsen ZE03-O2](https://www.winsen-sensor.com/sensors/o2-sensor/ze03-o2.html) |
| **Ultrasonic O₂** | Aosong `AOF1010` (`C3012649`), Cubic `Gasboard-7500H / 8500D` | `60–80 × 24–26 × 14–30` | Too large **and wrong physics for room air**: ultrasonic only works in binary gas mixtures (e.g., O₂/N₂ in oxygen concentrators); ambient humidity and CO₂ shift sound speed and corrupt 20.9% O₂ readings. | [LCSC AOF1010 (`C3012649`)](https://www.lcsc.com/product-detail/gas-sensors_aosong-guangzhou-elec-aof1010_C3012649.html) |
| **Zirconia ($ZrO_2$) Limiting-Current** | Sensore `SO-B1 / SO-A2`, Cubic `Gasboard-8500Z` | `70 × 40 × 15.3` or probe cans | Heated to `300–700 °C` (`1–3 W`); unusable inside a laptop expansion card and next to `STCC4`/`SHT40`. | [Sensore SO-B1 (PDF)](https://sensore-electronic.com/wp-content/uploads/2025/07/SO-B1-xxx.pdf), [Cubic Zirconia O₂](https://www.cubic-combustion.com/products/zirconia-o2-sensor/) |
| **TDLAS (760 nm Laser) & Paramagnetic** | Cubic `Gasboard-2600` etc. | `180 × 60 × 30+` | Industrial/benchtop size, cost, and (for paramagnetic) vibration/orientation sensitivity. | — |

---

## 2. Card Integration Options (for `ES1-O2-25-01`)

### Mechanical Mounting Variants
- **Two-PCB recessed (`Option A`, recommended):** `0.8 mm` main PCB with front
  U-cutout + `0.6 mm` `o2-bridge` PCB on `F.Cu`. Protrudes **`1.95 mm`** below
  card floor (`8.75 mm` total) — clears Framework's `~2.8–3.0 mm` rubber feet
  on any slot. See [two-pcb/card-plan.md](two-pcb/card-plan.md).
- **Single-PCB direct (`Option B`):** 1 PCB (`0.8 mm`), no cutout, sensor
  seated against `B.Cu`. Simpler build and thicker `0.80 mm` lid roof, but
  protrudes **`2.75 mm`** (`9.55 mm` total) — verify desk gap `≥ 2.9 mm` first.
  See [single-pcb/card-plan.md](single-pcb/card-plan.md).
- **External pod (earlier Rev A):** Flush `6.8 mm` card shell with 4-wire cable
  to an external pod; works with `ES1-O2-25-01` or larger sensors like
  `LuminOx LOX-02-S`.

### Socket Options (Never Solder Directly to `ES1-O2` Pins)
- **Selected (JLCPCB SMT in stock):** **Harwin `M50-3150542`** (`LCSC C6293298`,
  `1.27 mm 2×5P H = 2.20 mm` dual-entry / bottom-entry SMD female header,
  gold-flash contact + tin tail, `0.40 mm` pin rating, `2× Ø0.70 mm` locating-peg
  NPTH + `3× Ø0.58 mm` bottom-entry pin NPTH —
  [Harwin M50-315 Drawing PDF](https://biakom.com/pdf/M50-315.pdf)).
  - Pegless drop-ins on the same SMD pads: **GCT `BD050-10-A-0-0500-L-D`**
    ([BD050 Drawing PDF](https://gct.co/files/drawings/bd050.pdf)) or Taobao
    `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插` / `双面插`.
- **Other JLC in-stock bottom-entry options:** **Harwin `M50-3150642`**
  (`C6898637`, `2×6P`, higher stock), **Samtec `CLP-105-02-L-D-BE`**
  (`C6533993`, pegless, `single-pcb/` only due to `2.41 mm` bottom insertion
  depth — [Samtec CLP PDF](https://suddendocs.samtec.com/catalog_english/clp_sm.pdf)),
  **Harwin `M50-3130545`** (`C6659242`, `1×5P` single-row, very low stock).
- **Zero-profile alternate (US-only stock):** **Mill-Max
  `0627-0-15-15-21-27-10-0`** (`2.36 mm` overall; DigiKey/Mouser only —
  [Mill-Max 0627](https://www.mill-max.com/products/receptacle/0627)).
- **Rejected:** `YIXINYING YXY-PM1.27-2X5PIN-SMT-H2.0U` (`C56779460`, upright
  `U型` contact blocks bottom entry and `2.30 ± 0.25 mm` seated height),
  standard `2.54 mm` machined IC sockets (`C2874007`, `4.68 mm` tall), JLC
  pin receptacles `Harwin H3153-05` / `TE 5050864-1` (pin size/length mismatch),
  and GCT `BD075`/`BD055`/`BD060`/`BD080`/`BG125` — see
  [references.md](references.md#2-evaluated--rejected--superseded-candidates).

### Analog Front-End (AFE) & ADC Options
- **Op-amp (`U5`):** **TI `TLV2333IDGKR`** (`C527573`, VSSOP-8, zero-drift
  `15 µV` max offset, `17 µA/ch` — [TLV2333 Datasheet PDF](https://www.ti.com/lit/ds/symlink/tlv2333.pdf));
  pin-compatible alternate **TI `OPA2391DGKR`** (`C44383322`).
- **Locked potentiostat/TIA values:** `−535 mV` bias (`WE` below `RE`),
  `R16 = 100 Ω` in series with `WE`, `20 kΩ` TIA feedback (`0.30–1.65 V` swing
  over `0–25%` O₂). See [board-review.md](board-review.md).
- **ADC:** Default `RP2354A` 12-bit `ADC0` (`GP26`) with RC-filtered
  `ADC_AVDD`; optional upgrade to an external 16-bit I²C ADC on `GP2/GP3` if
  needed after noise testing.

---

## 3. Summary Decision Guide

1. **Best buildable all-in-one card today:** **`EC Sense ES1-O2-25-01`**
   (Taobao) — or **`Amphenol SGX PS1-O2-25%`** if sourcing from Western
   distributors (Mouser/DigiKey/RS/Farnell). Pair with the
   [two-pcb recessed](two-pcb/card-plan.md) variant for guaranteed desk
   clearance.
2. **Only ways to hit zero protrusion (`≤ 6.8 mm`):** Request a B2B eval
   sample/quote for **`FaradaIC Faraday-Ox`** (`2 × 2 × 1 mm` MEMS chip), or
   build a **custom SMD phase-fluorometer** reading a `Ø5 mm` **`PreSens
   SP-PSt3` / `PyroScience OXSP5`** optical spot.
3. **Best sensor if an external pod is acceptable:** **`SST LuminOx LOX-02-S`**
   (`Ø20 × 12.5 mm`, optical, 5+ yr life, 3.3 V UART, built-in pressure &
   temperature compensation).
