# Framework O₂, CO₂, and 915 MHz LoRa Expansion Card (`fwair-o2-co2-lora`)

> **Prototype only.** The schematic is generated from the PCB. KiCad parity
> checks cannot catch a shared pin assignment error. Before ordering, verify
> the MCU and radio pinouts, exposed pads, BOM codes and RF network against
> the selected parts. Check SMA and cable clearance with the actual hardware.
> The firmware build targets the U585. The U575 remains a candidate.

Open [the KiCad 10 project](pcb/o2-co2-lora-card.kicad_pro). This is an
all-in-one, single-PCB Framework Expansion Card (`30 × 32 mm` upper shell,
`9.55 mm` total height including the bottom O₂ shroud) combining:

- **`STM32U585CIU6`** in `UFQFPN-48` (`7.0 × 7.0 × 0.6 mm`) — Cortex-M33 up to
  160 MHz, **2 MB Flash / 786 KB SRAM**, hardware AES/PKA crypto (`U585`),
  **14-bit ADC1**, crystal-less Full-Speed USB OTG (`HSI48` + CRS), internal
  LDO (`VCAP` = `4.7 µF`, no external SMPS inductor required).
- **Discrete 915 MHz LoRa RF Front-End (`+22 dBm`):** Semtech **`SX1262IMLTRT`**
  (`QFN-24`, `4 × 4 × 0.9 mm`), `32 MHz` 1.8 V TCXO (`Y1`, powered by `DIO3`),
  `15 µH` internal DC-DC buck inductor (`L1`), discrete 915 MHz TX harmonic
  filter / matching network (`L2–L4`, `C37–C41`) + RX lattice balun (`L5–L6`,
  `C42–C44`), pSemi **`PE4259-63`** SPDT RF switch (`U7`, driven by `DIO2`),
  and Hirose **`U.FL-R-SMT-1`** 50 Ω receptacle (`J2`) for an external SMA
  bulkhead pigtail mounted on the exposed end of the card (FrameTastic style).
- **CO₂ + Temp/RH:** Sensirion **`STCC4`** (`U3`) + **`SHT40`** (`U4`) on the
  thermally isolated sensor island (below dual 1.0 mm horizontal board slots).
- **O₂ Sensor + Front-End:** EC Sense **`ES1-O2-25-01`** in a bottom-entry
  Harwin **`M50-3150542`** socket (`J1`), driven by TI **`TLV2333`** (`U5`,
  `−535 mV` bias, `20 kΩ` TIA, plus `C46` `100 nF` potentiostat loop stability
  capacitor across `O2_CE`–`O2_RE`).
- **Local Indication & Recovery:** Side-view common-anode RGB LED **`D2`**
  (`XL-3210RGBC-YG`) on `VBUS` driven open-drain from 5 V-tolerant `PB3–PB5`,
  and a dedicated **`PH3-BOOT0`** tactile switch **`SW1`** (`B3U-1000P`) with
  `R26` (`10 kΩ`) pull-down and `R25` (`1 kΩ`) pull-up.
- **PCB:** `26 × 30 mm` 4-layer, `0.80 mm` thick, **100% single-sided SMT on
  `F.Cu`** (hand-soldered straddle USB-C plug `P1` with paste layers omitted
  for clean reflow, plus plug-in `ES1-O2-25-01` O₂ cell). The piezo buzzer from
  `fwair-o2-co2` is omitted to give the 915 MHz LoRa RF stage and `U.FL`
  connector dedicated upper-left PCB area above the thermal-relief slots.

## Key Hardware Connections (`STM32U585CIU6` / `STM32U575CIU6`, `UFQFPN-48`)

| `U1` Pin(s) | Signal | Net | Function |
|---|---|---|---|
| `1, 9, 24, 36, 48` | `VBAT`, `VDDA`, `VDD` | `+3V3` | 3.3 V supply from 600 mA `AP2112K-3.3` (`U2`) |
| `8, 23, 35, 47, 49` | `VSSA`, `VSS`, EP | `GND` | Ground plane (`In1.Cu`) + 2×2 thermal vias |
| `22` | `VCAP` | `VCAP` | Internal 1.2 V LDO core regulator (`C2` `4.7 µF`) |
| `7` | `NRST` | `nRST` | Reset (`C22` `100 nF`, `TP5`) |
| `13` | `PA3` | `O2_ADC` | 14-bit O₂ ADC from `TLV2333` (`R17`/`C27` filter) |
| `14, 15, 16, 17` | `PA4..PA7` (`SPI1`) | `LORA_NSS/SCK/MISO/MOSI` | Semtech `SX1262` SPI bus |
| `18, 19, 20` | `PB0, PB1, PB2` | `LORA_BUSY/DIO1/NRESET` | `SX1262` status, IRQ, reset |
| `32, 33` | `PA11, PA12` | `USB_DM_CONN`, `USB_DP_CONN` | Crystal-less Full-Speed USB OTG (`HSI48` + CRS) |
| `34, 37` | `PA13, PA14` | `SWDIO`, `SWCLK` | SWD debug (`TP8`, `TP7`) |
| `39, 40, 41` | `PB3, PB4, PB5` (`FT`) | `GREEN`, `BLUE`, `RED` | 5 V-tolerant open-drain RGB LED sinks |
| `42, 43` | `PB6, PB7` (`I2C1`) | `CO2_SCL`, `CO2_SDA` | `STCC4` (`0x64`) + `SHT40` compensation bus |
| `44` | `PH3-BOOT0` | `BOOT0` | Dedicated hardware DFU switch `SW1` (`R26` 10 kΩ PD, `R25` 1 kΩ PU) |

## 915 MHz LoRa RF Front-End (`U6` `SX1262` + `U7` `PE4259` + `J2` `U.FL`)

- **Clocking:** `Y1` (`32 MHz`, `2016` 4-pin 1.8 V TCXO) powered by `SX1262`
  `DIO3` (`LORA_TCXO_VDD`, decoupled with `C35` `100 nF`) and AC-coupled into
  `XTA` through `C34` (`10 nF`).
- **DC-DC Buck:** `L1` (`15 µH` shielded 0603) between `DCC_SW` and `VREG`
  (`C36` `470 nF`) cuts +22 dBm TX current to ~118 mA; `U2` is upgraded to a
  600 mA `AP2112K-3.3` with `C30`/`C31` `10 µF` bulk decoupling.
- **TX Path (`+22 dBm`, 902–928 MHz):** `VR_PA` (`C37` 47 nF + `C38` 47 pF) →
  `L2` (`47 nH` RF choke) → `RFO_HP` → `L3` (`3.3 nH`) / `C39` (`5.6 pF`) →
  `L4` (`4.7 nH`) / `C40` (`3.3 pF`) → `C41` (`100 pF` DC block) → `U7.1` (`RF1`).
- **RX Path (differential lattice balun):** `U7.3` (`RF2`) → `C42` (`100 pF`) →
  `L5` (`12 nH`) / `C44` (`3.3 pF`) to `RFI_P` and `C43` (`3.3 pF`) / `L6`
  (`15 nH`) to `RFI_N`.
- **RF Switch & Antenna:** `U7` (`PE4259-63`, single-pin mode with `VDD = +3V3`,
  `CTRL = DIO2`: High = TX `RF1`, Low = RX `RF2`) → `C45` (`100 pF`) → `J2`
  Hirose `U.FL-R-SMT-1` → short IPEX-to-SMA bulkhead pigtail mounted in the
  exposed-end flange of [mechanical/card-fit.scad](mechanical/card-fit.scad).

> **RF Tuning Note:** Discrete 915 MHz matching values (`L3`, `L4`, `C39`, `C40`,
> `L5`, `L6`, `C43`, `C44`) are Semtech 915 MHz reference starting values and
> should be verified/trimmed on a VNA on the first prototype with the 0.8 mm
> 4-layer JLCPCB stackup (`JLC04081H-7628` or `3313`).

## Mechanical Enclosure (`mechanical/card-fit.scad`)

- `U1` (`0.60 mm`) and `U6` (`0.90 mm`) both fit easily under the flat lid
  (`1.45 mm` above `F.Cu`).
- Lid reliefs with generous FDM clearance:
  - `J1` (`2.20 mm`): `0.95 mm` pocket (`0.20 mm` clearance, `0.55 mm` roof).
  - `J2` mated `U.FL` (`~2.00 mm`): `0.80 mm` pocket (`0.25 mm` clearance,
    `0.70 mm` roof) + coax routing channel to the exposed end.
  - `SW1` (`1.60 mm`): `0.40 mm` pocket (`0.25 mm` clearance, `1.10 mm` roof) +
    `Ø2.2 mm` pinhole.
- Exposed-end `Ø6.5 mm` SMA female bulkhead flange at `X = 25.8 mm` (clear of
  `D2` RGB LED at `X = 15.0 mm` and `STCC4`/`SHT40` vents at `X = 5.0 mm`).

The SMA bracket extends 8.2 mm beyond the exposed edge, leaving 6 mm
behind the flange. Check the chosen bulkhead, nut, cable bend and strain
relief before printing. The fit model omits the cable and connector hardware.

Compile the fit model to OpenSCAD CSG:

```sh
openscad -o /tmp/o2-co2-lora-fit.csg fwair-o2-co2-lora/mechanical/card-fit.scad
```

## Firmware (`firmware/`)

Rust `no_std` Embassy crate (`airlog-lora`) targeting `STM32U585CIU6`
(`thumbv8m.main-none-eabihf`):

- Host unit tests (14-bit O₂ scaling, SX1262 915 MHz frequency register math,
  16-byte CRC-16 LoRa telemetry packet codec, S-expression parser, 2 MB Flash
  ring bounds):
  ```sh
  cd fwair-o2-co2-lora/firmware && cargo test
  ```
- Build from the firmware directory with a Rust toolchain that has the
  `thumbv8m.main-none-eabihf` target installed:
  ```sh
  cargo build --release --target thumbv8m.main-none-eabihf
  ```
  With nightly and `rust-src`, add `-Zbuild-std=core` to build the core library
  from source.
- USB S-expression commands: `(cal)`, `(cal air)`, `(cal 20.5)`, `(cal reset)`,
  `(lora)`, `(lora tx)`, `(lora freq 906.875)`, `(dfu)`.
- `(dfu)` requests a jump to STM32U5 System Memory (`0x0BF9_0000`) with `VTOR`
  updated and global interrupts enabled (`PRIMASK = 0`) for ROM USB DFU. Test enumeration on hardware.

The BOM leaves unverified supplier codes blank for the MCU and new RF
parts. Select and verify these before assembly. The pin check uses
[Semtech table 2-1](https://cdn.sparkfun.com/assets/6/b/5/1/4/SX1262_datasheet.pdf#page=12)
and [pSemi tables 4–5](https://www.psemi.com/pdf/datasheets/pe4259ds.pdf).

## Validation & Regeneration (`pcb/`)

```sh
cd fwair-o2-co2-lora/pcb
python3 build_pcb.py
python3 build_schematic.py
make check        # ERC, DRC (0 errors & 0 warnings), parity, BOM, 3D models, one-side check
make render       # build/top.png and build/bottom.png 3D renders
make fab          # Gerbers, drill, schematic PDF, BOM, POS, fabrication.zip
```
