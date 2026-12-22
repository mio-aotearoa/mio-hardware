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
| Molex 503480 flex end | 0.3 mm stiffener and 4.5 mm FPC width at the card end, per the Molex drawing | Molex 503480 drawing; proposed for the flex concept only; not yet designed |
| Pogo pin functions | 1 GND, 2 +5V, 3 USB_DN, 4 BOARD_ID, 5 USB_DP, 6 ~SLEEP, 7 GND, 8 +3V3 | [Framework InputModules README](https://github.com/FrameworkComputer/InputModules/blob/main/README.md); the [cscott SpringAdapter](https://github.com/cscott/ExternalEnclosureFW16) and [BBBSnowball adapter](https://github.com/BBBSnowball/fw16/tree/main/electrical/adapter2) use the same order and leave BOARD_ID unconnected or DNP |
| Proposed USB-A ESD array | ST USBLC6-2SC6, SOT-23-6; pin 1/6 I/O1, pin 2 GND, pin 3/4 I/O2, pin 5 VBUS | [ST USBLC6-2SC6 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) |
| Proposed USB2 common-mode choke | Coilcraft 0805USB-901MLC, 0805 4-pin; 90 Ω at 100 MHz, 500 mA per winding, 0.17 Ω max DCR | [Coilcraft 0805USB datasheet](https://www.coilcraft.com/getmedia/ce4aa2f5-bab8-483b-8648-08c605ae7422/0805usb.pdf) |
| Coilcraft 0805USB land pattern | Pads 0.76 × 0.51 mm; pad centres 1.67 mm horizontal and 0.87 mm vertical; pins 1–2 are the D+ winding, pins 4–3 the D− winding | Coilcraft Document 306-1 recommended land pattern; local footprint `CMC_Coilcraft_0805USB.kicad_mod` |
| Proposed 5 V PTC fuse | Littelfuse 0805L050WR, 0805; 500 mA hold, 1 A trip, 6 V max | [Littelfuse 0805L datasheet](https://www.littelfuse.com/assetdocs/resettable-ptcs-0805l-datasheet?assetguid=3B1FA5DC-24AA-4363-B543-EDB057C2FFFA) and [DigiKey listing](https://www.digikey.com/en/products/detail/littelfuse-inc/0805L050WR/1212822) |
| Official board template | 26 × 30 × 0.8 mm, 0.3 mm corner fillets, two 2.2 mm NPTH M2 holes at x = 1.7 / 24.3 mm and 19.5 mm from the front edge (10.5 mm from the inboard edge) | [Framework Expansion Cards KiCad template board](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Electrical/KiCad_templates/Expansion_Card/Expansion_Card.kicad_pcb) (read from the Edge.Cuts and MountingHole placements) |
| Official host plug part | Molex `1054440001` (tray) / `1054440011` (tape and reel), 22 circuits loaded, 0.50 mm pitch, 0.80 mm PCB, straddle mount, 8.25 mm body width; plug centre at x = 13 mm, body 2 mm from the inboard board edge | [Molex 1054440001 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf) and the Framework template board above |
| Official host plug land pattern | 22 pads 0.38 × 1.00 mm on 0.50 mm pitch, two rows (A1–A12 on the top layer, B1–B12 minus B6/B7 on the bottom layer), two shell pads 0.70 × 1.15 mm at x = ±3.42 mm; shipped with KiCad as `Connector_USB:USB_C_Plug_Molex_105444` | [Framework footprint file](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Electrical/KiCad_templates/Expansion_Card/Expansion_Card.pretty/USB_C_Plug_Molex_105444.kicad_mod) and the installed KiCad 10 library |
| Molex 503480-0800 land pattern | Contact pads 0.70 × 0.30 mm at 0.50 mm pitch, metal-mask opening 0.7 × 0.3 mm, nail pads 1.0 × 0.3 mm, contact span 0.5(N-1) = 3.5 mm and outer span 0.5(N+1) = 4.5 mm for N = 8 | [Molex SD-503480-001 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf) |
| Molex 503480-0800 flex requirement | FPC 0.30 ± 0.05 mm thick, polyimide stiffener 0.3 mm, base film 25 µm, copper 35 µm, insertion depth 1.0 mm; connector body 5.7 × 3.6 mm, 1.0 mm above the board | [Molex SD-503480-001](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf) and [product page](https://www.molex.com/en-us/products/part-detail/5034800800) |
| GCT USB4155-03-C land pattern limits | PCB 0.8–1.0 mm thick; the plug-end layout carries a 6.55 mm minimum clearance dimension; shell stakes 0.90 mm; footprint offered by GCT through SnapEDA and Ultra Librarian, not published as a dimensioned drawing set | [GCT USB4155 drawing sheet 3](https://gct.co/files/drawings/usb4155.pdf) and [product page](https://gct.co/connector/usb4155) |

Amphenol lists `12402075E512A` as USB4 Gen3 (40 Gbit/s) and GCT lists
`USB4155-03-C` as USB 3.2 Gen 2 (10 Gbit/s). The forum author says both USB-C
connectors were selected for 240 W and 40 Gbit/s ratings, but the published
plug rating caps the passive USB-C path at 10 Gbit/s unless a different host
plug is used. Do not claim USB4/40 Gbit/s for this recreation without changing
and validating the host plug and the complete path.

The forum author also says both female receptacles had their outer limbs
trimmed with a Dremel to fit the card. The model's connector bodies are
untrimmed placeholders, so the real trimmed shape and footprint are unknown.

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
selected part. The current concept still uses GCT `USB4155-03-C`, which is
rated at 10 Gbit/s.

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
board). The FPC side slot moved from y = 22 mm to y = 24 mm so the ribbon clears
the boss, which ends at y = 22.8 mm. A geometry check shows no overlap between
the shell and the FPC ribbon. The cavity leaves 0.2 mm end clearance and
0.5 mm side clearance around the 26 × 30 mm PCB placeholder. The placeholder
connector bodies pass through the PCB plane, so the PCB has front-edge cutouts
around the USB-C and USB-A bodies (0.2 mm clearance), an inboard notch around
the host-plug body, and a round clearance hole at the lock-pin position. The
low USB-A body sits in a pocket in the 1.5 mm floor; the pocket keeps a 0.69 mm
bottom skin.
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
plus a 4.2 mm tongue) than the 15.5 mm `USB4155-03-C` body length; its mating
depth still needs measurement.

## What the sources do not establish

- The forum post gives no board, schematic, or CAD files and no trimmed-shell
  dimensions.
- The photos do not establish USB-C and USB-A connector center coordinates,
  FPC bend radius, pad orientation, cable copper routing, or the enclosure's
  exact internal clearances.
- The chosen FPC path needs to be measured on the target FW16 Mid Plate before
  fixing the tail length or connector orientation.
- The KiCad schematic is a connector-level concept only. Its USB-C 1:1 pass-
  through follows the open-hardware GoARKS USB-C-thru design, but high-speed
  routing and E-marked-cable behavior are not validated. Its FPC function order
  matches two published reference adapters, but the physical orientation and
  connector footprint are not verified. The ESD, choke, and fuse are proposed
  parts, not the forum author's BOM; BOARD_ID is DNP per the BBBSnowball
  reference.
- These files are not fabrication-ready. Confirm connector manufacturer
  drawings and trimmed-shell fit, USB-C signal routing, board placement,
  clearances, and flex stackup before ordering parts or boards.
