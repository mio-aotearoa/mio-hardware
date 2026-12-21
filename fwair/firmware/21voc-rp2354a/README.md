# RP2354A 21VOC firmware prototype

This firmware reads 21VOC UART frames and publishes checksum-valid readings as
one JSON object per line over USB CDC. Each record includes cumulative frame,
checksum, UART, and USB write error counters. Measurements remain in integer
source units: TVOC and HCHO in µg/m³, eCO₂ in ppm, and temperature and humidity
in tenths of their respective units.

The parser is a direct Rust port of the earlier C scaffold: it waits for header
`0x2C`, checks the additive checksum, decodes the five big-endian 16-bit fields,
and resynchronizes on the next `0x2C` after a bad frame. Host-side unit tests
for the parser are in `src/parser.rs`.

## Build

Install a Rust toolchain with the `thumbv8m.main-none-eabihf` target:

```sh
rustup target add thumbv8m.main-none-eabihf
cd firmware/21voc-rp2354a
cargo build --release
```

The build uses `embassy-rp` 0.10 for the RP2350-family peripherals, `embassy-usb`
0.6 for the CDC ACM class, and `cortex-m-rt` for the RP2354A image. The two
embassy crates must stay version-matched (`embassy-usb` 0.6 uses
`embassy-usb-driver` 0.2, as required by `embassy-rp` 0.10). `memory.x` gives
the RP2354A 2 MiB of flash and 512 KiB of RAM, and places the `embassy-rp`
image definition in `.start_block` right after the vector table in the first
4 KiB of flash, where the RP2354A boot ROM finds it. No external boot loader
is needed.

The output is the ELF file:

```
target/thumbv8m.main-none-eabihf/release/fwair-21voc
```

To flash through USB boot mode, convert it to UF2 with `picotool` or
`elf2uf2-rs`, or flash the ELF with a debug probe.

Run the parser tests on the host without target hardware:

```sh
rustc --edition 2024 --test src/parser.rs -o /tmp/fwair-parser-test && /tmp/fwair-parser-test
```

## Provisional frame interpretation

The provisional parser uses 9600 baud, 8 data bits, no parity, one stop bit;
header `0x2C`; five big-endian 16-bit values in bytes 1–10; and a
two’s-complement additive checksum in byte 11 such that all 12 bytes sum to
zero modulo 256. This framing and checksum come from community examples; the
Ai-Thinker manual gives module specifications and pinout but no UART protocol.
Confirm framing, fields, and checksum against real sensor captures before
relying on measurements.

## USB and UART behavior

The firmware uses UART0 with DMA (GPIO0 TX to sensor RX, GPIO1 RX from sensor
TX) and a CDC ACM bulk interface with a placeholder VID/PID (`0x1209:0x0001`).
It prints a JSON line only while the USB host has the port open (DTR set).
Each line is split into CDC packets of at most 64 bytes. A record has this
shape:

```json
{"sequence":1,"valid_frames":1,"checksum_errors":0,"uart_errors":0,"usb_write_errors":0,"tvoc_ug_m3":123,"hcho_ug_m3":45,"eco2_ppm":600,"temperature_c_x10":235,"humidity_percent_x10":512}
```

## UART pins

| RP2354A GPIO | Connection |
| --- | --- |
| GPIO0 / UART0 TX | Sensor RX (RXD) |
| GPIO1 / UART0 RX | Sensor TX (TXD) |
| GND | Sensor GND |
| 3.3 V (through R9 link) | Sensor VCC |

On the card, solder four wires from the module castellations to J3. The
[soldering views](../../pcb/placement-plan.md#21voc-soldering-views) identify
the contacts in either module orientation.

The module manual specifies 3.3 V and less than 40 mW, equivalent to under
12.2 mA at 3.3 V; it does not provide a startup-current profile. Keep sensor
power on the current-limited bench supply until startup current is measured,
and keep UART ground common.
