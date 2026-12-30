# Framework O₂ and CO₂ Expansion Card (`fwair-o2-co2`)

Open [the KiCad 10 project](pcb/o2-co2-card.kicad_pro). This is an all-in-one,
single-PCB Framework Expansion Card (`30 × 32 mm` footprint, `9.55 mm` total
height — protruding `2.75 mm` below the card floor `Z = 0`) using an
`STM32C071KBU6` MCU, `Sensirion STCC4` + `SHT40` CO₂/temperature/RH sensors,
`EC Sense ES1-O2-25-01` O₂ cell (`TI TLV2333` analog front-end) in a
bottom-entry socket, plus a local side-view RGB LED and 4 kHz piezo buzzer.

- **PCB:** `26 × 30 mm` 4-layer, `0.80 mm` thick, 100% single-sided SMT on `F.Cu`
  (39 top-side SMT parts including `J1` and the `BOOT0` tactile switch `SW1`,
  plus hand-soldered USB-C straddle plug `P1` and plug-in `ES1-O2-25-01` O₂ cell).
- Counts exclude bare-copper test pads (`TP1–TP15`), mounting holes (`H1`,
  `H2`), and the copper net tie (`JP1`). The 39 SMT parts are 13 capacitors, 16
  resistors, the `BOOT0` tactile switch `SW1`, the RGB LED `D2`, the piezo
  buzzer `BZ1`, the bottom-entry O₂ socket `J1`, the ESD diode `D1`, the two
  sensors (`U3`, `U4`), the O₂ op-amp `U5`, the 3.3 V LDO `U2`, and the MCU
  `U1`. `R18` and `R20` form the 20 kΩ TIA feedback resistor from stocked 10 kΩ
  parts, and `R25` (`1 kΩ`, stocked `C11702`) limits `SW1` pull-up current on
  `PA14/SWCLK/BOOT0`.

## Local indication

The card warns on its own, so it still shows a high CO₂ level while the
laptop sleeps.

| Ref | Part | Net | Function |
|---|---|---|---|
| `D2` | XINGLIGHT `XL-3210RGBC-YG` (`C965884`) side-view RGB LED, 3.2 × 1.5 × 1.0 mm, common anode | `VBUS`, `LED_R`, `LED_G`, `LED_B` | Green below 1000 ppm, amber from 1000 ppm, red at the 1500 ppm limit (held red while alarm is latched). Dim blue means no reading yet. |
| `R21` | 470 Ω 1% 0402 (`C25117`) | `RED` | Red LED series resistor, about 6 mA |
| `R22`, `R23` | 330 Ω 1% 0402 (`C25104`) | `GREEN`, `BLUE` | Green and blue LED series resistors, about 5–6 mA each |
| `BZ1` | XHXDZ `SMD9018` (`C49246958`) piezo, 9.0 × 9.0 × 1.8 mm | `PIEZO` | 4 kHz beep, 200 ms on and 800 ms off, while the alarm is latched |
| `R24` | 330 Ω 1% 0402 (`C25104`) | `TONE` | Buzzer series resistor, limits pin edge current to ~10 mA |

The LED common anode (`D2` pin 4) sits on `VBUS` (5 V), not on the 3.3 V rail.
Green and blue have a forward voltage of 2.7–3.3 V at 20 mA, so a 3.3 V rail
would leave little or no headroom for the series resistors. Because `PB3`,
`PB4`, and `PB5` are 5 V-tolerant on STM32C071, the firmware drives them in
**open-drain** mode: pulling low lights a colour, and high-Z turns it completely off with no red-LED ghosting
or `VBUS` → `+3V3` back-feeding.

`D2` sits at the far edge of the board, opposite the USB-C plug, with its lens
0.2 mm inside the edge. It emits parallel to the board, so the light leaves
through the open end of the card and is visible from the side of the laptop.

The alarm latches at 1500 ppm after three consecutive readings and clears at
1300 ppm so it does not chatter at the threshold. `airlog::colour`,
`airlog::led_colour`, `airlog::beep`, and `airlog::Alarm` hold this logic and
are covered by host unit tests.

## Enclosure fit (`mechanical/card-fit.scad`)

The stock Framework Expansion Card lid leaves `1.45 mm` above the `0.80 mm`
PCB (`Z = 3.85..5.30 mm`). Three top-side parts exceed `1.45 mm` and have
dedicated reliefs in [mechanical/card-fit.scad](mechanical/card-fit.scad):

- `J1` (`2.20 mm`, top `Z = 6.05 mm`): `0.80 mm` lid relief pocket (`0.70 mm` roof remaining, `0.05 mm` vertical clearance).
- `BZ1` (`1.80 mm`, top `Z = 5.65 mm`): `0.50 mm` lid relief pocket (`1.00 mm` roof remaining) plus a `Ø3.0 mm` sound port above the transducer center.
- `SW1` (`1.60 mm`, top `Z = 5.45 mm`): `0.30 mm` lid relief pocket (`1.20 mm` roof remaining, `0.15 mm` vertical clearance) plus a `Ø2.2 mm` pinhole for pressing `BOOT0` with a paperclip while plugging into USB-C.
- `ES1-O2-25-01` protrudes `2.75 mm` (`2.85 mm` max) below `Z = 0` inside the bottom shroud — confirm your laptop slot's desk gap (`>= 2.9 mm`) before ordering.

`D2` (`1.00 mm`, `1.25 mm` max) fits under the flat lid with at least `0.20 mm`
clearance and shines out of the open end, so the lid needs no light window.

Validate and export printable STLs into the git-ignored `mechanical/stl/`
directory from the repository root:

```sh
openscad -o /tmp/o2-co2-card-fit.csg fwair-o2-co2/mechanical/card-fit.scad
mkdir -p fwair-o2-co2/mechanical/stl
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-base.stl \
    -D 'print_part="base"' fwair-o2-co2/mechanical/card-fit.scad
openscad -o fwair-o2-co2/mechanical/stl/o2-co2-lid.stl \
    -D 'print_part="lid"' fwair-o2-co2/mechanical/card-fit.scad
```

## O₂ cell (`ES1-O2-25-01`)

Checked against the
[EC Sense datasheet V1.4](../ES1-O2-25_-01+Oxygen+Gas+Sensor_Datasheet_V1.4_20250206.pdf):

| Datasheet | This card |
|---|---|
| Pins `C`, `S`, `R`, 2.54 mm pitch | `J1` pads 1, 5, 9: `O2_CE`, `O2_WE_CELL`, `O2_RE` |
| Bias −400 to −600 mV | `WE` − `RE` = 1.650 − 2.185 = −535 mV |
| Load resistor 100 Ω | `R16` |
| −40 to −55 µA in air | `O2_TIA` = 1.65 V − I × 20 kΩ, about 0.55–0.85 V in air |
| 0–25% vol., 0.23 ± 0.04 nA/ppm | 25% gives at most 67.5 µA, 0.30 V; the highest-sensitivity cells reach the bottom rail near 30% |

- The datasheet gives no reference circuit. The bias sign follows the usual
  `WE` relative to `RE` convention and agrees with its negative (reduction)
  current in air.
- The reading depends on temperature: in the datasheet curve, 20.7% at 20 °C
  becomes about 21.8% at 40 °C and 19.0% at 0 °C. `airlog::oxygen` corrects
  this to 25 °C with the temperature from the `STCC4`/`SHT40` pair.
- The O₂ percentage uses the nominal 0.23 nA/ppm. A cell can differ by about
  ±17%, so [calibrate](#oxygen-calibration) each one.
- Allow 15 minutes of warm-up. Never clean the cell with alcohol, acetone, or
  other strong solvents. Store spares at 4–6 °C; storage life is 12 months.

![EC Sense ES1-O2-25-01 bare O2 sensor](images/es1-o2-25-01.png)
![EC Sense ES1-O2-25-01 side and pin view](images/es1-o2-25-01-pins.png)

## Firmware connections

Use the standard `STM32C071KBU6` in UFQFPN32 (`C42116634`). See the
[ST datasheet (DS14693)](https://www.st.com/resource/en/datasheet/stm32c071kb.pdf),
especially Figure 7, alternate function tables, and USB electrical characteristics.

| `U1` pads | Pin | Function |
|---|---|---|
| 4, 5, 33 | `VDD/VDDA`, `VSS/VSSA`, exposed pad | Shared 3.3 V digital/analog supply and ground (`C8` 100 nF, `C1` 4.7 µF) |
| 6 | `PF2 / NRST` | `TP5` (`RST`) with `C22` (100 nF) |
| 7 | `PA0 / ADC_IN0` | `O2_ADC` from the `TLV2333` O₂ front end |
| 13 | `PA6 / TIM3_CH1` | Buzzer `TONE`, 4 kHz square wave through `R24` |
| 22, 23 | `PA11` D−, `PA12` D+ | Full-speed USB, internal pull-up and termination |
| 24, 25 | `PA13` SWDIO, `PA14` SWCLK / BOOT0 | `TP8` (`DIO`) and `TP7` (`CLK`), plus `BOOT0` switch `SW1` (`B3U-1000P`) via `R25` (`1 kΩ`) to `+3V3` |
| 27, 28, 29 | `PB3`, `PB4`, `PB5` | `GREEN`, `BLUE`, `RED` LED open-drain sinks |
| 30, 31 | `PB6` I²C1 SCL, `PB7` SDA | `STCC4` at `0x64` (`TP10`/`TP9`), with `SHT40` on its compensation bus |

### Test points

All 15 pads are 1.0 mm bare copper on `B.Cu`, labelled on `B.Silkscreen`, and
stay reachable with the O₂ cell plugged in (card base removed).

| Pad | Label | Net | Use |
|---|---|---|---|
| `TP1` | `3V3` | `+3V3` | LDO output, SWD reference |
| `TP2` | `GND` | `GND` | SWD and supply ground |
| `TP3` | `VBUS` | `VBUS` | 5 V input |
| `TP4` | `SVCC` | `SENSOR_VCC` | Sensor supply after `JP1` |
| `TP5` | `RST` | `nRST` | Reset |
| `TP7`, `TP8` | `CLK`, `DIO` | `SWCLK`, `SWDIO` | SWD |
| `TP9`, `TP10` | `SDA`, `SCL` | `CO2_SDA`, `CO2_SCL` | `STCC4` I²C bus |
| `TP6` | `TIA` | `O2_TIA` | O₂ amplifier output, before the `R17`/`C27` filter |
| `TP11` | `ADC` | `O2_ADC` | Filtered O₂ signal at the MCU pin |
| `TP12` | `BIAS` | `O2_VBIAS` | Amplifier reference (`WE` potential), 1.65 V nominal |
| `TP13` | `VRE` | `O2_VRE` | Reference-electrode setpoint, 2.19 V nominal |
| `TP14` | `CE` | `O2_CE` | Counter-electrode drive; near a rail means the loop is not regulating |
| `TP15` | `GND` | `GND` | Local ground for the O₂ measurements |

`O2_RE`, `O2_WE` and `O2_WE_CELL` have no pads on purpose: they are
high-impedance or summing nodes, where a pad and a probe would add noise and
disturb the cell. The USB data pair has none either, to avoid stubs.

Program via SWD using `B.Cu` test pads (all labeled on `B.Silkscreen`): `3V3`
(`TP1`), `GND` (`TP2`), `RST` (`TP5`), `CLK` (`TP7`), and `DIO` (`TP8`).
`JP1` (`SENSOR_PWR`) sits in the open center gap to the right of `BZ1`, so it
can be cut to isolate `SENSOR_VCC` even after `BZ1` is soldered.

## Production BOM and fabrication notes

- **JLCPCB order options:**

  | Option | Choose | Why |
  |---|---|---|
  | Layers | 4 | |
  | PCB thickness | **0.8 mm** | `P1` clamps a 0.80 mm board (YWF drawing `P-TCM-007`, sheet 2); the case and pin lengths assume it too |
  | Copper | 1 oz outer, 0.5 oz inner | JLCPCB default |
  | Impedance control | No | USB is full speed over a few millimetres |
  | Surface finish | ENIG | Flat pads for `U1`, `U3`, and `U4` |
  | Via covering | Resin filled and copper capped | Four vias in U1 pad 33 and one at C1 pad 1 can wick solder |
  | Minimum via | 0.2 mm hole, 0.45 mm diameter | Avoids the small-via surcharge |

- **Order remark for JLCPCB:** "J1 has non-plated 0.65 mm and 0.70 mm holes
  0.223 mm apart, as the connector needs. Please drill as drawn and keep them
  non-plated. Please confirm the production file before making the boards."
  Wait for confirmation that the 0.45 mm pad-hole spacing rule excludes these
  unplated holes. The
  connector makers' own layouts leave less (Harwin 0.193 mm, GCT 0.173 mm).
- **Production rules:** `pcb/o2-co2-card.kicad_dru` holds
  [JLCPCB's published limits](https://jlcpcb.com/capabilities/pcb-capabilities),
  with the J1 exception above. Run `make check` before export.
- **Assembly files:** Use the BOM and positions in `pcb/build/fab/assembly/`
  for 39 SMT parts. The full purchasing BOM also includes hand-soldered P1.
- **Placement check:** if JLCPCB assembles the board, check the rotation and
  pin 1 of every IC, `D2`, `SW1`, and `J1` in their preview. KiCad and JLCPCB
  do not always share the same zero angle.
- **Assembly rules:** Use **no-clean solder paste only** and **do not wash or
  ultrasonically clean** populated boards (`STCC4`, `SHT40`, and `BZ1` are all
  non-washable).
- **Hand-soldered / plug-in parts:**
  - `P1` (`PTCMW-H16B-023`, `C54829850`): straddle-mount USB-C plug with pads
    on both `F.Cu` and `B.Cu` — solder post-reflow if ordering single-sided SMT.
  - `ES1-O2-25-01`: trim the sensor's `3.5 mm` pins to `2.5 mm`
    (`2.4–2.8 mm`), remove any burr, and plug
    straight upward from `B.Cu` into `J1` (`M50-3150542`, `C6293298`) after
    reflow; never solder directly to the sensor pins.
- **LCSC BOM (`pcb/build/o2-co2-card-bom.csv`):** Every placed SMT part carries
  an LCSC part number and is JLC local stock or on hand from `SO2612206381`
  (`U1` `C42116634`, `U2` `C156285`, `U3` `C49191471`, `U4` `C2848306`, `U5`
  `C527573`, `D1` `C2844720`, `D2` `C965884`, `BZ1` `C49246958`, `SW1`
  `C231329`, `J1` `C6293298`, `P1` `C54829850`, plus 0402/0603 passives).

## Firmware

`firmware/` is a Rust `no_std` crate. `src/lib.rs` holds the alarm, colour,
O₂ and temperature conversion, O₂ calibration, USB protocol, CRC, record, and
flash-log sequence logic and runs on the host:

```sh
cd fwair-o2-co2/firmware
cargo test
```

`src/main.rs` is the Embassy application:
- Enables `HSI48` with USB SOF Clock Recovery System (`CRS`) for crystal-less
  Full-Speed USB while keeping `12 MHz` SYSCLK (`HSI/4`) to reduce self-heating.
- Drives `D2` RGB LEDs in open-drain mode (100 Hz PWM) and `BZ1` at 4 kHz on
  `TIM3_CH1` (`TIM2` is the Embassy time driver).
- Polls `STCC4` over I²C1 with a 50 ms power-on delay and automatic
  `START_CONTINUOUS` recovery after 5 consecutive missed reads.
- Averages 16 hardware-calibrated ADC samples per O₂ reading.
- Streams one [S-expression](#usb-protocol) per second over USB CDC. A 20 ms TX
  timeout and a dedicated RX task keep a sleeping or non-reading host from
  stalling the local alarm or flash log.
- Logs one 16-byte CRC-protected record per minute into the top 32 kB of flash
  (`0x08018000..0x08020000`), skipping any slot left dirty by power loss.
- Keeps the O₂ calibration in the two flash pages below the log
  (`0x08017000..0x08018000`), so it survives power loss, even during a save.
  A mass erase clears it.

Build the firmware for the MCU with a Rust toolchain that has `rust-src`:

```sh
cd fwair-o2-co2/firmware
cargo build --release --target thumbv6m-none-eabi -Zbuild-std=core
```

### Flashing the STM32C071

1. **USB DFU (first flash, `(dfu)` command, or physical `BOOT0` button `SW1`):**
   - A factory-fresh `STM32C071` has empty flash, so plugging it into USB-C
     automatically starts its crystal-less ROM USB DFU bootloader (AN2606) on
     `PA11`/`PA12`.
   - Once `airlog` is running, send `(dfu)` over the USB serial port to reply
     `(bootloader (status entering))`, perform a clean system reset, and jump
     into the ROM USB DFU bootloader (`0x1FFF_0000`) before peripheral init.
   - To enable the physical `BOOT0` button (`SW1`, accessible through the lid
     pinhole) as a hardware fallback, clear option bit `nBOOT_SEL = 0` in
     `FLASH_OPTR` once (via `STM32CubeProgrammer` or `probe-rs`); afterwards,
     holding `SW1` while plugging into USB-C forces ROM USB DFU even if
     application firmware is broken.
   - Flash the `.bin` image with `dfu-util` or `STM32CubeProgrammer`:
     ```sh
     dfu-util -a 0 -s 0x08000000:leave -D airlog.bin
     ```
2. **SWD (unbricking / recovery — always works):** Connect an SWD probe
   (ST-Link V2/V3, DAPLink, J-Link, or Picoprobe) to the 5 labeled `B.Cu` test
   pads (`TP1` `3V3`, `TP2` `GND`, `TP5` `RST`, `TP7` `CLK`, `TP8` `DIO`) with
   pogo pins or temporary jumper wires, then flash with `probe-rs` or
   `STM32CubeProgrammer`:
   ```sh
   probe-rs download --chip STM32C071KBUx target/thumbv6m-none-eabi/release/airlog
   probe-rs reset --chip STM32C071KBUx
   ```

Nothing here has run on hardware yet.

### USB protocol

The card's USB serial port uses S-expressions in both directions, one per line.
The card ends its lines with `\r\n` and accepts `\r` or `\n`. It sends a reading
every second:

```lisp
(reading (ms 61000) (co2-ppm 612) (o2-adc 853) (temp-c 25.00) (o2-percent 20.92))
```

| Field | Meaning |
|---|---|
| `ms` | Time since power-up |
| `co2-ppm` | CO₂ |
| `o2-adc` | Raw 12-bit O₂ signal, never adjusted |
| `temp-c` | Temperature in °C |
| `o2-percent` | O₂ in % vol., corrected for temperature and calibration |

Look fields up by name. A value that is not known is left out: `co2-ppm`,
`temp-c` and `o2-percent` when the CO₂ sensor does not answer, and `o2-percent`
when the O₂ amplifier is saturated.

Commands are at most 32 characters long:

| Command | Effect |
|---|---|
| `(cal air)` | Calibrate to fresh air (20.9%) |
| `(cal 20.5)` | Calibrate to a known gas, 10–25% O₂ |
| `(cal)` | Show the stored gain |
| `(cal reset)` | Go back to the nominal 0.23 nA/ppm (gain 1.0000) |
| `(dfu)` | Reboot into the STM32 USB DFU bootloader |

Replies come between readings:

| Reply | Meaning |
|---|---|
| `(bootloader (status entering))` | Entering STM32 ROM USB DFU mode |
| `(calibration (gain 1.0432))` | The gain now in use |
| `(calibration (status started))` | Calibration started, takes 30 to 60 seconds |
| `(calibration (status running))` | Answer to `(cal)` during a calibration |
| `(calibration (error warming-up))` | Powered for less than 15 minutes |
| `(calibration (error no-reading))` | Too few valid readings |
| `(calibration (error not-steady))` | Readings moved by more than 0.5% O₂ |
| `(calibration (error out-of-range))` | The gain would be outside 0.7–1.6 |
| `(calibration (error flash-write))` | The gain could not be saved |
| `(calibration (error bad-command))` | Malformed `(cal ...)` |

After an error the card keeps its old gain. Any other input is ignored without
a reply, so that echoed output and modem probes are harmless.

### Oxygen calibration

1. Power the card for at least 15 minutes in fresh air, away from drafts.
2. Send `(cal air)` and leave the card alone for 30 seconds.
3. Wait for `(calibration (gain ...))`. The gain is saved and used at once.

This is a one-point span calibration: it is most accurate near the calibration
gas and does not correct a zero offset. The flash log keeps the raw O₂ signal.
Repeat it now and then, since the cell drifts by up to 5% a year.

## Validation and fabrication outputs

Generated outputs go to `pcb/build/` (git-ignored) and can be regenerated with
KiCad 10 and Python:

```sh
cd fwair-o2-co2/pcb
make check        # strict ERC, DRC (0 errors & 0 warnings), parity, BOM, 3D models, one-side check
make render       # build/top.png and build/bottom.png 3D renders
make fab          # Gerbers, Excellon drills + maps + report, schematic PDF, BOM, POS, and fabrication.zip
```

The routed PCB is the design source. After PCB connectivity edits, regenerate
the schematic and symbol library with KiCad 10 `pcbnew`, then re-run `make check`:

```sh
python3 build_schematic.py
```

Symbols use passive pins, so ERC cannot independently verify MCU pin functions.
The installed KiCad library lacks an exact UFQFPN32 3D model, so `U1` renders
with the stock 5 × 5 mm QFN32 (`EP3.45`) model while the copper footprint uses
the 3.5 mm UFQFPN pad. Local footprints in `pcb/o2-co2.pretty` and VRML models
in `pcb/o2-co2.3dshapes` cover `BZ1`, `J1`, `P1`, `D1`, `U3`, and `U4`.
`D2` uses a local footprint, drawn from the datasheet land pattern, with the
stock KiCad `LED_XINGLIGHT_1204_3210Metric_SideView` model.

## Pre-production bench checks

Before ordering volume boards or fitting a live O₂ cell:
1. Check the `ES1-O2-25-01` pin-row offset from the body edge (`1.75 mm`,
   scaled from the drawing, not dimensioned) and the tab fit on a real cell,
   and verify laptop underside desk gap (`>= 2.9 mm`).
2. Bring up a prototype via USB DFU (blank chip) or SWD, flash `airlog`, clear
   `nBOOT_SEL = 0` to enable `SW1` (`BOOT0`), and verify `(dfu)` USB DFU entry,
   `SW1` pinhole actuation, USB CDC enumeration, and host sleep/resume
   (including alarm continuity while suspended).
3. Verify the 4 kHz buzzer SPL through the `Ø3.0 mm` lid sound port and `D2`
   visibility through the open end of the card.
4. Measure O₂ ADC noise during USB traffic, CO₂ heater pulses, and buzzer beeps
   (because `ADC1` shares `+3V3` and the buzzer returns to the same ground plane).
5. Verify CO₂ temperature/RH compensation and O₂ span calibration.

## Additional documentation

- [O₂ sensor options survey](o2-sensor-options.md): comparison of retail,
  OEM, MEMS, and optical O₂ sensor options with manufacturer/distributor links.
- [External references consulted](references.md): datasheets, mechanical
  drawings, APIs, and rejected candidates checked during the design.
