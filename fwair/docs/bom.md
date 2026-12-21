# Prototype 1 BOM (bench board, RP2354A)

**Stock check:** 2026-12-20. RP2354A (C41378174) was verified in stock on its
JLCPCB part page: 5,535 units. Other stock counts and all prices below are
historical values from an earlier check and have not been re-verified. Re-check
every part and price in JLCPCB before ordering. Listed unit prices are for 1–9
pieces.

Library class: **Basic** means no extended-part loading fee; **Extended** parts
can incur a per-part-type loading fee on economic PCBA assembly.

## Active and electromechanical parts

| Ref | Function | Part | LCSC | Class | JLC stock | Unit $ |
| --- | --- | --- | --- | --- | ---: | ---: |
| U1 | MCU, 2 MB stacked flash | Raspberry Pi RP2354A | C41378174 | Extended | 5,535 | 1.2423 |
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

- The 21VOC sensor is not part of this bench board BOM. The module manual
  specifies 3.3 V and less than 40 mW, but does not state startup current. Keep
  J2's 3V3 pin disconnected until startup current is measured. The module has
  left-edge through-hole pins at 2.0 mm pitch (VCC, TXD, RXD, GND) and top/bottom
  edge pads at 2.54 mm pitch; J2 is only a bench wiring header, not a mating
  module footprint.
- Crystal load capacitors follow the RP2350 hardware design guide's 12 MHz
  crystal circuit (ABM8-272-T3, 10 pF load, 15 pF capacitors).
- U2 is a second-source AP2112K-3.3. The Diodes original (C51118) is out of
  stock at JLCPCB, so the board should be laid out for the common SOT-23-5
  pinout. 600 mA is the LDO limit; verify the RP2354A plus sensor budget before
  powering the sensor from this rail.
- All parts above show stock at the check time. The crystal (1,813) and core
  inductor (9,584) have the lowest stock; order spares or substitute before
  committing to a production run.

## Card PCB BOM (Rev A)

**Stock check:** 2026-12-20 for RP2354A (C41378174), the 0 Ω link (C17168),
and the Molex plug (C134082; 676 units shown on a third-party JLCPCB listing).
All other stock counts and prices are from the earlier check above and have not
been re-verified. Re-check every part in JLCPCB before ordering.

The native card board is `fwair/pcb/fwair-21voc-card.kicad_pcb`. It uses the
same active parts as the bench board except P1 (Molex USB-C plug instead of the
bench receptacle), J2 (four 2.0 mm wire pads for the left-edge through-hole
pins), J3 (four 2.54 mm wire pads for the edge pads), and R9 (0 Ω sensor-power
link). Switches SW1/SW2 and the bench LED resistor are replaced by test pads
and the direct LED circuit. Run `fwair/pcb/generate_fab.sh` to generate
Gerbers, drill files, BOM, and placement files under `fwair/pcb/fab/`; those
generated outputs are ignored by git. Hand-written order notes are in
`fwair/pcb/fab/README.md`.

| Ref | Function | Part | LCSC | Qty | Notes |
| --- | --- | --- | --- | ---: | --- |
| U1 | MCU, 2 MB stacked flash | Raspberry Pi RP2354A | C41378174 | 1 | Extended; 5,535 at check |
| U2 | 3.3 V LDO, 600 mA | TECH PUBLIC AP2112K-3.3TRG1 | C23380830 | 1 | Extended |
| L1 | Core regulator inductor, 3.3 µH | Abracon AOTA-B201610S3R3-101-T | C42411119 | 1 | Extended |
| Y1 | 12 MHz crystal, 10 pF load | Abracon ABM8-272-T3 | C20625731 | 1 | Extended |
| P1 | USB-C plug, Framework card interface | Molex 1054440001 | C134082 | 1 | Extended; low stock, verify |
| D1 | USB ESD protection | SRV05-4-P-T7 | C85364 | 1 | Extended |
| D2 | Status LED, red 0603 | KT-0603R | C2286 | 1 | Basic |
| C8–C19, C22 | 100 nF 16 V X7R 0402 | YAGEO CC0402KRX7R7BB104 | C60474 | 13 | Decoupling |
| C5–C6 | 1 µF 16 V X5R 0402 | YAGEO CC0402KRX5R7BB105 | C325464 | 2 | LDO input/output |
| C1–C4 | 4.7 µF 10 V X5R 0402 | HRE CGA0402X5R475M100GT | C6119770 | 4 | VREG and AVDD |
| C7 | 10 µF 10 V X5R 0805 | CCTC TCC0805X5R106K100FT | C380331 | 1 | VBUS bulk |
| C20–C21 | 15 pF 50 V C0G 0402 | FH 0402CG150J500NT | C1548 | 2 | Crystal load |
| R2–R3 | 27 Ω ±1% 0402 | UNI-ROYAL 0402WGF270JTCE | C25100 | 2 | USB series |
| R4 | 33 Ω ±1% 0402 | UNI-ROYAL 0402WGF330JTCE | C25105 | 1 | VREG_AVDD filter |
| R1, R6 | 5.1 kΩ ±1% 0402 | UNI-ROYAL 0402WGF5101TCE | C25905 | 2 | R1 USB-C CC pull-down; R6 nRST pull-up |
| R5, R7, R8 | 1 kΩ ±1% 0402 | UNI-ROYAL 0402WGF1001TCE | C11702 | 3 | R5 LED; R7 BOOT; R8 crystal series |
| R9 | 0 Ω ±1% 0402 link | UNI-ROYAL 0402WGF0000TCE | C17168 | 1 | Basic; sensor power link |

Net-tie and non-part items: J2 is a four-pad PCB wire footprint at 2.0 mm
pitch (`SensorWirePads_2mm`) for the left-edge through-hole pins
(VCC, TXD, RXD, GND); J3 is a four-pad PCB wire footprint at 2.54 mm pitch
(`SensorWirePads_2mm54`) for the edge pads (pad 1 GND, pad 2 TX, pad 3 RX,
pad 4 VCC). Both footprints connect to the same sensor nets; use one pair of
wires from the module. TP_* are 1.0 × 1.0 mm test pads; H1/H2 are 2.2 mm
mounting holes for M2 screws. The case uses M2 self-threading screws in printed
bosses.

Fabrication notes for the routed card board: P1 shield pads (SH) are tied to
GND. The via at U1 pad 54 / C9 pad 1
(148.2, 130.2425 mm; 0.35 mm via, 0.2 mm drill) is in-pad on both sides. Specify
plugged and filled vias (POFV) for it, or accept solder-wicking risk. Several
other vias use 0.2 mm drills and 0.35–0.4 mm diameters, which may incur a
JLCPCB surcharge. Silkscreen graphics and reference labels are omitted from the
board to avoid overlap warnings; use the placement plan for reference locations.
