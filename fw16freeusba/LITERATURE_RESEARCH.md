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

### Reference adapters, USB-C pass-through, and protection parts

- [cscott/ExternalEnclosureFW16 — SpringAdapter](https://github.com/cscott/ExternalEnclosureFW16) — Open-source FW16 Input Module adapter schematic. Pogo pins 1–8 are wired in the Framework order; odd pins 1/3/5/7 go to one 4-pin FPC side and even pins 2/4/6/8 go to the other side in reverse pin order. `BOARD_ID` (pogo 4) is left unconnected, and `~SLEEP` (pogo 6) is unused for this card.
- [BBBSnowball/fw16 — adapter2](https://github.com/BBBSnowball/fw16/tree/main/electrical/adapter2) — Another open-source FW16 adapter. It uses the same pogo pin order (1 GND, 2 +5V, 3 USB_N, 4 BOARD_ID via a DNP resistor, 5 USB_P, 6 SLEEP, 8 +3V3) and a 0.5 mm-pitch 8-pin FPC footprint; its README lists a 0.11 mm flex PCB with a 0.225 mm polyimide stiffener.
- [GoARKS/USB-C-thru](https://github.com/GoARKS/USB-C-thru) — Open-hardware USB-C plug-to-receptacle paddle card. All pins pass straight through, CC1 to CC1 and CC2 to CC2, with VBUS and GND pins tied in groups. This supports the concept's 1:1 USB-C mapping. It does not validate 10 Gbit/s signal integrity or E-marked-cable behavior; test these on the target host.
- [ST USBLC6-2SC6 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) — Low-capacitance USB2 ESD protection array in SOT-23-6. Pins 1 and 6 are I/O1, pins 3 and 4 are I/O2, pin 2 is GND, and pin 5 is VBUS. The schematic uses pins 1/6 for D+ and 3/4 for D−.
- [Coilcraft 0805USB datasheet](https://www.coilcraft.com/getmedia/ce4aa2f5-bab8-483b-8648-08c605ae7422/0805usb.pdf) — 0805 USB2 common-mode choke family. `0805USB-901MLC` is 90 Ω at 100 MHz with 500 mA per-winding RMS current and 0.17 Ω max DCR. The part meets the 500 mA Input Module 5 V limit.
- [Littelfuse 0805L050WR listing](https://www.digikey.com/en/products/detail/littelfuse-inc/0805L050WR/1212822) and [0805L datasheet](https://www.littelfuse.com/assetdocs/resettable-ptcs-0805l-datasheet?assetguid=3B1FA5DC-24AA-4363-B543-EDB057C2FFFA) — 0805 resettable PTC fuse, 500 mA hold, 1 A trip, 6 V max. The schematic proposes it for the USB-A 5 V feed.

These parts are project proposals, not the forum author's bill of materials. The author only mentions "a few cents" of ESD and choke passives.

## Related community project

- [FW-EC-DongleHiderPlus](https://github.com/LeoDJ/FW-EC-DongleHiderPlus) — Open-source Framework Expansion Card that hides a USB receiver internally while providing an external USB-A port. The project includes PCB production files and mechanical STEP files, making it a useful reference for real enclosure and PCB packaging. Its electrical design and mechanical layout differ from this two-port USB-C + USB-A concept.

## What this means for this recreation

- The model now uses the official 30 × 32 × 6.8 mm nominal card envelope. Treat this as a starting envelope and compare the complete official OpenSCAD model before printing or machining.
- The forum build's distinctive feature is the extra USB 2.0 data connection sourced from an unused Input Module interface. The USB-C path is separate, but the listed USB4155-03-C plug's published 10 Gbit/s rating does not substantiate a 40 Gbit/s USB4 path.
- The FPC function order is now supported by three sources: the Framework Input Module pinout, cscott's SpringAdapter, and BBBSnowball's adapter2. Both adapters leave BOARD_ID unconnected or DNP; the proposed schematic does the same.
- USB-C 1:1 pass-through is supported by the GoARKS USB-C-thru open-hardware design. This is a concept reference only: routing, signal integrity, CC/VCONN treatment, and E-marked-cable behavior still need verification.
- The proposed USB-A protection set is ST USBLC6-2SC6, Coilcraft 0805USB-901MLC, and Littelfuse 0805L050WR. These are not the author's parts; verify footprint, ratings, and placement during layout.
- The supplied `dual_usb_expansion.scad` uses the official envelope with 1.5 mm side walls and floor, and adapts the Framework rail/latch profile under its CC BY 4.0 license. It adds a fitting inset lid, standoff bosses at placeholder positions, connector placeholders, PCB cutouts and a floor pocket that clear the connector bodies, and port openings scaled from the side photo. The rail placement and latch-pin clearance, PCB layout, trimmed connector bodies, host-plug geometry, and FPC routing still need measurement and fit verification; it is not ready for fabrication.
- The forum author says both female receptacles had their outer limbs trimmed with a Dremel, and the enclosure slides over the PCB with no fixtures, held only by the locking pin. The FPC exits through a Mid Plate vent and the Slot 1 locking-pin hole.
- The external USB-C receptacle is USB4 Gen3 (40 Gbit/s), but the host plug is rated USB 3.2 Gen 2 (10 Gbit/s). The whole passive USB-C path is therefore limited to 10 Gbit/s unless a different host plug is validated.
- The forum author notes that a custom Mid Plate Cable using the two BergStak connector part numbers is a cleaner path than routing FPC through the vent and locking-pin opening. Pinout, cable stack-up, flex limits, and mechanical clearances still need independent verification.
- A USB-relevant pinout for the Mid Plate connector `10156000-051100LF` is now recorded in `MEASUREMENTS.md`, sourced from the Framework Laptop 16 mainboard interface schematic PDF. It is not continuity-verified.
- UNE `USB402` is recorded as a candidate 40 Gbit/s USB-C host plug (24-pin board-mount, 5 A VBUS). Its drawing and footprint are not verified.
- The Coilcraft 0805USB land pattern (pads 0.76 × 0.51 mm, 1.67 mm / 0.87 mm spacing; windings 1–2 and 4–3) is now captured in `fw16freeusba.pretty/CMC_Coilcraft_0805USB.kicad_mod`.
- The Molex 503480 drawing recommends 0.30 ± 0.05 mm total FPC thickness including a 0.30 mm polyimide stiffener and a 4.5 mm FPC width at the card end; this is proposed for the flex concept only.
- Treat USB-A as USB 2.0 only, as described in the post. Do not infer USB 3.x from the Type-A connector shape.
- The complete build remains unverified. Main blockers are trimmed connector footprints and placement, FPC pad orientation and flex stack-up, Mid Plate cable mapping, high-speed USB-C routing validation, and the host-plug 10 Gbit/s limit. The KiCad schematic is a connector-level concept only; the protection parts are proposals.

## Search terms for further investigation

`Framework Laptop 16 Mid Plate Cable pinout`, `10156000-051100LF footprint`, `Framework Expansion Card PCB template`, `FW16 Input Module USB2 hub schematic`, `UB21F-B011-HLRG23-P datasheet`, `12402075E512A datasheet`, `USB4155-03-C KiCad footprint`, `503480-0800 land pattern`, `trimmed USB-C receptacle footprint FW16`.
