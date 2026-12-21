# Prototype 1: RP2354A + 21VOC

## Objective

Bring up the 21VOC sensor on an RP2354A, validate the provisional UART framing,
and expose readings through USB CDC. This is a bench prototype before fitting
the design to the Framework card envelope.

## Firmware status

The [firmware project](../firmware/21voc-rp2354a/README.md) is a Rust
(edition 2024) Embassy firmware that implements a UART receiver at 9600 8N1,
searches for `0x2C`, validates the 12-byte additive checksum, decodes the five
16-bit fields, and emits JSON lines over USB CDC. It uses `memory.x` with
2 MiB flash; `memory.x` also places the `embassy-rp` image definition after
the vector table in the first 4 KiB of flash, where the RP2354A boot ROM finds
it, so no external boot loader is needed. Parser unit tests run on the host.

The bench board parts and current JLCPCB stock are listed in the
[BOM](bom.md).

## Bench wiring

| RP2354A | 21VOC | Notes |
| --- | --- | --- |
| GPIO1 / UART0 RX | TXD | Sensor-to-MCU data |
| GPIO0 / UART0 TX | RXD | MCU-to-sensor; no commands are currently sent |
| GND | GND | Common ground |
| 3.3 V current-limited bench supply | VCC | Manual specifies 3.3 V and <40 mW |

The manual gives an 18 × 15 × 3 mm module envelope and less than 40 mW power,
but no startup-current profile. Measure startup and steady-state current before
powering the sensor from the Framework card. The module has two pin styles:
left-edge through-hole pins at 2.0 mm pitch (VCC, TXD, RXD, GND) and top/bottom
edge pads at 2.54 mm pitch. Use short wires from either pin style for the first
prototype.

## Bring-up sequence

1. Build and flash the firmware on an RP2354A board with a USB bootloader path.
2. Verify USB CDC enumeration and open its serial stream on the host.
3. Power the sensor from the bench supply, then connect common ground and UART.
4. Capture raw UART bytes independently and compare several frames with the
   parser’s output and the manual.
5. Confirm checksum behavior, field scaling, signed temperature, update rate,
   and immediate output stability before treating readings as valid. The
   manual says no preheat is required.
6. Log sensor current and MCU/sensor temperature while USB remains connected.

## Design gate for a Framework card

The manual establishes the nominal sensor envelope, 3.3 V supply, power
ceiling, and both pin pitches. A production-intent layout still needs a
physical check of pad access and sensor-face orientation, measured startup
current, the full UART protocol, and a printed fit/airflow check in Framework’s
reference card body.
