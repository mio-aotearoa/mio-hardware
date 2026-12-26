# Photo and CAD measurements

These are reconstruction measurements, not dimensions supplied by the forum
author. The project has no original CAD, Gerbers, or dimensioned drawings, so
the photo-derived features should be treated as starting points for a physical
fit check.

## Directly supported dimensions

| Feature | Value | Evidence |
| --- | ---: | --- |
| Expansion card envelope | 30 × 32 × 6.8 mm | [Framework parametric Expansion Card model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad) |
| Expansion card side wall and floor | 1.5 mm; PCB gap 0.5 mm; rail top 4.25 mm | `side_wall`, `pcb_gap`, and `rail_h` values in the Framework model above |
| Standard expansion-card PCB envelope | 26 × 30 × 0.8 mm | `pcb` and `pcb_h` values in the Framework model above |
| USB-C host plug `USB4155-03-C` | GCT USB 3.2 Gen 2 plug; body 15.50 ± 0.30 mm long, 8.25 ± 0.03 mm wide, 2.90 mm profile; edge mount; 0.8–1.0 mm PCB | [GCT USB4155 drawing](https://gct.co/files/drawings/usb4155.pdf) and [product page](https://gct.co/connector/usb4155) |
| USB-C receptacle `12402075E512A` | Amphenol USB4 Gen3 receptacle; mid-mount, center height 0.47 mm, 24 pin, shell width 8.94 ± 0.20 mm, 0.8 mm PCB | [Amphenol product page](https://www.amphenol-cs.com/product/12402075e512a.html) and [drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402075.pdf) |
| USB-A receptacle `UB21F-B011-HLRG23-P` | Heling USB 2.0 receptacle; recessed SMD; length 13.8 mm | [LCSC C17702063](https://www.lcsc.com/product-detail/C17702063.html) |
| Input Module pogo pattern | 2 × 4, 2.0 mm pitch; rows 3.5 mm apart; Ø1.5 mm pads | [Framework InputModules KiCad footprint](https://github.com/FrameworkComputer/InputModules/blob/main/Electrical/MicrocontrollerInputModule/InputModule.pretty/PogoPads_2x4_P2.0mm.kicad_mod) |
| Input Module power | Up to 500 mA on 5 V and 100 mA on 3.3 V per module | [Framework InputModules README](https://github.com/FrameworkComputer/InputModules/blob/main/README.md) |
| Flex connector | 8 positions, 0.5 mm pitch | Molex part 503480-0800 listed in the [original forum post](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437); verify exact mating/board footprint against the Molex drawing |
| Molex 503480 flex end | FPC 0.30 ± 0.05 mm total thickness including 0.30 mm polyimide stiffener; 4.50 ± 0.05 mm cable width at the insertion end; 0.35 ± 0.03 mm conductors; 2 mm minimum exposed conductor; 3 mm minimum stiffener length; 2-R0.3 tip corners | [Molex SD-503480-001](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf) applicable FPC dimension; J6 footprint follows it, but the stiffener and cable fit are not verified on hardware |
| Pogo pin functions | 1 GND, 2 +5V, 3 USB_DN, 4 BOARD_ID, 5 USB_DP, 6 ~SLEEP, 7 GND, 8 +3V3 | [Framework InputModules README](https://github.com/FrameworkComputer/InputModules/blob/main/README.md); the [cscott SpringAdapter](https://github.com/cscott/ExternalEnclosureFW16) and [BBBSnowball adapter](https://github.com/BBBSnowball/fw16/tree/main/electrical/adapter2) use the same order and leave BOARD_ID unconnected or DNP |
| Proposed USB-A ESD array | ST USBLC6-2SC6, SOT-23-6; pin 1/6 I/O1, pin 2 GND, pin 3/4 I/O2, pin 5 VBUS | [ST USBLC6-2SC6 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) |
| Proposed USB2 common-mode choke | Coilcraft 0805USB-901MLC, 0805 4-pin; 90 Ω at 100 MHz, 500 mA per winding, 0.17 Ω max DCR | [Coilcraft 0805USB datasheet](https://www.coilcraft.com/getmedia/ce4aa2f5-bab8-483b-8648-08c605ae7422/0805usb.pdf) |
| Coilcraft 0805USB land pattern | Pads 0.76 × 0.51 mm; pad centres 1.67 mm horizontal and 0.87 mm vertical; pins 1–2 are the D+ winding, pins 4–3 the D− winding | Coilcraft Document 306-1 recommended land pattern; local footprint `CMC_Coilcraft_0805USB.kicad_mod` |
| Proposed 5 V PTC fuse | Littelfuse 0805L050WR, 0805; 500 mA hold, 1 A trip, 6 V max | [Littelfuse 0805L datasheet](https://www.littelfuse.com/assetdocs/resettable-ptcs-0805l-datasheet?assetguid=3B1FA5DC-24AA-4363-B543-EDB057C2FFFA) and [DigiKey listing](https://www.digikey.com/en/products/detail/littelfuse-inc/0805L050WR/1212822) |
| Official board template | 26 × 30 × 0.8 mm, 0.3 mm corner fillets, two 2.2 mm NPTH M2 holes at x = 1.7 / 24.3 mm and 19.5 mm from the front edge (10.5 mm from the inboard edge) | [Framework Expansion Cards KiCad template board](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Electrical/KiCad_templates/Expansion_Card/Expansion_Card.kicad_pcb) (read from the Edge.Cuts and MountingHole placements) |
| Official host plug part | Molex `1054440001` (tray) / `1054440011` (tape and reel), 22 circuits loaded, 0.50 mm pitch, 0.80 mm PCB, straddle mount, 8.25 mm body width; plug centre at x = 13 mm, body 2 mm from the inboard board edge | [Molex 1054440001 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf) and the Framework template board above |
| Official host plug land pattern | 22 pads 0.38 × 1.00 mm on 0.50 mm pitch, two rows (A1–A12 on the top layer, B1–B12 minus B6/B7 on the bottom layer), two shell pads 0.70 × 1.15 mm at x = ±3.42 mm; shipped with KiCad as `Connector_USB:USB_C_Plug_Molex_105444` | [Framework footprint file](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Electrical/KiCad_templates/Expansion_Card/Expansion_Card.pretty/USB_C_Plug_Molex_105444.kicad_mod) and the installed KiCad 10 library |
| Molex 503480-0800 land pattern | Contact pads 0.70 × 0.30 mm at 0.50 mm pitch, metal-mask opening 0.7 × 0.3 mm, nail pads 1.0 × 0.3 mm offset 2.50 mm toward the cable entry from the contact pad centres (0.15 mm from the connector front outline), contact span 0.5(N-1) = 3.5 mm and outer span 0.5(N+1) = 4.5 mm for N = 8; housing 5.70 × 3.60 mm, 1.0 mm high | [Molex SD-503480-001 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf) |
| Molex 503480-0800 flex requirement | FPC 0.30 ± 0.05 mm total thickness including the polyimide stiffener, base film 25 µm, copper 35 µm, exposed conductor 0.35 ± 0.03 mm wide and 2 mm minimum from the tip, stiffener 3 mm minimum from the tip, insertion depth 1.58 mm with contact position 1.0 mm; connector body 5.7 × 3.6 mm, 1.0 mm above the board | [Molex SD-503480-001](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf) and [product page](https://www.molex.com/en-us/products/part-detail/5034800800) |
| Amphenol 12402075E512A land pattern | 24 SMT pads 0.27 wide: A row 0.90 long on the top layer at 0.70 mm from the datum, B row 0.80 long on the bottom layer at 0.90 mm; 0.50 mm pitch; rows staggered 0.25 mm. Four plated shell slots: upper outer 0.60 x 1.80 hole / 1.30 x 2.40 pad at x = +/-6.42, y = 0; upper inner 0.70 x 1.90 hole / 1.30 x 2.50 pad at x = +/-4.32, y = 0; lower outer 0.70 x 1.80 hole / 1.30 x 2.40 pad at x = +/-7.35, y = 5.15 toward the front; lower inner 0.70 x 1.50 hole / 1.30 x 2.10 pad at x = +/-5.85, y = 5.30. Board notch 9.40 wide (x = +/-4.70), 5.25 deep from the PCB front edge, R0.50 inner corners; PCB front edge 6.85 mm from the connector datum | [Amphenol c12402075.pdf](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402075.pdf) (Recommended PCB Layout, read 2026-12-22) |
| Heling UB21F-B011-HLRG23-P land pattern | 4 pins 0.70 hole / 1.10 pad at 2.50 / 2.00 / 2.50 mm pitch (pin 1 at -3.5 mm); 4 plated shield slots 0.70 hole / 1.70 pad width at x = +/-7.85 (rear pair y = +0.30, hole 1.60 long; front pair y = -7.00, hole 1.70 long); board notch 13.80 wide, 8.87 deep, R1.0 inner corners; PCB front edge 9.68 mm from the pin row. Slot pad outer span 17.40 mm | [Heling UB21F-XX11-HLRX21P-X drawing](https://datasheet.lcsc.com/datasheet/pdf/af2d7bb330f60d244d8accebd908d4d4.pdf?productCode=C19943797) (family drawing; check against UB21F-B011-HLRG23-P sample) |
| Untrimmed receptacle fit conflict | Amphenol slot pads span 16.00 mm, Heling span 17.40 mm; combined with margins they need about 33.4 mm of board width, but the PCB is 26 mm and the cavity 27 mm. Photo-estimated centres (6.3 and 20.5 mm from the card left edge) are 14.2 mm apart, below the 16.7 mm minimum for side-by-side untrimmed parts | The two land patterns above compared with the 26 x 30 mm template and photo-scaled centres |
| GCT USB4155-03-C land pattern limits | PCB 0.8–1.0 mm thick; the plug-end layout carries a 6.55 mm minimum clearance dimension; shell stakes 0.90 mm; footprint offered by GCT through SnapEDA and Ultra Librarian, not published as a dimensioned drawing set | [GCT USB4155 drawing sheet 3](https://gct.co/files/drawings/usb4155.pdf) and [product page](https://gct.co/connector/usb4155) |

Amphenol lists `12402075E512A` as USB4 Gen3 (40 Gbit/s). The forum author
selected GCT `USB4155-03-C` (USB 3.2 Gen 2, 10 Gbit/s), but rev 1.0 uses
the official Framework host plug Molex `1054440001`, also rated USB 3.2
Gen 2 (10 Gbit/s). The published plug rating caps the passive USB-C path at
10 Gbit/s unless a different host plug is used. Do not claim USB4/40 Gbit/s
for this recreation without changing and validating the host plug and the
complete path.

The forum author also says both female receptacles had their outer limbs
trimmed with a Dremel to fit the card. The SCAD connector bodies are
untrimmed placeholders, and the rev 1.1 PCB footprints still use the proposed J2/J3 trims
that were not measured on samples.

The official Input Module PCB maps the pogo footprint pads as follows: pad 1
GND, 2 +5V, 3 USB_DN, 4 BOARD_ID, 5 USB_DP, 6 ~SLEEP, 7 GND, and 8 +3V3.
Two independent adapter designs (cscott SpringAdapter and BBBSnowball's
adapter2) use the same order, and both leave BOARD_ID unconnected or DNP.
This supports the custom FPC function order. The physical pad orientation,
connector pin 1, and the Mid Plate end still need a fit check.

## Mid Plate connector pinout (sourced, not verified on hardware)

The Mid Plate connector is Amphenol FCI `10156000-051100LF` (34 positions). Its
pinout was read from the Framework Laptop 16 mainboard interface schematic PDF.
Only the USB-relevant and power pins are listed here. Verify every pin against
the target laptop before building a cable.

| Pin | Signal |
| ---: | --- |
| 2 | HUB_A USB20 P4/N4 |
| 4 | HUB_A USB20 P4/N4 |
| 6 | GND |
| 8 | HUB_A USB20 P3/N3 |
| 10 | HUB_A USB20 P3/N3 |
| 12 | GND |
| 14 | HUB_B USB20 P2/N2 |
| 16 | HUB_B USB20 P2/N2 |
| 18 | GND |
| 20 | HUB_A USB20 P3/N3 |
| 22 | HUB_A USB20 P3/N3 |
| 24 | GND |
| 25 | +5VALW_MUX |
| 26 | HUB_A USB20 P2/N2 |
| 27 | +5V_SW |
| 28 | HUB_A USB20 P2/N2 |
| 29 | +5V_SW |
| 30 | GND |
| 31 | +5V_SW |
| 32 | +3V_SW |
| 33 | +5V_SW |
| 34 | +3V_SW |
| 11 | GND |
| 21 | GND |

The exact pin-to-net correspondence above follows the source PDF; it is not a
continuity-verified mapping for this project. The forum author's custom Mid
Plate cable and the spare hub port it uses still need a physical check.

## Candidate 40 Gbit/s USB-C host plug

UNE `USB402` is recorded as a candidate 24-pin board-mount USB-C plug rated
for 5 A VBUS. Its drawing and footprint are not verified, so it is not yet a
selected part. The rev 1.0 board uses Molex `1054440001`, which is rated at
10 Gbit/s.

## Inferred from the photographs

The underside image gives a near-normal view of the combo card. Its PCB appears
to stay inside the standard 26 × 30 mm expansion-card board envelope. The photo
does not expose the board edge consistently enough to infer component
coordinates. The `normal_pcb.kicad_pcb` file is a placed and routed rev 1.1 board on the
standard 26 x 30 mm envelope; the photo does not verify its component
coordinates.

The ribbon image shows a narrow neck, a diagonal shoulder, and a wide rounded
contact end. In the 1.8× crop of the reference photo, the end is about 550 px
wide and the nearby 2 mm pogo pitch is about 34 px, giving an estimated width
of 32 mm (550 / 34 × 2). The photographed length scales to roughly 38 mm by the
same local comparison. Perspective and the partly obscured perimeter make
these low-confidence estimates (about ±3 mm). The KiCad flex board uses a
32 × 38 mm outline, a 9 mm neck, and a 4.50 mm wide insertion tongue at J6
(with 2-R0.3 tip corners and eight 0.35 × 2.00 mm fingers at 0.50 mm pitch),
with J5 pogo pads and J6 contact fingers routed on one copper layer. The outline is still a
low-confidence shape estimate; these dimensions must not be used to order a
flex circuit.

The enclosure model retains Framework's overall 30 × 32 × 6.8 mm envelope,
1.5 mm side walls, 1.5 mm floor, and adapted rail/latch geometry. The closed
face plate and inboard wall are 0.8 mm so a full 30 mm long PCB fits inside the
cavity. In `reference/fw16-fats1-side.jpeg`, the dual-card
face plate spans about 30 mm from its user-left edge to its right edge. Scaling
the openings against that span gives a USB-C opening centre about 6.3 mm from the
left edge (opening about 9.0 × 3.3 mm) and a USB-A opening centre about 20.5 mm
from the left edge (opening about 14.0 × 5.1 mm). `dual_usb_expansion.scad` uses
those values as photo-scaled estimates (about ±1 mm), not verified connector
cutouts. The underside photo shows the host plug centered at the inboard end, so
the model adds a placeholder host plug there with its tongue extending past the
32 mm card datum; the final plug body, tongue length, and cutout shape must be
checked against the chosen manufacturer drawing. Framework's reference model
puts the PCB standoff bosses at x = 3.7 mm and 26.3 mm, y = 10.5 mm. That y
value is measured from the inboard edge, so it is y = 19.5 mm on a 26 × 30 mm
board, which matches the two M2 holes in Framework's official template board.
An earlier version of this file read y = 10.5 mm from the front edge and moved
the bosses to y = 18 mm to clear the USB-A body. That was wrong: the USB-A
placeholder body ends at y = 14.2 mm, so the official position clears it. The
model and `normal_pcb.kicad_pcb` now use the official hole position: x = 3.7 mm
and 26.3 mm, y = 20.5 mm in card coordinates (19.5 mm from the front edge of the
board). The FPC side slot is at y = 23 mm with a 4.5 mm width (so it spans 23.0 to
27.5 mm in card coordinates), centered near J4 at board y = 24 mm (card
y = 25 mm) and clear of the boss, which ends at y = 22.8 mm. A geometry check
shows no overlap between the shell and the FPC ribbon. The cavity leaves 0.2 mm end clearance and
0.5 mm side clearance around the 26 × 30 mm PCB placeholder. The placeholder
connector bodies pass through the PCB plane, so the PCB has front-edge cutouts
around the USB-C and USB-A bodies (0.2 mm clearance), and an inboard notch
around the host-plug body. The PCB model has no lock-pin hole. The low USB-A
body sits in a pocket in the 1.5 mm floor; the pocket keeps a 0.69 mm bottom
skin.
The USB-A body length uses the 13.8 mm Heling listed value. The illustrative
FPC ribbon starts under the PCB edge at the side-wall slot. With these changes,
the placeholder shell, lid, PCB, connectors, host plug, and FPC have no volume
overlap; the bosses and the FPC ribbon touch the PCB underside at z = 3.05 mm,
which is intended and not an overlap.
The lid is an inset plate sized to the cavity with a 0.25 mm gap. `case.scad`
provides shell/cover/PCB-only exports of that same case model.

The forum author says the metal enclosure slides over the PCB with no fixtures
and is locked only by the expansion-card locking pin. The model's two screw
bosses are therefore extra placeholders, not features of the photographed
build. The host plug placeholder is also shorter (8.5 mm body inside the card
plus a 4.2 mm tongue) than the selected Molex `1054440001` plug body; its
mating depth still needs measurement.

## Rev 1.0 trimmed footprints and remaining fit blocker

The manufacturer drawings were downloaded and read on 2026-12-22. The
resulting footprints are in `fw16freeusba.pretty/` and are attached to the
`normal_pcb` schematic symbols. The untrimmed versions do not fit: they need
about 33.4 mm of width, while the PCB is 26 mm and the cavity is 27 mm. The
rev 1.1 footprints still trim J2 to its two upper-inner shield slots and
remove all four J3 shield slots. This is an unverified design decision; no trimmed sample
or drawing was measured. The 6.3 and 20.5 mm port centres above remain photo
estimates, not dimensioned positions.

## Rev 1.1 footprint corrections (2026-12-27)

The Molex SD-503480-001 drawing was re-read for the J4 connector and the
applicable FPC dimensions. The earlier footprints had two real errors:

- `FPC_Molex_503480-0800` placed the two nail pads on the contact pad row.
  The drawing puts them 2.50 mm toward the cable entry side; the footprint
  and the embedded `J4` copy now follow it. The body and courtyard now match
  the 5.70 x 3.60 mm housing, and `J4` moved to `(20.8, 24.0)` on
  `normal_pcb.kicad_pcb` so the housing clears the mounting hole at
  `(24.3, 19.5)` and its screw head. The affected fan-out tracks and one `GND`
  via were rerouted; DRC passes with 0 violations and 0 unconnected pads.
- `FPC_ContactFingers_8P_0.5mm` and the flex outline used 0.30 x 1.80 mm
  fingers and a 9 mm wide insertion end. The drawing requires 0.35 x 2.00 mm
  exposed conductors (2 mm minimum, starting at the tip), a 4.50 ± 0.05 mm
  wide insertion end with 2-R0.3 corners, and 0.30 ± 0.05 mm total thickness
  including the polyimide stiffener (3 mm minimum length). The footprint,
  `flex_pcb.kicad_pcb` tongue, trace starts, fab notes and schematic notes now
  follow the drawing. `flex_pcb.kicad_dru` lets only the J6 fingers reach the
  insertion edge.

These corrections are still untested on a physical flex sample: verify cable
width, stiffener length, total thickness, bend radius, and connector
insertion before ordering.

## What the sources do not establish

- The forum post gives no board, schematic, or CAD files and no trimmed-shell
  dimensions.
- The photos do not establish USB-C and USB-A connector center coordinates,
  FPC bend radius, pad orientation, cable copper routing, or the enclosure's
  exact internal clearances.
- The chosen FPC path needs to be measured on the target FW16 Mid Plate before
  fixing the tail length or connector orientation.
- The KiCad schematic is a connector-level design. Its USB-C 1:1 pass-
  through follows the open-hardware GoARKS USB-C-thru design, but high-speed
  routing and E-marked-cable behavior are not validated. Its FPC function order
  matches two published reference adapters; the physical orientation is not
  verified. The ESD, choke, and fuse are proposed parts, not the forum
  author's BOM; BOARD_ID is DNP per the BBBSnowball reference.
- These files are routed but not verified on hardware. Confirm trimmed-shell
  fit on samples, the flex orientation and stack-up, USB-C signal integrity,
  and case clearances before ordering boards or parts. See
  `DESIGN_STATUS.md` for the full check list.
