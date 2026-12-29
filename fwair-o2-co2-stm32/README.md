# Framework O₂ and CO₂ card with STM32C071

Open [the KiCad 10 project](pcb/o2-co2-card.kicad_pro). This is a prototype
derived from [the RP2354A design](../fwair-o2-co2/README.md). It keeps the
26 × 30 mm four-layer, 0.8 mm board, sensor positions, thermal slots, USB
plug, ESD protection, 3.3 V regulator and bottom-entry O₂ socket.

| Physical parts | RP2354A | STM32C071 |
|---|---:|---:|
| Top-side SMT including J1 | 58 | 37 |
| Hand-soldered USB plug P1 | 1 | 1 |
| Plug-in ES1-O2-25-01 | 1 | 1 |

Counts exclude test pads, holes and the copper net tie JP1. The 37 SMT parts
are 13 capacitors, 15 resistors, the RGB LED, the piezo buzzer, the USB
socket J1, the ESD diode D1, the two sensors, the O₂ amplifier and the MCU.
R18 and R20 still form the 20 kΩ feedback resistor from stocked 10 kΩ parts.

## Local indication

The card warns on its own, so it still shows a high CO₂ level while the
laptop sleeps.

| Ref | Part | Net | Function |
|---|---|---|---|
| `D2` | Würth `150141M173100` RGB LED, 3.2 × 2.8 mm PLCC4, common anode | `VBUS`, `LED_R`, `LED_G`, `LED_B` | Green below 1000 ppm, amber from 1000 ppm, red at the 1500 ppm limit. Dim blue means no reading yet. |
| `R21` | 470 Ω 0402 | `RED` | Red LED series resistor, about 6 mA |
| `R22`, `R23` | 330 Ω 0402 | `GREEN`, `BLUE` | Green and blue LED series resistors, about 5 mA each |
| `BZ1` | Same Sky (CUI) `CPT-7502-65-SMT-TR` piezo, 7.5 × 7.5 × 2.0 mm | `PIEZO` | 6 kHz beep, 200 ms on and 800 ms off, while the alarm is latched |
| `R24` | 330 Ω 0402 | `TONE` | Buzzer series resistor, also limits the pin current |

The LED anodes sit on `VBUS` (5 V), not on the 3.3 V rail. Green and blue need
3.2 V typical and 3.6 V maximum forward voltage, so a 3.3 V rail would leave
them dark or nearly dark; on 5 V the two resistors set about 5 mA. The MCU pins
sink the current, so a low pin lights a colour.

The alarm latches at 1500 ppm after three readings and clears at 1300 ppm, so
it does not chatter at the threshold. `airlog::colour` and `airlog::beep`
hold this logic and are covered by host tests.

`BZ1` needs a **0.55 mm pocket in the case lid** and a sound hole above it,
because the gap above the PCB in the current case is 1.45 mm and the buzzer is
2.0 mm tall. `BZ1` sits 0.2 mm from the `SENSOR_PWR` net tie `JP1`, so cut
`JP1` before fitting the buzzer if the sensor supply must be isolated.

## Firmware connections

Use the standard STM32C071KBU6 in UFQFPN32. See the
[ST datasheet](https://www.st.com/resource/en/datasheet/stm32c071kb.pdf),
especially Figure 7, the alternate function tables and USB electrical characteristics.

| U1 pads | Pin | Function |
|---|---|---|
| 4, 5, 33 | VDD/VDDA, VSS/VSSA, exposed pad | Shared 3.3 V digital and analog supply, ground. C8 and C1 provide 100 nF and 4.7 µF. |
| 6 | PF2 / NRST | On TP5 with C22 |
| 7 | PA0 / ADC_IN0 | From the TLV2333 O₂ circuit |
| 13 | PA6 / TIM3_CH1 | Buzzer `TONE`, 6 kHz square wave |
| 22, 23 | PA11 D−, PA12 D+ | USB, internal termination |
| 24, 25 | PA13 SWDIO, PA14 SWCLK | TP8 and TP7 |
| 27, 28, 29 | PB3, PB4, PB5 | `RED`, `GREEN`, `BLUE` LED sinks |
| 30, 31 | PB6 I²C1 SCL, PB7 SDA | STCC4 at 0x64, with SHT40 on its compensation bus |

Program via SWD using TP1 for voltage reference and TP2 for ground. Leave
PA14 available for debug. The RP boot pad TP6 is gone. Port firmware to
STM32, enable USB device clock recovery from SOF and calibrate the ADC.
The original firmware cannot be flashed directly.

## Firmware

`firmware/` is a Rust `no_std` crate. `src/lib.rs` holds the alarm, colour,
CRC, record and sequence logic and runs on the host:

```sh
cargo test
```

`src/main.rs` is the embassy application: STCC4 over I²C, O₂ on the ADC, the
RGB LED, the buzzer, a 60 s flash log in the top 32 kB and a CSV line over
USB CDC. Build it for the chip with:

```sh
cargo build --release --target thumbv6m-none-eabi -Zbuild-std=core
```

`-Zbuild-std=core` is needed because this machine has no prebuilt
`thumbv6m-none-eabi` core library. The embassy time driver uses TIM2 so TIM3
is free for the buzzer. Nothing here has run on hardware yet.

## Validation

Run `make check render` in `pcb/` with KiCad 10 and Python. Outputs go to
`build/`. The routed PCB is the design source. After PCB connectivity edits,
run `python3 build_schematic.py` with KiCad 10 pcbnew, then repeat checks.
This regenerates the schematic and symbol library. Symbols use passive pins,
so ERC cannot independently verify MCU pin functions.

The installed KiCad library lacks the exact UFQFPN32 model. The render uses
a stock 5 × 5 mm QFN32 with a 3.45 mm exposed pad for visualization. The
copper footprint uses the 3.5 mm UFQFPN pad. The buzzer and the LED use local
footprints in `pcb/o2-co2.pretty` and local VRML models in
`pcb/o2-co2.3dshapes`, because the stock library has no matching part.
Verify the ordered package, assembly height and laptop underside clearance
before ordering.

Bench checks still needed include SWD programming, USB enumeration and
resume, the 6 kHz buzzer level inside the case, LED brightness, CO₂
compensation and O₂ calibration. Confirm the original sensor bias polarity
and R16 placement with EC Sense before fitting the cell. Measure O₂ noise
during USB and CO₂ activity, and during a beep, because the ADC shares the
MCU rail and the buzzer current returns through the same ground.
