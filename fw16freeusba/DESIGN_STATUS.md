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
  values, or netlist. This project proposes ST `USBLC6-2SC6` (SOT-23-6 USB2
  ESD array), Coilcraft `0805USB-901MLC` (0805 4-pin common-mode choke, 90 Ω at
  100 MHz, 500 mA per winding), and Littelfuse `0805L050WR` (0805 PTC fuse,
  500 mA hold, 1 A trip). These are proposed parts, not the author's BOM.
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
  pulldown resistor for module detection and power sequencing. The cscott
  `SpringAdapter` and BBBSnowball `adapter2` reference adapters both map pogo
  pins 1–8 in this order and leave the BOARD_ID resistor unconnected or DNP.
  The proposed schematic follows that practice and marks R1 DNP.
- The author says the enclosure slides over the PCB with no fixtures and is
  locked only by the expansion-card locking pin. The FPC passes through a Mid
  Plate vent and out through the Slot 1 locking-pin hole.
- The forum author names Amphenol FCI `10156000-051100LF` and
  `10156001-051100LF` as Mid Plate cable connector parts, and says a custom
  Mid Plate cable would be cleaner than the photographed FPC route.
- The Framework Laptop 16 mainboard interface schematic PDF gives a pinout for
  the Mid Plate connector `10156000-051100LF` (34 positions). USB-relevant
  pins are HUB_A USB20 P4/N4 on 2/4, P3/N3 on 8/10 and 20/22, P2/N2 on
  26/28; HUB_B USB20 P2/N2 on 14/16; +5V_SW on 27/29/31/33; +3V_SW on
  32/34; +5VALW_MUX on 25; GND on 6/12/18/24/30/11/21. This is a sourced
  reading, not a continuity-verified mapping.
- UNE `USB402` is a candidate 24-pin board-mount USB-C plug rated for 5 A
  VBUS and 40 Gbit/s. Its drawing and footprint are not verified, so it is not
  a selected part; the concept still uses GCT `USB4155-03-C` at 10 Gbit/s.
- The Coilcraft `0805USB` land pattern uses 0.76 × 0.51 mm pads with 1.67 mm
  horizontal and 0.87 mm vertical centre spacing. The D+ winding is pins 1–2
  and the D− winding is pins 4–3. This corrected an earlier wrong choke
  pairing; the local footprint is `CMC_Coilcraft_0805USB.kicad_mod`.
- The Molex 503480 drawing recommends a 0.3 mm stiffener and 4.5 mm FPC width
  at the card end. This is proposed for the flex concept only and is not yet
  designed.
- The GoARKS `USB-C-thru` open-hardware paddle card wires a USB-C plug to a
  receptacle straight through, including CC1 to CC1 and CC2 to CC2. That
  supports the 1:1 USB-C concept here. It does not prove signal integrity at
  10 Gbit/s, E-marked-cable compatibility, or 240 W operation.

These facts describe the cited reference designs and forum build. They do not
prove that a custom cable can mate safely at a particular orientation or that
the pictured connectors fit the current CAD model.

## Host plug: use the official Framework part

Framework's own Expansion Card template uses Molex `1054440001` as the host
plug, on a 0.8 mm, 26 × 30 mm board. The part is 22 circuits, 0.50 mm pitch,
straddle mount, 0.80 mm PCB, and Molex rates the series for USB 3.2 Gen 2
(10 Gbit/s). The plug carries one USB 2.0 pair (B6 and B7 are not loaded), so a
USB 2.0 path is the honest rating for the USB-C port on this card. KiCad ships
the matching land pattern as `Connector_USB:USB_C_Plug_Molex_105444`, and
Framework publishes the same footprint in their template library.

The concept currently names GCT `USB4155-03-C`. That part has no published land
pattern dimension set (GCT sends it through SnapEDA and Ultra Librarian), needs a
0.8–1.0 mm board, and its 6.55 mm minimum panel clearance at the plug end is
not checked against this card. Recommendation: switch the host plug to Molex
`1054440001`. That removes a whole unverified land pattern and gives a known
plug datum: centred at x = 13 mm, body 2 mm from the inboard board edge.

The official template also fixes the board datums used here: 0.3 mm corner
fillets, and two 2.2 mm M2 holes at x = 1.7 mm and 24.3 mm, 19.5 mm from the
front edge. `normal_pcb.kicad_pcb` and `dual_usb_expansion.scad` now use those
hole positions.

One outline item is still open: the USB-A body cutout ends 0.6 mm short of the
right board edge, which leaves a 0.6 mm bridge of PCB beside the connector. A
real board must either widen that cutout to the edge or move the connector so
the bridge is at least 1.5 mm.

## Current files

- `dual_usb_expansion.scad` and `case.scad` are visual/mechanical studies.
  They include the adapted Framework rail/latch profile, an inset lid with
  0.25 mm cavity clearance, standoff bosses at the official hole positions,
  connector and inboard host-plug placeholders, and port openings scaled from
  the side photo. The PCB placeholder clears the cavity walls, the
  USB-C and USB-A bodies (front-edge cutouts), the host-plug body (inboard
  notch), and the lock-pin hole; the FPC placeholder starts under the PCB edge.
  The model uses Framework's 1.5 mm side walls and floor, plus a floor pocket
  under the low USB-A body. The standoff bosses use Framework's official hole
  position: x = 3.7 mm and 26.3 mm, 10.5 mm from the inboard edge (y = 20.5 mm
  in card coordinates). Framework's reference y = 10.5 mm is measured from the
  inboard edge, so it matches the 19.5 mm hole offset in their template board.
  The FPC side slot moved to y = 24 mm so the ribbon clears the boss; a
  geometry check shows no shell/ribbon overlap. The photographed prototype has
  no PCB fixtures, so the bosses are extra, and must be kept or removed as a
  design decision. In the placeholder layout the parts have no volume overlap;
  the bosses touch the PCB underside. Port positions, connector bodies, board
  placement, boss positions, plug geometry, and flex path are still estimates.
- `normal_pcb.kicad_pcb` follows the SCAD PCB placeholder outline (front
  cutouts, inboard notch, boss holes, lock-pin hole) with 0 DRC violations, but
  it has no connector footprints, copper, or routing. `normal_pcb.kicad_pro` and
  `normal_pcb.kicad_sch` add a connector-level concept schematic. The schematic
  draws the USB-C plug to receptacle pins 1:1 (GoARKS reference), uses the
  Framework pogo function order (cscott and BBBSnowball reference adapters),
  marks BOARD_ID R1 DNP, and uses the proposed parts above. It still lacks
  connector footprints and placement and is not a released netlist.
- `flex_pcb.kicad_pcb` records a low-confidence photo-derived perimeter only.
  It has no copper, pogo lands, stiffener definition, or connector footprint.
  `flex_pcb.kicad_pro` and `flex_pcb.kicad_sch` add a straight 8-net placeholder
  schematic using the same pogo function order; physical pad orientation and
  connector pin 1 are unverified.
- `fp-lib-table` and `fw16freeusba.pretty/` add a project footprint library.
  It contains a local Coilcraft 0805USB land pattern and a copy of the
  Framework `PogoPads_2x4_P2.0mm` footprint. L1 and flex J5 reference them.
  J1 can use the stock `Connector_USB:USB_C_Plug_Molex_105444` footprint.
  J2–J4 and J6 still need trimmed-shell drawings and verified land patterns.
- `MEASUREMENTS.md` separates sourced dimensions from photo estimates.

No connectivity or successful USB operation is represented by these schematic
or PCB files. They are planning documents only. `make fab` enforces this: it
stops on a board without footprints unless `FORCE=1` is given.

## Release gate and tooling

`Makefile` is the release gate. `make check` runs KiCad ERC and DRC on both
boards (with schematic parity) and exports the OpenSCAD models as STL. `make fab`
exports Gerbers, drill files and schematic PDFs, but it refuses to run while a
board has no footprints. Outputs go to `build/`, which is git-ignored.

Last verified run: ERC and DRC report 0 violations on both boards, and the
SCAD models export as STL. These passes only show that the empty placeholder
outlines are legal geometry. They do not show that any board works, because the
boards have no footprints, copper, or routing.

Before a design is called production-ready, all of the following must be true:

1. Every connector and passive has a sourced, verified footprint placed on the
   board, and the board outline matches the trimmed shells.
2. The netlist is complete and routed, and `make check` passes with the parts
   placed.
3. The schematic and PCB have a release revision and date, not `concept`.
4. A physical fit mock-up matches the model, and the flex cable is measured on
   the target laptop.
5. `make fab` runs on real boards and the outputs pass a fab-house DFM review.

## Unknowns blocking a working build

1. **Laptop-side flex interface:** exact FW16 Mid Plate connector location,
   orientation, pin numbering, cable part/revision, and continuity from the
   selected spare hub port to that connector.
2. **Flex geometry:** contact orientation, copper layer count and stack-up,
   stiffener dimensions/thickness, bend radius, tail length, and routing path
   around the actual Mid Plate and latch. The 32 × 38 mm estimate in
   `MEASUREMENTS.md` is from a perspective photo and is not a production size.
3. **Rigid-board placement:** exact trimmed-shell dimensions and footprints
   for the USB-C receptacle and USB-A receptacle, plus the position and
   orientation of the connectors relative to the card datum. The host plug
   footprint is no longer a blocker if the Molex `1054440001` swap above is
   taken: its land pattern is official and its datum is known. Untrimmed
   receptacle footprints can be sourced from distributor/EDA libraries (EasyEDA
   or UltraLibrarian for `USB4155-03-C`; EasyEDA for `UB21F-B011-HLRG23-P`), but the Dremel-trimmed
   shell shape and the resulting pad/keepout changes are not published. The
   placeholder layout keeps the official hole position and cuts PCB edge openings
   for both receptacle bodies so the parts do not overlap. A real board still
   needs trimmed samples, actual footprints, required board cutouts, and final
   retention layout resolved together.
4. **Electrical layout and validation:** USB2 D+/D− routing through the choke
   and ESD array, CC/VCONN and shield treatment, VBUS distribution, fuse and
   ESD placement, high-speed USB-C routing stack-up, and a plug/receptacle pair
   qualified for the intended speed. The 1:1 USB-C pin map follows GoARKS
   `USB-C-thru`, but high-speed signal integrity and E-marked-cable behavior
   are not tested. Replace or validate the cited 10 Gbit/s host plug before
   claiming USB4 or 40 Gbit/s support. The protection parts are proposals and
   need footprint/rating review. The schematic is not a released netlist.
5. **Flex interface mapping:** verify the 503480-0800 pin 1 orientation, FPC
   pad orientation, and which pogo pads the custom FPC uses. The pogo function
   order is supported by the Framework pin map and two reference adapters, but
   the physical mapping on the target Mid Plate still needs a continuity check.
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
4. Turn the concept schematic into a routed layout and power budget with
   verified footprints. Check USB-C role, pass-through lane mapping, CC/VBUS
   protection, 5 V source protection (500 mA Input Module limit), ESD, choke,
   BOARD_ID DNP, and the USB4-capable path with the connector manufacturers'
   routing requirements.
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
- [cscott ExternalEnclosureFW16 SpringAdapter schematic](https://github.com/cscott/ExternalEnclosureFW16) and [BBBSnowball FW16 adapter2 schematic](https://github.com/BBBSnowball/fw16/tree/main/electrical/adapter2)
- [GoARKS USB-C-thru open-hardware USB-C paddle card](https://github.com/GoARKS/USB-C-thru)
- [ST USBLC6-2SC6 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf), [Coilcraft 0805USB datasheet](https://www.coilcraft.com/getmedia/ce4aa2f5-bab8-483b-8648-08c605ae7422/0805usb.pdf), and [Littelfuse 0805L050WR listing](https://www.digikey.com/en/products/detail/littelfuse-inc/0805L050WR/1212822)
- Additional source links and caveats: [`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md)
