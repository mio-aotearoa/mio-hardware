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
2 MiB flash and the RP2354A image definition for the stacked flash, so no
external boot loader is needed. Parser unit tests run on the host.

The bench board parts and current JLCPCB stock are listed in the
[BOM](bom.md).

## Bench wiring

| RP2354A | 21VOC | Notes |
| --- | --- | --- |
| GPIO1 / UART0 RX | TX | Sensor-to-MCU data |
| GPIO0 / UART0 TX | RX | MCU-to-sensor; no commands are currently sent |
| GND | GND | Common ground |
| 3.3 V bench supply | 3V3 | Confirm sensor supply range/current before connecting |

Start with a current-limited 3.3 V bench supply after checking the sensor label
and manual. Record startup and steady-state current. Do not power the sensor
from the Framework card until its consumption and the slot’s available budget
are known.

## Bring-up sequence

1. Build and flash the firmware on an RP2354A board with a USB bootloader path.
2. Verify USB CDC enumeration and open its serial stream on the host.
3. Power the sensor from the bench supply, then connect common ground and UART.
4. Capture raw UART bytes independently and compare several frames with the
   parser’s output and the manual.
5. Confirm checksum behavior, field scaling, signed temperature, update rate,
   and sensor warm-up behavior before treating readings as valid.
6. Log sensor current and MCU/sensor temperature while USB remains connected.

## Design gate for a Framework card

Do not begin a production-intent layout until the sensor module dimensions,
keep-out, inlet/outlet requirements, power limits, and full UART protocol are
confirmed. Then fit the sensor and a prototype PCB into Framework’s reference
card body and evaluate airflow and heat bias.
