# MagSafe Expansion Card Concept, Rev 0.1

Open `magsafe_card_concept.scad` with OpenSCAD. The assembly uses Framework's official parametric card shell as the mechanical reference and overlays a shorter custom PCB, a simplified USB-C plug, an FPC route, and a captured MagSafe port-board envelope.

## What the model proposes

- Preserve the Framework shell and rail geometry from the reference model.
- Mount the MacBook MagSafe receptacle at the exposed end, retained by a replaceable bezel rather than PCB solder joints.
- Reserve a 6 mm front zone for the donor-board envelope and a 24 mm long custom PCB behind it.
- Route a short flexible tail from the donor board to the charging/USB-C power-conversion PCB.
- Use Framework's lid module as a starting closure and show it 4 mm exploded in preview. The official source labels this lid implementation incomplete.

## Placeholder dimensions

The donor-board proxy (26 × 6 × 3.3 mm), port opening (18 × 4.4 mm), and FPC (5 × 3 mm) are packaging placeholders only. They are not measurements of the A2992 board. The 3.3 mm thickness is a target that leaves about 0.25 mm clearance above and below inside the reference shell cavity. The actual board dimensions, flex connector, fold radius, connector pinout, and port opening still need measurement or a trustworthy drawing. Update the parameters near the top of the SCAD file before making a fit claim.

The 24 mm PCB length is a first layout proposal that reserves the front 6 mm for the connector board. It retains Framework's reference mounting boss coordinates and uses a 26 × 24 × 0.8 mm outline, shorter than the reference 26 × 30 × 0.8 mm PCB. Component placement and PD power conversion are not designed yet.

## Render

The companion [packaging sketch](magsafe_card_layout.svg) shows the proposed top layout, front aperture, and enclosure cross-section. It is an annotated concept drawing; the donor-board shapes and aperture are placeholders.

The model is a packaging concept, not a print-ready replacement shell. It does not include the custom PCB outline/cutouts, MagSafe contact geometry, verified latch clearances, or electrically characterized circuitry. In OpenSCAD, adjust `explode_lid` to `0` for a closed assembly or set `show_shell` to `false` for a parts view.

`framework_expansion_card_reference.scad` is Framework Computer's 2021 parametric Expansion Card model, retained with its original CC BY 4.0 attribution header. The concept calls its shell and lid modules through OpenSCAD's `use` statement.
