# Framework Laptop Expansion Card Dimensions: Research Framework

## Purpose

Establish the mechanical envelope and evidence needed to design a magnetic charging expansion card for a Framework Laptop. This is a preliminary source review, not a substitute for checking the target laptop and a printed prototype.

## Salvaged connector candidate

The supplied photo matches the separate MacBook MagSafe 3 DC-in board listed by iFixit as replacement part **821-03504** for the 14-inch 2023 MacBook Pro family, including model A2992. iFixit's repair guide shows the receptacle board detaching from the logic board by a press connector and being held to the chassis with two screws. That is a useful load-path precedent: the magnetic receptacle needs a rigid enclosure mount, with its flex carrying signals rather than cable-pull loads. The board's marking is not readable in the supplied photo, so confirm the revision on the actual part before using a pinout or ordering a replacement. The image has no reliable scale; do not infer dimensions from the keyboard.

![User-provided photo of the suspected A2992 MagSafe 3 DC-in board](assets/a2992-magsafe-board-photo.png)

## Research result and design decision

The Framework reference model gives a 30 × 32 × 6.8 mm shell, 1.5 mm walls, a 26 × 30 × 0.8 mm typical PCB, and named rail, USB-C plug, and mounting-boss geometry. Framework's product listing separately gives an overall 38 × 7 × 30 mm size. The native reference model is the stronger fit source because it exposes coordinate-based geometry; the product-page number is an external envelope, not a drawing.

The first package layout keeps the reference shell and boss locations, shortens the custom PCB to **26 × 24 × 0.8 mm**, and reserves the first **6 mm** at the exposed end for the MagSafe board and bezel. The unmeasured donor-board proxy is **26 × 6 × 3.3 mm**. That is a target envelope selected to fit the reference shell's approximate 27 × 3.8 mm internal cross-section with 0.5 mm side clearance and 0.25 mm clearance above/below; it is not a measurement of part 821-03504. If the measured board exceeds this envelope, the current single-card package needs redesign.

The port window proxy is 18 × 4.4 mm. The enclosure is a two-piece tray and lid with a captured front bezel. The reference lid module is explicitly marked incomplete in Framework's source, so Rev 0.1 uses it only to explore package space; latch, fasteners, board capture, and bezel dimensions remain to be designed from measurement.

![Rev 0.1 package layout, in millimetres](../design/magsafe_card_layout.svg)

- [Parametric OpenSCAD assembly](../design/magsafe_card_concept.scad)
- [Design notes and assumptions](../design/README.md)

### Power path finding

Apple documents MagSafe 3 as a cable used with a USB-C power adapter. The MacBook's MagSafe board and the Framework-facing USB-C plug are therefore two different interfaces. Framework's USB-C card documentation describes pass-through behavior and device/slot-dependent charging support; it does not provide a ready-made power converter for this design. The concept requires an independently negotiated USB-C Power Delivery source on the Framework plug side, plus a verified input path from the Apple adapter/cable through the salvaged board. The available sources do not publish a pinout for the donor board's flex or enough detail to assume its output can be wired directly to VBUS.

Keep the electrical design at block level until the exact board/flex revision and source behavior are characterized:

```text
Apple USB-C adapter ── USB-PD ── Apple MagSafe 3 cable
                                      │
                                MagSafe contacts
                                      │
                          821-03504 DC-in board
                                      │ flex: pinout TBD
                 protection / input conversion / USB-PD source
                                      │
                       Framework USB-C plug → laptop
```

### Initial mechanical sketch (not to scale)

**Side section — magnetic receptacle on the card's exposed face**

```text
 Apple MagSafe 3 cable/adapter
               │ snaps on magnetically
               ▼
 outside   ┌── [MagSafe receptacle] ──┐
           │   rigid capture bracket  │  front face / replaceable bezel
           ├──────────────────────────┤
           │ original board + flex ──┼──┐
           │                          │  │
           │ custom PCB: input stage, │  │ flex connector
           │ protection, USB-C PD     │◄─┘
           └───────────────┬──────────┘
                           └── USB-C plug → Framework laptop port
           ═══════════ two-piece card enclosure ═══════════
```

**Exploded enclosure layout**

```text
   ┌──────────────────────────────────────────────┐
   │ Lid: rails/retention geometry and screw posts│
   └──────────────────────────────────────────────┘
                     ↓ close over
   ┌──────────────────────────────────────────────┐
   │ A2992 receptacle board, captured at bezel    │
   │ short supported flex (no sharp fold)         │
   │ custom PCB seated on base standoffs          │
   │ USB-C plug fixed to PCB/base datum           │
   └──────────────────────────────────────────────┘
   Base: front bezel opening + side rails + latch
```

**Top-view PCB zones**

```text
 exposed end                                             laptop end
 ┌───────────────────────────────────────────────────────────────┐
 │ [MagSafe flex connector] [input/protection] [PD source stage] │
 │  keepout for magnet/steel       thermal area     [USB-C plug] │
 └───────────────────────────────────────────────────────────────┘
          board outline and zones are conceptual, not dimensioned
```

The receptacle should be retained by the enclosure or a small bracket, not by solder joints alone: magnetic insertion and cable removal load the port mechanically. A two-piece shell with a replaceable front bezel allows the connector opening to be tuned without changing the rail/latch body. Keep magnets and ferromagnetic hardware away from the custom PCB's sensitive components, and confirm the exact magnetic field/retention arrangement before finalizing the bracket.

### Electrical architecture to investigate

```text
Apple USB-C power adapter → MagSafe 3 cable → salvaged receptacle board
                                                │ flex pinout TBD
                                                ▼
                      input identification / protection / power conversion
                                                │
                                USB-C PD source controller
                                                │
                            card's USB-C plug → Framework laptop
```

Do not connect the MagSafe flex pins directly to the card's USB-C plug or assume the board exposes a simple fixed-voltage pair. Identify the exact board revision and flex pinout, determine how the Apple adapter/cable selects and signals its output, and design a protected USB-C Power Delivery source path for the Framework side. Keep this as an open feasibility item until those interfaces are measured or documented.

### Fit and closure checks

- Measure the donor board, flex tail, connector opening and required bend radius with calipers; obtain the board's own part number from its markings.
- Import or recreate the measured board outline in CAD and compare the full stack against the official card shell and the target laptop slot.
- Reserve room for the magnetic plug to approach and release; check that adjacent ports/cards do not obstruct the cable head.
- Add a positive capture feature around the receptacle and strain relief for the flex. Avoid a tight lid seam pressing directly on the flex or contacts.
- Print a low-cost enclosure fit model first; test insertion, removal, retention, neighboring-card clearance and cable pull before populating the power PCB.
- Define the shell material and any metal inserts deliberately: magnetic attraction, heat, electrical isolation and repeated pull loads affect the closure design.

## Research question

What dimensions and mechanical features constrain a custom Framework Expansion Card, and which dimensions should govern the enclosure and PCB for a magnetic charging design?

## Search and source method

Prioritize Framework's published product specifications and the official `FrameworkComputer/ExpansionCards` reference-design repository. Treat the product page as the published overall specification and the parametric OpenSCAD model as the more detailed mechanical design reference. Record the model/version used when moving from this note to CAD, since the repository may change. Use community measurements only to identify questions for physical verification, not as controlling dimensions.

## Findings

| Item | Published/reference value | Source and interpretation |
| --- | --- | --- |
| Product-listed dimensions | 38 × 7 × 30 mm | Framework's USB-C Expansion Card listing. The page does not label the axes. Treat this as the listed external product envelope, not as a dimensioned drawing. |
| Parametric shell base | 30 × 32 × 6.8 mm | Framework's OpenSCAD reference model (`base = [30.0, 32.0, 6.8]`). This describes its modeled enclosure base. |
| Typical PCB | 26 × 30 × 0.8 mm | Same OpenSCAD model (`pcb = [26.0, 30.0, 0.8]`). |
| PCB vertical placement | `pcb_h = 3.05 mm` | Same model; a model parameter for PCB placement, not a guaranteed component-height allowance. |
| Side wall | 1.5 mm | Same model's default shell side-wall parameter. |
| Rail height | 4.25 mm | Same model, measured to the top of the rail. |
| Boss coordinates | `boss_x = 3.7 mm`, `boss_y = 10.5 mm` | Same model; coordinates are relative to its OpenSCAD axes. Preserve the model's coordinate system when using them. |
| USB-C plug geometry | `usb_c_r = 1.315 mm`; `usb_c_h = 2.2 mm`; width is calculated in the model | Same model. Connector clearance and insertion geometry are part of fit, not just the PCB outline. |

### Reconciling the two overall dimensions

The product page reports 38 × 7 × 30 mm, while the reference enclosure base is 30 × 32 × 6.8 mm. These values come from different representations: one is a short product-spec line with unlabeled axes; the other is a parametric shell model with a defined base and connector geometry. The model's overall length may include the USB-C plug beyond its 32 mm shell dimension, but that interpretation should be checked against the generated CAD geometry before relying on it. Do not silently substitute one value for the other.

For early PCB layout, use the reference-model PCB footprint and placement as starting constraints. For the external envelope, latch, rail, port opening, and slot fit, use the complete official CAD/model and then verify against the exact laptop generation and slot. The 38 × 7 × 30 mm product listing is not enough to reconstruct those features.

## Design implications for a magnetic charging card

1. Keep the proposed custom PCB within 26 × 24 × 0.8 mm for Rev 0.1; the 26 × 30 × 0.8 mm reference PCB uses the same width and thickness but leaves no front-bay allowance for the MagSafe board.
2. Reserve mechanical space for the USB-C plug, rails, latch and shell. The nominal PCB rectangle is not the card's usable internal volume.
3. Treat component-height clearance as unconfirmed. The `pcb_h` value locates the PCB in the model; it does not certify clearance for the charging coil, magnets, shielding, or components.
4. Validate the final assembly in CAD against the official model, then check insertion, retention, neighboring-card clearance, and removal on the intended laptop generation.
5. For a charging design, separately verify electrical limits, thermal behavior, magnetic alignment/retention, and interference with nearby electronics. Mechanical fit alone does not establish safe or functional charging.

## Evidence gaps and verification plan

- Confirm whether the design targets Framework Laptop 13, 16, 12, or another product; do not assume every chassis has identical slot geometry or clearances.
- Download the current official mechanical reference files and inspect the complete assembled geometry, including the USB-C plug projection and latch/rail details.
- Record model commit/date and dimensions derived from CAD, with axes named explicitly (length, width, height).
- Measure an original card and the target laptop slot with calipers; account for shell, coatings, print/process tolerance, and insertion motion.
- Print a nonfunctional fit-check enclosure before committing to the charging PCB or magnets.
- Measure the available internal volume and component clearances in the target design; use a component/coil keepout drawing rather than inferring it from the outside envelope.

## References

1. Framework Computer, [USB-C Expansion Card product page](https://frame.work/products/usb-c-expansion-card). Product specifications list weight and external dimensions.
2. Framework Computer, [ExpansionCards reference-design repository](https://github.com/FrameworkComputer/ExpansionCards). Official documentation and mechanical/electrical design material for custom Expansion Cards.
3. Framework Computer, [parametric OpenSCAD enclosure model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad). Source of the base, PCB, wall, rail, boss and connector parameters transcribed above.
4. Apple, [MagSafe 3 cable and adapter support](https://support.apple.com/en-au/102397). Apple's charging setup uses a USB-C power adapter with a USB-C-to-MagSafe 3 cable.
5. iFixit, [MagSafe 3 DC-In Board, part 821-03504](https://www.ifixit.com/products/macbook-pro-14-inch-m3-magsafe-3-dc-in-board). Replacement-board identification and compatibility listing.
6. iFixit, [MacBook Pro 14-inch (Late 2023, M3) MagSafe port replacement](https://www.ifixit.com/Guide/MacBook%2BPro%2B14-Inch%2BLate%2B2023%2B%28M3%29%2BMagSafe%2BPort%2BReplacement/167784). First-hand repair sequence showing board connector and chassis fasteners.

## Search record

Search terms: `Framework Expansion Card mechanical dimensions`, `FrameworkComputer ExpansionCards OpenSCAD ExpansionCard.scad`, `Framework USB-C Expansion Card dimensions`, `A2992 MagSafe 3 DC-In Board`, and `821-03504 MagSafe 3 DC-In Board`. Checked 19 December 2026. Recheck the live product page and repository before freezing a design because specifications and reference files can change.

Connector identification note: `A2992` was supplied by the user; iFixit's compatible replacement listing supports the MagSafe 3 board identification. The actual donor board's printed revision remains unverified from this photo.
