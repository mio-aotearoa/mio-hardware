# Internet research: FW16 dual USB expansion card

Research notes for recreating the concept in [the Framework Community thread](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437). Links were checked on 2026-12-21. Framework's own CAD and design repositories and connector manufacturer drawings are the most useful starting points for fit and interface details; the forum post remains the source for this particular dual-port build.

## Primary references

### Original concept and build notes

- [Type C + “Free” Type A 2.0 Dual USB Expansion Card Concept — Framework Community](https://community.frame.work/t/type-c-free-type-a-2-0-dual-usb-expansion-card-concept/81437) — Original post, five build photos, assembly approach, connector part numbers, and discussion. The author describes a custom flexible PCB connecting a spare FW16 Input Module USB interface to a USB 2.0 Type-A port alongside a USB-C port. The post reports using 12402075E512A and USB4155-03-C Type-C connectors, UB21F-B011-HLRG23-P Type-A receptacles, and Amphenol 10156000-051100LF / 10156001-051100LF Mid Plate cable connectors. The original author gives no downloadable CAD, PCB source, or full dimensions in the post.

### Framework expansion card mechanics

- [FrameworkComputer/ExpansionCards — reference designs and documentation](https://github.com/FrameworkComputer/ExpansionCards) — Official reference repository for Expansion Card mechanical and electrical design.
- [Parametric OpenSCAD ExpansionCard.scad](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad) — Useful baseline for the 30 × 32 × 6.8 mm envelope, USB-C opening, rail/latch details, PCB placement, bosses, and lid. This project’s `dual_usb_expansion.scad` is currently a simplified visual tray, not a replacement for the official rail geometry.
- [Printable Expansion Card 2D outline](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/Printable/2D/ExpansionCard_Printable_Outline.dxf) — Outline reference for fit checks.
- [USB-C Expansion Card product specifications](https://frame.work/products/usb-c-expansion-card) — Framework product dimensions and supported USB4 / charging / DisplayPort features. Useful for the retained USB-C path; the exact capabilities depend on the laptop slot and implementation.

### Framework Laptop 16 interfaces

- [FrameworkComputer/Framework-Laptop-16](https://github.com/FrameworkComputer/Framework-Laptop-16) — Official documentation repository with external CAD, mainboard resources, and links to Input Modules and Expansion Cards.
- [Framework Laptop 16 CAD files](https://github.com/FrameworkComputer/Framework-Laptop-16) — The repository includes CAD for the laptop with Expansion Bay Shell and Graphics Module. Use these to inspect clearances and the surrounding chassis; they are not the expansion-card enclosure design itself.
- [FrameworkComputer/InputModules](https://github.com/FrameworkComputer/InputModules) — Official mechanical drawings and electrical reference design for FW16 Input Modules. Its pinout documents 5 V, USB D−/D+, board identification, and sleep signals.
- [Framework Laptop 16 connector design deep dive](https://frame.work/blog/framework-laptop-16-deep-dive---connectors) — Framework's explanation of the laptop's module connector systems, including the pogo-pin interface used for hot-swappable Input Modules.
- [Expansion Card slot functionality on Framework Laptop 16 (AMD Ryzen 7040 Series)](https://knowledgebase.frame.work/expansion-card-slot-functionality-on-framework-laptop-16-amd-ryzen-7040-series-rkUjGm7cn) — Official description of slot capabilities. Check the applicable platform and slot before assuming USB4, USB 3, or display support.

### Components and electrical reference

- [Amphenol 12402075E512A USB4 Gen3 USB-C receptacle](https://www.amphenol-cs.com/product/12402075e512a.html) and [customer drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12402075.pdf) — mid-mount receptacle, center height 0.47 mm, 24 pin, shell width 8.94 ± 0.20 mm, 0.8 mm PCB.
- [GCT USB4155-03-C product page](https://gct.co/connector/usb4155) and [drawing](https://gct.co/files/drawings/usb4155.pdf) — USB 3.2 Gen 2 plug, body 15.50 ± 0.30 mm long, 8.25 ± 0.03 mm wide, 2.90 mm profile, edge mount.
- [Heling UB21F-B011-HLRG23-P listing](https://www.lcsc.com/product-detail/C17702063.html) — USB 2.0 Type-A receptacle, recessed SMD, 13.8 mm listed length.
- [Framework InputModules README](https://github.com/FrameworkComputer/InputModules/blob/main/README.md) — pogo pinout, 500 mA 5 V / 100 mA 3.3 V power limits, and BOARD_ID detection resistor table.
- [Amphenol BergStak 0.50 mm self-alignment connector datasheet](https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/datasheet/boardwiretoboard/bwb_bergstak_0_50mm_self_alignment_btb.pdf) — Manufacturer datasheet covering the 50-position 10156000-051100LF receptacle and 10156001-051100LF header. Confirm footprint, mating height, orientation, and pin mapping against the specific cable assembly before designing a replacement cable.
- [Mouser listing: 10156001-051100LF](https://www.mouser.com/ProductDetail/Amphenol-FCI/10156001-051100LF) — Distributor listing with datasheet and ECAD model access.
- [Framework Expansion Card retrofit schematic template](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Electrical/KiCad_templates/Expansion_Card_Retrofit/Expansion_Card_Retrofit.sch) — Reference KiCad schematic for Expansion Card USB-C retrofit wiring.
- [USB4155-03-C connector drawing/datasheet](https://eu.ariat-tech.com/datasheet/65/USB4155-03-C.pdf) — Mechanical and electrical details for one Type-C connector named in the forum post. Verify the exact manufacturer's current datasheet and ratings before selecting a substitute.
- [GCT USB4155 product page](https://gct.co/connector/usb4155) — Manufacturer product-family information. Its USB4155-03-C listing specifies USB 3.2 Gen 2 (10 Gbit/s), which does not establish the 40 Gbit/s capability described in the forum post.

## Related community project

- [FW-EC-DongleHiderPlus](https://github.com/LeoDJ/FW-EC-DongleHiderPlus) — Open-source Framework Expansion Card that hides a USB receiver internally while providing an external USB-A port. The project includes PCB production files and mechanical STEP files, making it a useful reference for real enclosure and PCB packaging. Its electrical design and mechanical layout differ from this two-port USB-C + USB-A concept.

## What this means for this recreation

- The model now uses the official 30 × 32 × 6.8 mm nominal card envelope. Treat this as a starting envelope and compare the complete official OpenSCAD model before printing or machining.
- The forum build's distinctive feature is the extra USB 2.0 data connection sourced from an unused Input Module interface. The USB-C path is separate, but the listed USB4155-03-C plug's published 10 Gbit/s rating does not substantiate a 40 Gbit/s USB4 path.
- The supplied `dual_usb_expansion.scad` uses the official envelope with 1.5 mm side walls and floor, and adapts the Framework rail/latch profile under its CC BY 4.0 license. It adds a fitting inset lid, standoff bosses at placeholder positions, connector placeholders, PCB cutouts and a floor pocket that clear the connector bodies, and port openings scaled from the side photo. The rail placement and latch-pin clearance, PCB layout, trimmed connector bodies, host-plug geometry, and FPC routing still need measurement and fit verification; it is not ready for fabrication.
- The forum author says both female receptacles had their outer limbs trimmed with a Dremel, and the enclosure slides over the PCB with no fixtures, held only by the locking pin. The FPC exits through a Mid Plate vent and the Slot 1 locking-pin hole.
- The external USB-C receptacle is USB4 Gen3 (40 Gbit/s), but the host plug is rated USB 3.2 Gen 2 (10 Gbit/s). The whole passive USB-C path is therefore limited to 10 Gbit/s unless a different host plug is validated.
- The forum author notes that a custom Mid Plate Cable using the two BergStak connector part numbers is a cleaner path than routing FPC through the vent and locking-pin opening. Pinout, cable stack-up, flex limits, and mechanical clearances still need independent verification.
- Treat USB-A as USB 2.0 only, as described in the post. Do not infer USB 3.x from the Type-A connector shape.
- The complete build remains unverified: trimmed connector footprints, connector placement, Mid Plate cable mapping, flex construction, schematic protection parts, and the USB-C speed mismatch need resolution before fabrication. The KiCad schematic is a connector-level concept only.

## Search terms for further investigation

`Framework Laptop 16 Mid Plate Cable pinout`, `10156000-051100LF footprint`, `Framework Expansion Card PCB template`, `FW16 Input Module USB2 hub schematic`, `UB21F-B011-HLRG23-P datasheet`, `12402075E512A datasheet`.
