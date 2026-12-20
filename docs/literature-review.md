# Literature review: 21VOC Framework Expansion Card

**Reviewed:** 2026-12-19  
**Scope:** Feasibility of integrating Ai-Thinker’s 21VOC air-quality module into a Framework Laptop Expansion Card, comparing RP2354A and SAMD21 as the card controller.

## Summary

The 21VOC module is presented as a UART sensor for TVOC, formaldehyde (CH₂O), eCO₂, temperature, and relative humidity. The linked Ai-Thinker Hackaday project connects it at 3.3 V and uses separate UART RX/TX lines. Its example firmware describes a 12-byte record beginning with `0x2C`. This is enough to establish a plausible electrical interface, but not enough to implement a reliable parser: baud rate, remaining framing details, checksum, and update interval need to be confirmed from the module manual or a captured sensor stream.

Framework’s current USB-C Expansion Card listing gives overall dimensions of 38 × 7 × 30 mm. Framework’s reference OpenSCAD model specifies a 30 × 32 × 6.8 mm card body and a typical 26 × 30 × 0.8 mm PCB. The card should therefore appear to the laptop as a USB device, with the sensor and MCU sharing the card’s available power. Mechanical fit, sensor airflow, and thermal influence from the MCU remain feasibility risks; neither source establishes that the 21VOC sensor fits inside the card body.

Both proposed MCUs can read a UART sensor and provide USB full-speed device connectivity. **RP2354A is the stronger first prototype candidate** because it includes 2 MB stacked flash, 520 KB SRAM, two UARTs, and ample headroom for USB CDC and future features. **SAMD21 is a credible lower-complexity comparison** for a small USB CDC bridge, although its memory budget is much tighter. These are separate PCB variants, not drop-in alternatives on one shared footprint.

## Source review

### Ai-Thinker 21VOC project and module manual

The linked [Hackaday project, “DIY Smart Air Quality Monitor & Purifier Control”](https://hackaday.io/project/204034-diy-smart-air-quality-monitor-purifier-control) describes a 21VOC 5-in-1 sensor for TVOC, CH₂O, eCO₂, temperature, and humidity. The project lists the sensor’s `GND`, `3V3`, `RX`, and `TX` pins and connects them to an Ai-M61-32S development board. Its sample code identifies a 12-byte UART record starting with `0x2C` and includes a temperature conversion from a signed raw value in tenths of a degree.

The project page links the [21VOC module manual, V01.01 (PDF)](https://bbs.ai-thinker.com/forum.php?aid=MzUwNjF8Njc0NTU0ZWF8MTc1NzkyMDY5N3wwfDA%3D&mod=attachment). The attachment was discoverable but its contents were not readable in this review, so detailed protocol and electrical limits are not treated as verified here. In the example code, bytes 1–10 are parsed as five big-endian values and byte 11 is not checked. A separate [21VOC Arduino example](https://gist.github.com/li-yiyang/80655ec5d49cde09399c33ea709f701f) describes byte 11 as an additive two’s-complement checksum. This corroborates the 12-byte framing but remains community implementation evidence, not the manufacturer’s protocol specification. The examples’ negative-temperature handling is inconsistent at raw `0xFFFF`, so signed-value edge cases should be checked against the manual.

### Framework Expansion Card design material

Framework’s [USB-C Expansion Card product page](https://frame.work/products/usb-c-expansion-card) lists 38 × 7 × 30 mm overall dimensions. The [parametric OpenSCAD reference model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad) specifies a 30 × 32 × 6.8 mm card body and a typical 26 × 30 × 0.8 mm PCB. Framework’s [ExpansionCards reference repository](https://github.com/FrameworkComputer/ExpansionCards) provides electrical and mechanical reference designs under CC BY 4.0 and recommends testing development versions before basing mass production on the CAD.

For this project, the Framework card is the enclosure and USB connection to the laptop. The sensor module should face ventilated openings, while its measurement area should be isolated from MCU and regulator heat as much as the limited enclosure permits. Fit, airflow, inlet obstruction, USB enumeration, and power draw need to be checked on a physical prototype. The product dimensions alone do not prove that the sensor module or a suitable inlet path will fit.

### RP2354A

Raspberry Pi’s [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf) and [RP2350 documentation](https://www.raspberrypi.com/documentation/microcontrollers/microcontroller-chips.html) describe RP2354A as the 7 × 7 mm QFN-60 variant with 2 MB stacked flash and 30 GPIOs. The family has 520 KB SRAM, two UARTs, and a USB 1.1 controller/PHY supporting full-speed device and host modes.

Those resources comfortably cover the known sensor interface and a USB CDC interface to the laptop. RP2354A has substantially more processing and memory capacity than this sensor bridge appears to need, but its integrated flash avoids a separate flash package and can help the card layout. A design still needs the required clock, power, USB routing, reset/debug access, and decoupling from Raspberry Pi’s [hardware design guidance](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf). RP2354A USB is full-speed; it is not a USB high-speed device.

### SAMD21

Microchip’s [SAM D21 family datasheet](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/40001882A.pdf) describes a 48 MHz Cortex-M0+ MCU family, with device options up to 256 KB flash and 32 KB SRAM, up to six SERCOM peripherals, and a full-speed USB 2.0 host/device interface. Exact memory depends on the selected part number; `ATSAMD21G18` is one commonly used 256 KB flash / 32 KB SRAM option.

This is sufficient in principle for a small firmware image that reads the 21VOC UART and exposes measurements over USB CDC. Its smaller RAM and flash budgets call for a compact, allocation-light parser and careful choice of USB stack and bootloader. The full-speed USB link has the same practical 12 Mbps class as the RP2354A link for this use; the SAMD21’s USB 2.0 interface name does not mean high-speed USB.

## MCU comparison

| Criterion | RP2354A | SAMD21 (for example, ATSAMD21G18) |
| --- | --- | --- |
| CPU | Dual Cortex-M33 or dual Hazard3 RISC-V, up to 150 MHz | Cortex-M0+, up to 48 MHz |
| On-chip memory | 520 KB SRAM, 2 MB stacked flash | Up to 32 KB SRAM, up to 256 KB flash depending on part |
| UART | 2 | Up to 6 SERCOMs configurable for USART/UART |
| USB | USB 1.1 full-speed host/device | USB 2.0 full-speed host/device |
| Fit for 21VOC bridge | Ample; likely best for future expansion | Adequate; better suited to a deliberately small firmware scope |
| Board implication | Separate RP2354A layout and bring-up | Separate SAMD21 layout and bring-up |

Both devices can enumerate as a USB peripheral when connected to the Framework host port, while their UART peripheral receives sensor data. The project should initially expose a documented USB CDC text or binary stream; no source reviewed here establishes that a custom kernel driver or dedicated host application exists.

## Design implications and unanswered questions

1. **Confirm the sensor protocol first.** Extract the manual’s baud rate, framing, command/stream behavior, byte order, field units/scaling, checksum, and update rate. Capture real frames and check whether `0x2C` can safely be used for resynchronization; verify signed-temperature edge cases.
2. **Clarify the eCO₂ measurement.** Confirm the manufacturer’s sensing method and whether this output is an estimate or a direct CO₂ measurement before describing it as CO₂ in product materials.
3. **Confirm electrical limits.** Verify the sensor supply range and peak/startup current, UART I/O levels, USB VBUS availability/current budget in every intended Framework slot, and whether power switching or current limiting is needed.
4. **Prove mechanical fit.** Obtain the sensor module’s dimensions and keep-out requirements. Compare these with the Framework reference CAD and make a printed enclosure mock-up before laying out a production-intent PCB.
5. **Protect measurement quality.** Provide an unobstructed ambient-air inlet and outlet, and evaluate whether MCU/regulator heat biases the sensor’s temperature/humidity readings or local air sample.
6. **Prototype both MCU paths at the interface level.** Reuse the same UART parser and USB CDC protocol across RP2354A and SAMD21 firmware, but make separate PCB variants. Measure enumeration reliability, sensor stability, power draw, temperature rise, and enclosure fit.

## Preliminary conclusion

Start the first hardware prototype with **RP2354A**. Its compact package with built-in flash and generous firmware headroom make iteration straightforward, while its USB device and UART peripherals meet the known interface needs. Build a **SAMD21 comparison** if the goal is to test whether a smaller and simpler firmware target is sufficient. Do not freeze either layout until the inaccessible 21VOC manual details, sensor dimensions/current, and Framework reference mechanical/electrical files have been checked directly.

## References

- Ai-Thinker, [DIY Smart Air Quality Monitor & Purifier Control](https://hackaday.io/project/204034-diy-smart-air-quality-monitor-purifier-control), Hackaday.io. Project description and example UART integration.
- Ai-Thinker, [21VOC (TVOC, Formaldehyde, CO2, Temp & Humidity) Module Manual, V01.01](https://bbs.ai-thinker.com/forum.php?aid=MzUwNjF8Njc0NTU0ZWF8MTc1NzkyMDY5N3wwfDA%3D&mod=attachment), linked from the Hackaday project.
- Framework, [USB-C Expansion Card](https://frame.work/products/usb-c-expansion-card), product dimensions and interface context.
- Framework Computer, [ExpansionCards reference designs and documentation](https://github.com/FrameworkComputer/ExpansionCards), mechanical/electrical references and license.
- Framework Computer, [parametric Expansion Card OpenSCAD model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad), body and typical PCB dimensions.
- Raspberry Pi, [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf).
- Raspberry Pi, [RP2350 hardware design with RP2350](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf).
- Raspberry Pi, [Microcontroller chips documentation](https://www.raspberrypi.com/documentation/microcontrollers/microcontroller-chips.html), RP2350 variants.
- Microchip, [SAM D21 family datasheet](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/40001882A.pdf).
