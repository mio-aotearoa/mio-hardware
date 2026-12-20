# Photo and CAD measurements

These are reconstruction measurements, not dimensions supplied by the forum
author. The project has no original CAD, Gerbers, or dimensioned drawings, so
the photo-derived features should be treated as starting points for a physical
fit check.

## Directly supported dimensions

| Feature | Value | Evidence |
| --- | ---: | --- |
| Expansion card envelope | 30 × 32 × 6.8 mm | [Framework parametric Expansion Card model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad) |
| Standard expansion-card PCB envelope | 26 × 30 × 0.8 mm | `pcb` and `pcb_h` values in the Framework model above |
| Input Module pogo pattern | 2 × 4, 2.0 mm pitch; rows 3.5 mm apart; Ø1.5 mm pads | [Framework InputModules KiCad footprint](https://github.com/FrameworkComputer/InputModules/blob/main/Electrical/MicrocontrollerInputModule/InputModule.pretty/PogoPads_2x4_P2.0mm.kicad_mod) |
| Flex connector | 8 positions, 0.5 mm pitch | Molex part 503480-0800 listed in the [original forum post](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437); verify exact mating/board footprint against the Molex drawing |

GCT product data lists the forum's `USB4155-03-C` host plug as USB 3.2 Gen 2
(10 Gbit/s). The forum post describes a 40 Gbit/s connector selection, so the
part's capability and the post's speed claim do not currently agree. Do not
claim USB4/40 Gbit/s for this recreation without resolving that mismatch and
validating the complete path.

The official Input Module PCB maps the pogo footprint pads as follows: pad 1
GND, 2 +5V, 3 USB_DN, 4 BOARD_ID, 5 USB_DP, 6 ~SLEEP, 7 GND, and 8 +3V3.
That is the source interface pin map, not a confirmed pin order for the custom
FPC. The custom flex orientation/pad mapping still needs to be established
from the target Mid Plate and connector drawing.

## Inferred from the photographs

The underside image gives a near-normal view of the combo card. Its PCB appears
to stay inside the standard 26 × 30 mm expansion-card board envelope. The photo
does not expose the board edge consistently enough to infer component
coordinates. The `normal_pcb.kicad_pcb` file records the standard envelope as
a reference only; it is not a routed or component-complete PCB.

The ribbon image shows a narrow neck, a diagonal shoulder, and a wide rounded
contact end. In the 1.8× crop of the reference photo, the end is about 550 px
wide and the nearby 2 mm pogo pitch is about 34 px, giving an estimated width
of 32 mm (550 / 34 × 2). The photographed length scales to roughly 38 mm by the
same local comparison. Perspective and the partly obscured perimeter make
these low-confidence estimates (about ±3 mm). The KiCad flex board uses a
straight-edged 32 × 38 mm outline, a 9 mm neck, and a broad contact end as a
shape study only; it has no copper, pads, stiffener definition, or connector
footprint. These dimensions must not be used to order a flex circuit.

The enclosure model retains Framework's overall 30 × 32 × 6.8 mm envelope and
adapted rail/latch geometry. In `reference/fw16-fats1-side.jpeg`, the dual-card
face plate spans about 30 mm from its user-left edge to its right edge. Scaling
the openings against that span gives a USB-C opening centre about 6.3 mm from the
left edge (opening about 9.0 × 3.3 mm) and a USB-A opening centre about 20.5 mm
from the left edge (opening about 14.0 × 5.1 mm). `dual_usb_expansion.scad` uses
those values as photo-scaled estimates (about ±1 mm), not verified connector
cutouts. The underside photo shows the host plug centered at the inboard end, so
the model adds a placeholder host plug there with its tongue extending past the
32 mm card datum; the final plug body, tongue length, and cutout shape must be
checked against the chosen manufacturer drawing. Framework's reference model
puts the PCB standoff bosses at x = 3.7 mm and 26.3 mm, y = 10.5 mm, but that
position sits under the USB-A placeholder body and conflicts with it. The
model therefore uses placeholder boss positions at x = 3.7 mm and 26.3 mm,
y = 18 mm. These are not Framework reference positions and must be rechecked
for the real board. The cavity leaves 0.2 mm end clearance and 0.8 mm side
clearance around the 26 × 30 mm PCB placeholder. The placeholder connector
bodies pass through the PCB plane, so the PCB has front-edge cutouts around the
USB-C and USB-A bodies (0.2 mm clearance), an inboard notch around the host-plug
body, and a round clearance hole at the lock-pin position. The illustrative
FPC ribbon starts under the PCB edge at the side-wall slot. With these changes,
the placeholder shell, lid, PCB, connectors, host plug, and FPC have no volume
overlap; the bosses and the FPC ribbon touch the PCB underside at z = 3.05 mm.
The lid is an inset plate sized to the cavity with a 0.25 mm gap. `case.scad`
provides shell/cover/PCB-only exports of that same case model.

## What the sources do not establish

- The forum post gives no board files or dimensioned drawings.
- The photos do not establish USB-C and USB-A connector center coordinates,
  FPC bend radius, pad orientation, cable copper routing, or the enclosure's
  internal standoffs and retention details.
- The chosen FPC path needs to be measured on the target FW16 Mid Plate before
  fixing the tail length or connector orientation.
- These files are not fabrication-ready. Confirm connector manufacturer
  drawings, USB-C signal routing, board placement, clearances, and flex stackup
  before ordering parts or boards.
