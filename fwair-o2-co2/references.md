# External Reference Files Consulted (`fwair-o2-co2`)

This document records all external datasheets, mechanical drawings, reference
schematics, product listings, and photos consulted while designing and
verifying the single-PCB all-in-one `fwair-o2-co2` expansion card.

---

## 1. Selected Components & Mechanical References

| Component / Topic | File / Source | Exact URL | Key Facts Extracted & Used |
| --- | --- | --- | --- |
| **Framework Expansion Card shell** | Framework ExpansionCards GitHub reference | https://github.com/FrameworkComputer/ExpansionCards | Card envelope `30.0 × 32.0 × 6.8 mm`, `1.5 mm` walls/lid, `26.0 × 30.0 × 0.8 mm` PCB at `Z = +3.05..+3.85 mm`, M2 bosses at `(3.7, 10.5)` and `(26.3, 10.5)`. |
| **`P1` USB-C plug** (`C54829850`) | YWF `PTCMW-H16B-023` Drawing `P-TCM-007` Rev A0 (PDF) | https://datasheet.lcsc.com/datasheet/pdf/167dbaa26556fcca8862ab0e0cb8868f.pdf?productCode=C54829850 | Straddle-mount for `0.80 mm` PCB; mating shell `8.25 × 2.40 × 8.19 mm`, rear housing `8.55 × 3.65 (±0.15) × 3.39 mm`, `6.50 (+0/−0.1) × 1.00 mm` PCB tongue, `11.58 mm` total ahead of shoulder. |
| **`U1` MCU** (`C42116634`) | STMicroelectronics `STM32C071KB` Datasheet DS14693 (PDF) | https://www.st.com/resource/en/datasheet/stm32c071kb.pdf | UFQFPN-32 (`5.0 × 5.0 × 0.6 mm`, `0.5 mm` pitch), Cortex-M0+ up to 48 MHz, 128 KB flash, crystal-less Full-Speed USB (`HSI48` + CRS on `PA11`/`PA12`), 5 V-tolerant GPIOs (`PB3–PB5`), internal USB DFU ROM bootloader (AN2606). |
| **`D2` RGB LED** (`C965884`) | XINGLIGHT `XL-3210RGBC-YG` LCSC page | https://www.lcsc.com/product-detail/C965884.html | Side-view common-anode RGB LED (`3.2 × 1.5 × 1.0 mm`, `1.25 mm` max height), powered from `VBUS` (5 V) and driven open-drain on `PB3–PB5`. |
| **`BZ1` piezo buzzer** (`C49246958`) | XHXDZ `SMD9018` LCSC page | https://www.lcsc.com/product-detail/C49246958.html | `9.0 × 9.0 × 1.8 mm` passive 4 kHz SMD piezo transducer (non-washable), driven from `PA6`/`TIM3_CH1` via `330 Ω`. |
| **`SW1` `BOOT0` tactile switch** (`C231329`) | Omron `B3U-1000P` LCSC page | https://www.lcsc.com/product-detail/C231329.html | `3.0 × 2.5 × 1.6 mm` top-actuated SPST SMD tactile switch, wired from `PA14/SWCLK/BOOT0` to `+3V3` via `R25` (`1 kΩ`, `C11702`). |
| **`U2` 3.3 V LDO** (`C156285`) | Diodes Inc. `AP2127K-3.3TRG1` Datasheet (PDF) | https://www.diodes.com/assets/Datasheets/AP2127.pdf | `3.3 V`, `300 mA`, `60 µVrms` noise, SOT-23-5 (`1.10–1.30 mm` height). |
| **`D1` USB ESD diode** (`C2844720`) | Tech Public `TPD2EUSB30DRTR-TP` LCSC page | https://www.lcsc.com/product-detail/C2844720.html | 2-ch unidirectional USB TVS, `0.4 pF`, SOT-723 (`≤ 0.50 mm` height). |
| **`U3` CO₂ sensor** (`C49191471`) | Sensirion `STCC4` Datasheet D1 (PDF) | https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf | `4.0 × 3.0 × 1.2 mm`, 400–5,000 ppm thermal conductivity, I²C `0x64` (`ADDR=GND`), dedicated `SDA_C`/`SCL_C` bus (internal 10 kΩ pull-ups), no-clean paste only (never board-wash), background-gas cross-sensitivity limits. |
| **`U4` Temp/RH sensor** (`C2848306`) | Sensirion `SHT4x` Datasheet V7.3 (PDF) | https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf | `1.5 × 1.5 × 0.5 mm` DFN-4, I²C `0x44`, `0.4 µA` avg, strict all-layer no-copper keepout under body, no-clean paste only. |
| **STCC4 + SHT40 wiring** | SparkFun Qwiic `STCC4` Reference Schematic (PDF) | https://cdn.sparkfun.com/assets/3/a/7/a/2/SparkFun_Qwiic_CO2_Sensor_STCC4.pdf | Host I²C pull-ups, direct `SDA_C`/`SCL_C` connection to SHT40 without extra pull-ups. |
| **`U5` O₂ analog front-end** (`C527573`) | TI `TLV2333` Datasheet (PDF) | https://www.ti.com/lit/ds/symlink/tlv2333.pdf | Dual zero-drift op-amp, VSSOP-8 (`1.1 mm` max), `15 µV` max offset, `17 µA/ch`, `1.8–5.5 V`. |
| **O₂ sensor (`ES1-O2-25-01`)** | EC Sense `ES1-O2-25-01` Datasheet V1.4 (PDF, `20250228`) | https://ecsense.com/wp-content/uploads/2021/01/ES1-O2-25-01-Oxygen-Gas-Sensor_Datasheet_V1.4_20250228.pdf | `11.5 ± 0.1 × 11.5 ± 0.1 mm` body (`4.8 mm` square body + `1.0 mm` `Ø6.0 mm` circular inlet boss = `5.8 ± 0.1 mm` total; `Ø5.0 mm` white membrane), `12.5 ± 0.1 mm` across `5.0 × 1.5 mm` side tabs, `3× Ø0.40 ± 0.01 mm` pins (`3.5 ± 0.1 mm` long, `2.54 ± 0.02 mm` pitch, `C / S / R` left-to-right in Bottom view), −400 to −600 mV bias, `100 Ω` recommended load, −40 to −55 µA in air, never solder directly to pins. |
| **O₂ sensor (LCSC listing)** | LCSC `C528678` Datasheet / Product API | https://datasheet.lcsc.com/datasheet/pdf/1028fc7daf892e13dad1cfa18bd61b2c.pdf?productCode=C528678 | Confirmed LCSC part number `C528678` (`EC Sense ES1-O2-25-01`, listed ~$26.63 USD, global stock 0 at check time). |
| **O₂ sensor (Taobao photo)** | User-supplied Taobao product image (committed as [images/es1-o2-25-01.png](images/es1-o2-25-01.png)) | https://gcdnb.pbrd.co/images/TtLtzUUjyD7A.png | Confirmed bare `EC-Sense O2 25%` square cell (`Ø6 mm` circular boss, white membrane, `0.5 mm` side tabs). |
| **O₂ sensor (side & pins photo)** | User-supplied product image (committed as [images/es1-o2-25-01-pins.png](images/es1-o2-25-01-pins.png)) | https://gcdnb.pbrd.co/images/ArUe9wNc11Mo.png | Confirmed single row of 3 pins near one edge of the rear face, side tabs, and circular white-membrane inlet boss. |
| **O₂ bias polarity convention** | Honeywell `OP19` / `4OXLL` Application Note (PDF) | https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-ca/products/sensors/gas-sensors/common/documents/hon-ia-hss-op19-4oxll-5oxll-citicel.pdf?download=false | Standard −600 mV WE-below-RE electrochemical O₂ bias convention. |
| **`J1` O₂ socket (selected, JLC in stock)** | Harwin `M50-3150542` (`C6293298`) Customer Information Sheet `M50-315XXXX` & Component Spec `C02913` | https://biakom.com/pdf/M50-315.pdf | JLCPCB SMT in-stock `1.27 mm 2×5P H = 2.20 mm` dual-entry / bottom-entry SMD female header (`6.86 × 3.40 × 2.20 mm` PA6T body, `4.65 mm` lead span, `0.95 mm` bottom-entry contact point, `0.40 mm` square/round pin spec, gold-flash contact + tin tail, `2× Ø0.55 ± 0.05 mm × 0.70 mm` locating pegs at `X = ±1.905 mm` → `Ø0.70 mm` NPTH + `3× Ø0.65 mm` pin NPTH). |
| **O₂ socket (pegless drop-in ref)** | GCT `BD050` Mechanical Drawing (PDF) | https://gct.co/files/drawings/bd050.pdf | Pegless `1.27 mm 2×5P H = 2.15 mm` dual-entry / bottom-entry SMD female header (`6.59 × 3.00 × 2.15 mm` LCP body, `D = 4.50–5.00 mm` lead span); drop-in alternate on the same SMD pads (along with Taobao `1.27 2*5P 贴片排母 塑高2.1mm 下插`). |

---

## 2. Evaluated & Rejected / Superseded Candidates

These files and datasheets were inspected and ruled out with concrete
mechanical, electrical, or sourcing reasons:

| Candidate | File / Source | Exact URL | Why Not Used |
| --- | --- | --- | --- |
| **`GCT BD075`** (`1.27 mm` 1×N SMD socket) | GCT `BD075` Drawing (PDF) | https://gct.co/files/drawings/bd075.pdf | Top-entry only, `4.60 mm` tall (too tall for bay roof, closed bottom). |
| **`GCT BD055`** (`1.27 mm` 2×N SMD socket) | GCT `BD055` Drawing (PDF) | https://gct.co/files/drawings/bd055.pdf | Top-entry only (`2.25 mm` tall, closed bottom). |
| **`GCT BD060`** (`1.27 mm` 2×N SMD socket) | GCT `BD060` Drawing (PDF) | https://gct.co/files/drawings/bd060.pdf | Taller stack-height series; superseded by `BD050` (`2.15 mm` dual-entry). |
| **`GCT BD080`** (`1.27 mm` 1×N THT socket) | GCT `BD080` Drawing (PDF) | https://gct.co/files/drawings/bd080.pdf | Through-hole, `4.30 mm` insulator height + `2.30 mm` tail (too tall). |
| **`GCT BG125`** (`2.54 mm` bottom-entry socket) | GCT `BG125` Drawing (PDF) | https://gct.co/files/drawings/bg125.pdf | `5.0 mm` / `7.5 mm` insulator height (far too tall for `Z = +3.85..+6.80 mm`). |
| **`XFCN IC254V-12-08-0743`** (`C2874007`) | LCSC `C2874007` Datasheet (PDF) | https://datasheet.lcsc.com/datasheet/pdf/6148edd9800a3ee822a8c0f8c7e67015.pdf?productCode=C2874007 | Standard `2.54 mm` machined round-pin IC socket cup is `4.68 mm` tall (`4.43 mm` barrel) — exceeds the `2.95 mm` space above `F.Cu`. |
| **`Mill-Max 0627-0-15-15-21-27-10-0`** | Mill-Max `0627` Product Page | https://www.mill-max.com/products/receptacle/0627 | Mechanically ideal (`2.36 mm` overall, zero-profile, `0.38–0.56 mm` pins), but US-only stock (DigiKey/Mouser) and not readily available on Taobao/LCSC domestic; replaced by the Taobao-available `1.27 mm 2×5P H = 2.15 mm` bottom-entry SMD header. |
| **`Harwin M50-3130545`** (`C6659242`) | Harwin Archer M50 Product Page | https://www.harwin.com | Single-row `1×5P H = 2.10 mm` pegless dual-entry SMT (`C6659242`, only 2 pcs in JLC stock); superseded by `2×5P` `M50-3150542` (`C6293298`) for stock and 2× mechanical peel strength. |
| **`Samtec CLP-105-02-L-D-BE`** (`C6533993`) | Samtec `CLP` Series Datasheet `F-226` (PDF) | https://suddendocs.samtec.com/catalog_english/clp_sm.pdf | Genuine pegless `-BE` bottom-entry (`H = 2.29 mm`, 5 pcs in JLC stock), usable as a pegless alternate (`2.41 mm` + PCB bottom insertion fits the single-PCB card). Non-`-BE` variants do not support bottom entry. |
| **`YIXINYING YXY-PM1.27-2X5PIN-SMT-H2.0U`** (`C56779460`) | YIXINYING `YXY-PM1.27-2X5PIN-SMT-H2.0U` Drawing (SZLCSC PDF) | https://www.lcsc.com/product-detail/C56779460.html | **Rejected after cross-section inspection:** upright `U型` tuning-fork contact has a solid phosphor-bronze bridge blocking the bottom of every pin cavity (top-entry only, no bottom entry), and total seated height is `2.30 ± 0.25 mm` (up to `2.55 mm`). |
| **`Harwin H3153-05`** (`C17188747`) & **`TE 5050864-1 / 5050865-3`** (`C5169830` / `C5169365`) | LCSC / Harwin / TE PCB Pin Receptacles | https://www.lcsc.com/product-detail/C17188747.html | Zero-profile THT pin sockets in JLC stock, but `H3153-05` is for `Ø0.46–0.51 mm` pins (`3.56 mm` long — too loose & too tall) and TE Series 3/4 are `6.5–6.6 mm` long for `Ø0.66–1.04 mm` pins. |
| **`muRata LQM2MPN3R3NG0L`** (`C98035`, owned) | LCSC `C98035` / muRata spec | https://www.lcsc.com/product-detail/C98035.html | Multilayer ferrite ±30%, `1.2 A` Itemp — fails RP2350 SMPS `Isat ≥ 1.5 A` / ±20% / wire-wound requirement; kept Abracon `C42411119`. |
| **`EC Sense ES4-O2-25%`** | EC Sense ES4 series specs | (Taobao listing sibling) | Industrial 4-series cylinder (`Ø20 × 16.6 mm`) — far too large for the expansion card; must select `ES1-O2-25%` (`11.5 × 11.5 × 5.8 mm`). |

---

## 3. Live APIs Queried During Verification

- **LCSC Product Detail API** (`https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<CODE>`): queried live for `C527573`, `C42411119`, `C54829850`, `C2844720`, `C156285`, `C96446`, `C528678`, `C2874007`, `C115171`, `C59983`, `C350283`.
- **EasyEDA Component API** (`https://easyeda.com/api/products/<CODE>/components?version=6.4.19.5`): queried for `C54829850` (`PTCMW-H16B-023` footprint verification).
