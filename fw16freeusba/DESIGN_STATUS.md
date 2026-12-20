# Design status and fabrication gate

**Status: concept model and mechanical planning only. No supplied PCB or case
file is ready to fabricate.** The source forum post does not include CAD,
Gerbers, a schematic, dimensioned connector positions, or an electrical pinout
for its custom Mid Plate cable.

## Sourced facts

- The forum author describes a Framework Laptop 16 card with a USB-C expansion
  connection and an extra USB 2.0 Type-A port fed from a spare Input Module USB
  interface. The author lists `USB4155-03-C`, `12402075E512A`,
  `UB21F-B011-HLRG23-P`, and `503480-0800` in the parts/BOM discussion.
- GCT's product data for `USB4155-03-C` specifies USB 3.2 Gen 2 (10 Gbit/s).
  The forum post's stated 40 Gbit/s goal is therefore not verified by this
  connector's published rating. The 40 Gbit/s USB-C receptacle cannot by
  itself make the whole passive path a 40 Gbit/s path.
- Framework's Expansion Card reference model gives a nominal 30 × 32 × 6.8 mm
  outer envelope and a 26 × 30 × 0.8 mm PCB envelope. The official template
  establishes the host plug edge geometry for its own Molex 105444 footprint;
  it does not establish the footprint of the forum author's different plug.
- Framework's Input Module footprint has eight 1.5 mm circular pogo pads in a
  2 × 4 arrangement. The official example board maps pads 1–8 to GND, +5V,
  USB_DN, BOARD_ID, USB_DP, ~SLEEP, GND, and +3V3, respectively.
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
  The standoff bosses use placeholder positions at x = 3.7 mm and 26.3 mm,
  y = 18 mm instead of Framework's reference y = 10.5 mm, which sits under the
  USB-A placeholder body. In the placeholder layout the parts have no volume
  overlap; bosses and the FPC ribbon touch the PCB underside. Port positions,
  connector bodies, board placement, boss positions, plug geometry, and flex
  path are still estimates.
- `normal_pcb.kicad_pcb` records the standard board envelope only. It has no
  connector footprints, net assignments, or routed copper.
- `flex_pcb.kicad_pcb` records a low-confidence photo-derived perimeter only.
  It has no copper, pogo lands, stiffener definition, or connector footprint.
- `MEASUREMENTS.md` separates sourced envelope dimensions from photo estimates.

No connectivity or successful USB operation is represented by these PCB files.

## Unknowns blocking a working build

1. **Laptop-side flex interface:** exact FW16 Mid Plate connector location,
   orientation, pin numbering, cable part/revision, and continuity from the
   selected spare hub port to that connector.
2. **Flex geometry:** contact orientation, copper layer count and stack-up,
   stiffener dimensions/thickness, bend radius, tail length, and routing path
   around the actual Mid Plate and latch. The 32 × 38 mm estimate in
   `MEASUREMENTS.md` is from a perspective photo and is not a production size.
3. **Rigid-board placement:** exact USB-C host plug variant/footprint and
   insertion depth, plus X/Y/Z position and orientation of the USB-C and USB-A
   receptacles relative to the card datum. The BOM part names alone do not
   establish these coordinates. The placeholder layout moves the bosses to
   y = 18 mm and cuts PCB edge openings for both receptacle bodies so the parts
   do not overlap. A real board still needs the actual connector footprints,
   required board cutouts (or mid-mount connectors), and final boss positions
   resolved together from manufacturer drawings.
4. **Electrical implementation:** verified USB-C plug-to-receptacle pin map,
   CC/VCONN and shield treatment, USB2 D+/D− path, USB-A 5 V source and current
   limit, ESD protection, and a plug/receptacle pair plus routing stack-up
   qualified for the intended speed. In particular, replace or validate the
   cited 10 Gbit/s host plug before claiming USB4 or 40 Gbit/s support.
5. **Mechanical retention:** enclosure wall and rail clearances, connector
   shell support, flex strain relief, and latch-pin clearance on the target
   laptop revision.

## Measurements and checks required

1. Obtain or measure the exact laptop Mid Plate cable and connector mating
   faces. Record pin 1, all eight pogo-pad correspondences, cable orientation,
   available bend path, and chassis clearances. Confirm the selected interface
   is an unused hub port on the target configuration.
2. Obtain manufacturer drawings/footprints for all three port connectors and
   the 8-position flex connector. Measure their actual bodies against the
   original photos and the 30 × 32 × 6.8 mm card datum.
3. Measure connector opening centers and heights from a physical reference
   card or a dimensioned Framework drawing. Verify the PCB, connector shells,
   and case together in a nonconductive fit mock-up before ordering metal.
4. Resolve the schematic and power budget from verified pinouts. Check USB-C
   role and CC behavior, 5 V source protection, ESD, and the USB4-capable path
   with the connector manufacturers' routing requirements.
5. After design release, run KiCad DRC and inspect Gerber/drill outputs; then
   check unpowered continuity and shorts before fitting. Test USB-A USB2
   enumeration, and separately test USB-C charging, data, and display behavior
   in the intended FW16 slot. Passing one test does not establish the others.

## References

- [Original community concept and BOM](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437)
- [Framework Expansion Cards repository and board template](https://github.com/FrameworkComputer/ExpansionCards)
- [Framework InputModules repository and pogo footprint](https://github.com/FrameworkComputer/InputModules)
- [Amphenol FCI 0.50 mm BergStak product family](https://www.amphenol-cs.com/product-series/bergstak-0-50mm.html)
- [USB4155-03-C reference drawing link collected in the literature notes](https://eu.ariat-tech.com/datasheet/65/USB4155-03-C.pdf)
- [GCT USB-C connector product family](https://gct.co/connector/usb4155)
- Additional source links and caveats: [`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md)
