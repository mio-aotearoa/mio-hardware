# Power-path notes

This is a feasibility note, not a schematic. Do not wire the salvaged MagSafe board directly to the Framework USB-C plug.

## Interfaces

Apple documents MagSafe 3 as a USB-C power adapter plus a USB-C-to-MagSafe 3 cable. The magnetic end is a different interface from USB-C.

Public reverse-engineering reports describe the MagSafe 3 magnetic connector as five contacts: outer grounds, two power contacts, and a centre sense / 1-Wire contact. Those reports also describe charger identification and LED control on that centre contact. Apple does not publish a pinout for board 821-03504 or its flex, so the salvaged board still needs continuity mapping before any pin is treated as VBUS, GND, or sense.

USB Power Delivery happens on the USB-C end of Apple's cable. A teardown-style PD trace of the 140 W adapter plus MagSafe 3 cable showed the cable acting as an active PD participant, not as a passive MagSafe-to-USB-C adapter.

On the Framework side, the official USB-C Expansion Card is a passive pass-through. The laptop expects a USB-C PD source on that plug. Framework's own card template uses 5.1 kΩ CC pull-downs, which is the sink/UFP pattern used by powered cards such as storage or HDMI. A charging card has to present as a source, not as that sink pattern.

## Required conversion

```text
Apple USB-C adapter
        │ USB-PD
Apple MagSafe 3 cable
        │ MagSafe 3 contacts: power, ground, sense
821-03504 DC-in board
        │ flex pinout TBD
input protection and MagSafe-side power handling
        │
USB-C PD source controller, CC as source
        │
Framework USB-C plug → laptop
```

The Framework Laptop 13 can charge from any of its four expansion-card bays. Laptop 16 charging support is bay-dependent; confirm the intended bay on the target machine. Laptop 13 PD input is documented up to 20 V / 5 A. Laptop 16 can accept higher PD voltages through a USB-C card, but this MagSafe path should be designed around the voltage actually available after the Apple cable and the card's source stage, not around the laptop's maximum.

## Open electrical work

- Read the actual donor-board revision and map every flex conductor with an unpowered continuity check.
- Determine, by measurement, what the MagSafe cable presents on power and sense after attach, without assuming a fixed 5 V or 20 V rail.
- Choose a PD source controller that can negotiate with the Framework laptop from that measured input.
- Keep magnetic insertion loads on the enclosure, not on the flex or the custom PCB solder joints.
- Recheck isolation, fusing, and thermal rise once the measured input voltage and current are known.

Until the donor flex is mapped and the cable output is measured, the electrical design stays at this block level.
