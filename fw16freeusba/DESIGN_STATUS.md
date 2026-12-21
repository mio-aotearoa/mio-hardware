# Design status and fabrication gate

**Status: concept model and mechanical planning only. No supplied PCB, case,
or schematic file is ready to fabricate.** The source forum post does not
include CAD, Gerbers, a schematic, dimensioned connector positions, or an
electrical pinout for its custom Mid Plate cable. The author reports a working
prototype, but the design is not published.

## Sourced facts

- The forum author describes a Framework Laptop 16 card with a USB-C expansion
  connection and an extra USB 2.0 Type-A port fed from a spare Input Module USB
  interface. The author lists `USB4155-03-C`, `12402075E512A`,
  `UB21F-B011-HLRG23-P`, and `503480-0800` in the parts/BOM discussion.
- Amphenol lists `12402075E512A` as a USB4 Gen3 (40 Gbit/s) mid-mount USB-C
  receptacle with 0.47 mm center height. GCT lists `USB4155-03-C` as a USB 3.2
  Gen 2 (10 Gbit/s) edge-mount USB-C plug. The forum author says both USB-C
  connectors were selected for 240 W and 40 Gbit/s ratings, but the published
  plug rating limits the passive USB-C path to 10 Gbit/s unless a different
  host plug is used.
- The USB-A part is a Heling `UB21F-B011-HLRG23-P` USB 2.0 recessed SMD
  receptacle with 13.8 mm listed length; `503480-0800` is an 8-position,
  0.5 mm pitch Molex FPC connector. The author says both female receptacles
  had their outer limbs trimmed with a Dremel to fit the card.
- The author reports using ESD and choke passives, but gives no part numbers,
  values, or netlist.
- Framework's Expansion Card reference model gives a nominal 30 × 32 × 6.8 mm
  outer envelope, 1.5 mm side walls and floor, 0.5 mm PCB gap, and a
  26 × 30 × 0.8 mm PCB envelope. The official template establishes the host
  plug edge geometry for its own Molex 105444 footprint; it does not establish
  the footprint of the forum author's different plug.
- Framework's Input Module footprint has eight 1.5 mm circular pogo pads in a
  2 × 4 arrangement. The official example board maps pads 1–8 to GND, +5V,
  USB_DN, BOARD_ID, USB_DP, ~SLEEP, GND, and +3V3, respectively. Each Input
  Module supports up to 500 mA on 5 V and 100 mA on 3.3 V. USB is enabled on
  any connector regardless of module type, but the EC uses the BOARD_ID
  pulldown resistor for module detection and power sequencing.
- The author says the enclosure slides over the PCB with no fixtures and is
  locked only by the expansion-card locking pin. The FPC passes through a Mid
  Plate vent and out through the Slot 1 locking-pin hole.
- The forum author names Amphenol FCI `10156000-051100LF` and
  `10156001-051100LF` as Mid Plate cable connector parts, and says a custom
  Mid Plate cable would be cleaner than the photographed FPC route.

These facts describe the cited reference designs and forum build. They do not
prove that a custom cable can mate safely at a particular orientation or that
the pictured connectors fit the current CAD model.

## Current files

- `dual_usb_expansion.scad` and `case.scad` are visual/mechanical studies.
  They include the adapted Framework rail/latch profile, an inset lid with
  0.25 mm cavity clearance, standoff bosses at placeholder positions,
  connector and inboard host-plug placeholders, and port openings scaled from
  the side photo. The PCB placeholder clears the cavity walls, the
  USB-C and USB-A bodies (front-edge cutouts), the host-plug body (inboard
  notch), and the lock-pin hole; the FPC placeholder starts under the PCB edge.
  The model uses Framework's 1.5 mm side walls and floor, plus a floor pocket
  under the low USB-A body. The standoff bosses use placeholder positions at
  x = 3.7 mm and 26.3 mm, y = 18 mm instead of Framework's reference y = 10.5 mm,
  which sits under the USB-A placeholder body. The photographed prototype has
  no PCB fixtures, so the bosses are extra placeholders. In the placeholder
  layout the parts have no volume overlap; bosses and the FPC ribbon touch the
  PCB underside. Port positions, connector bodies, board placement, boss
  positions, plug geometry, and flex path are still estimates.
- `normal_pcb.kicad_pcb` now follows the SCAD PCB placeholder outline (front
  cutouts, inboard notch, boss holes, lock-pin hole) with 0 DRC violations, but
  it has no connector footprints, copper, or routing. `normal_pcb.kicad_pro` and
  `normal_pcb.kicad_sch` add a connector-level concept schematic. The schematic
  draws the USB-C plug to receptacle pins 1:1 and assumes the FPC pin order
  follows the Input Module pogo table; those are unverified assumptions. It
  includes TBD placeholders for the choke, ESD array, 5 V fuse, and BOARD_ID
  resistor.
- `flex_pcb.kicad_pcb` records a low-confidence photo-derived perimeter only.
  It has no copper, pogo lands, stiffener definition, or connector footprint.
  `flex_pcb.kicad_pro` and `flex_pcb.kicad_sch` add a straight 1:1 8-net
  placeholder schematic with pad orientation unverified.
- `MEASUREMENTS.md` separates sourced dimensions from photo estimates.

No connectivity or successful USB operation is represented by these schematic
or PCB files. They are planning documents only.

## Unknowns blocking a working build

1. **Laptop-side flex interface:** exact FW16 Mid Plate connector location,
   orientation, pin numbering, cable part/revision, and continuity from the
   selected spare hub port to that connector.
2. **Flex geometry:** contact orientation, copper layer count and stack-up,
   stiffener dimensions/thickness, bend radius, tail length, and routing path
   around the actual Mid Plate and latch. The 32 × 38 mm estimate in
   `MEASUREMENTS.md` is from a perspective photo and is not a production size.
3. **Rigid-board placement:** exact trimmed-shell dimensions and footprints
   for the USB-C receptacle and USB-A receptacle, exact USB-C host plug
   footprint and insertion depth, plus X/Y/Z position and orientation of the
   connectors relative to the card datum. The BOM part names alone do not
   establish these coordinates. The placeholder layout moves the bosses to
   y = 18 mm and cuts PCB edge openings for both receptacle bodies so the parts
   do not overlap. A real board still needs the actual connector footprints,
   required board cutouts (or mid-mount connectors), and final retention layout
   resolved together from manufacturer drawings and trimmed samples.
4. **Electrical implementation:** verified USB-C plug-to-receptacle pin map,
   CC/VCONN and shield treatment, USB2 D+/D− path, USB-A 5 V source and current
   limit, ESD/choke/fuse part selection, BOARD_ID resistor value, and a
   plug/receptacle pair plus routing stack-up qualified for the intended speed.
   In particular, replace or validate the cited 10 Gbit/s host plug before
   claiming USB4 or 40 Gbit/s support. The schematic's 1:1 USB-C wiring is a
   placeholder, not a released netlist.
5. **Flex interface mapping:** verify the 503480-0800 pin order and which pogo
   pads the custom FPC uses. The schematic assumes FPC pins 1–8 match Input
   Module pogo pads 1–8 in order.
6. **Mechanical retention:** enclosure wall and rail clearances, connector
   shell support, flex strain relief, trimmed-shell fit, and latch-pin clearance
   on the target laptop revision. The photographed build has no PCB screws, so
   the model's bosses must be removed or justified before printing or machining.

## Measurements and checks required

1. Obtain or measure the exact laptop Mid Plate cable and connector mating
   faces. Record pin 1, all eight pogo-pad correspondences, cable orientation,
   available bend path, and chassis clearances. Confirm the selected interface
   is an unused hub port on the target configuration.
2. Obtain manufacturer drawings/footprints for all three port connectors and
   the 8-position flex connector, and measure trimmed receptacle samples.
   Measure their actual bodies against the original photos and the
   30 × 32 × 6.8 mm card datum.
3. Measure connector opening centers and heights from a physical reference
   card or a dimensioned Framework drawing. Verify the PCB, connector shells,
   and case together in a nonconductive fit mock-up before ordering metal.
4. Replace the concept schematic with a verified netlist and power budget.
   Check USB-C role, pass-through lane mapping, CC/VBUS protection, 5 V source
   protection (500 mA Input Module limit), ESD, choke, BOARD_ID, and the
   USB4-capable path with the connector manufacturers' routing requirements.
5. After design release, run KiCad DRC and inspect Gerber/drill outputs; then
   check unpowered continuity and shorts before fitting. Test USB-A USB2
   enumeration, and separately test USB-C charging, data, and display behavior
   in the intended FW16 slot. Passing one test does not establish the others.

## References

- [Original community concept and BOM](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437)
- [Framework Expansion Cards repository and board template](https://github.com/FrameworkComputer/ExpansionCards)
- [Framework InputModules repository and pogo footprint](https://github.com/FrameworkComputer/InputModules)
- [Amphenol 12402075E512A USB4 Gen3 USB-C receptacle](https://www.amphenol-cs.com/product/12402075e512a.html) and [drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402075.pdf)
- [Amphenol FCI 0.50 mm BergStak product family](https://www.amphenol-cs.com/product-series/bergstak-0-50mm.html)
- [GCT USB4155-03-C product page](https://gct.co/connector/usb4155) and [drawing](https://gct.co/files/drawings/usb4155.pdf)
- [Heling UB21F-B011-HLRG23-P listing](https://www.lcsc.com/product-detail/C17702063.html)
- [Framework Input Modules README and pinout](https://github.com/FrameworkComputer/InputModules/blob/main/README.md)
- Additional source links and caveats: [`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md)
