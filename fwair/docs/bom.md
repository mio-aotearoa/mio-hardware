# Prototype 1 BOM (bench board, RP2354A)

**Checked:** 2026-12-20 against the JLCPCB parts library API
(`jlcpcb.com` component search). Stock and prices change; re-check at order
time. Unit prices are the JLCPCB price for 1–9 pieces.

Library class: **Basic** means no extended-part loading fee; **Extended** parts
can incur a per-part-type loading fee on economic PCBA assembly.

## Active and electromechanical parts

| Ref | Function | Part | LCSC | Class | JLC stock | Unit $ |
| --- | --- | --- | --- | --- | ---: | ---: |
| U1 | MCU, 2 MB stacked flash | Raspberry Pi RP2354A | C41378174 | Extended | 4,561 | 1.2423 |
| U2 | 3.3 V LDO, 600 mA (second source; Diodes AP2112K-3.3 C51118 has 0 stock) | TECH PUBLIC AP2112K-3.3TRG1 | C23380830 | Extended | 84,507 | 0.1108 |
| L1 | Core regulator inductor, 3.3 µH | Abracon AOTA-B201610S3R3-101-T | C42411119 | Extended | 9,584 | 0.3514 |
| Y1 | 12 MHz crystal, 10 pF load | Abracon ABM8-272-T3 | C20625731 | Extended | 1,813 | 0.3942 |
| J1 | USB-C receptacle, 16-pin | HRO TYPE-C-31-M-12 | C165948 | Extended | 236,271 | 0.1860 |
| D1 | USB ESD protection | SRV05-4-P-T7 | C85364 | Extended | 216,621 | 0.2027 |
| J2 | 4-pin 2.54 mm header (sensor: GND, 3V3, RX, TX) | XFCN PZ254V-11-04P | C2691448 | Extended | 789,450 | 0.0258 |
| SW1, SW2 | BOOTSEL and RUN tactile switches | XKB TS-1187A-B-A-B | C318884 | Basic | 677,585 | 0.0196 |
| D2 | Status LED, red 0603 | KT-0603R | C2286 | Basic | 9,510,024 | 0.0076 |

## Passives

| Value | Package | Part | LCSC | Class | JLC stock | Unit $ | Use |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 100 nF 16 V X7R | 0402 | YAGEO CC0402KRX7R7BB104 | C60474 | Extended | 1,379,535 | 0.0015 | One per RP2354A supply pin, decoupling |
| 1 µF 16 V X5R | 0402 | YAGEO CC0402KRX5R7BB105 | C325464 | Extended | 282,360 | 0.0105 | LDO input/output, local decoupling |
| 4.7 µF 10 V X5R | 0402 | HRE CGA0402X5R475M100GT | C6119770 | Extended | 508,413 | 0.0063 | VREG_VIN, VREG output, VREG_AVDD |
| 10 µF 10 V X5R | 0805 | CCTC TCC0805X5R106K100FT | C380331 | Extended | 128,450 | 0.0396 | 5 V USB input bulk |
| 15 pF 50 V C0G | 0402 | FH 0402CG150J500NT | C1548 | Basic | 992,977 | 0.0017 | Crystal load capacitors (×2) |
| 27 Ω ±1% | 0402 | UNI-ROYAL 0402WGF270JTCE | C25100 | Extended | 336,931 | 0.0012 | USB D+/D− series (×2) |
| 33 Ω ±1% | 0402 | UNI-ROYAL 0402WGF330JTCE | C25105 | Basic | 148,028 | 0.0009 | VREG_AVDD filter |
| 5.1 kΩ ±1% | 0402 | UNI-ROYAL 0402WGF5101TCE | C25905 | Basic | 9,091,690 | 0.0008 | USB-C CC1/CC2 pull-downs (×2) |
| 1 kΩ ±1% | 0402 | UNI-ROYAL 0402WGF1001TCE | C11702 | Basic | 21,303,543 | 0.0010 | BOOTSEL and LED resistors |

## Notes

- The 21VOC sensor is not part of this board BOM. J2 breaks out its UART and
  ground; leave the 3V3 header pin unconnected until the sensor current and
  supply limits are checked (see `prototype-1.md`).
- Crystal load capacitors follow the RP2350 hardware design guide's 12 MHz
  crystal circuit (ABM8-272-T3, 10 pF load, 15 pF capacitors).
- U2 is a second-source AP2112K-3.3. The Diodes original (C51118) is out of
  stock at JLCPCB, so the board should be laid out for the common SOT-23-5
  pinout. 600 mA is the LDO limit; verify the RP2354A plus sensor budget before
  powering the sensor from this rail.
- All parts above show stock at the check time. The crystal (1,813) and core
  inductor (9,584) have the lowest stock; order spares or substitute before
  committing to a production run.
