# Framework Laptop Expansion Card Dimensions: Research Framework

## Purpose

Establish the mechanical envelope and evidence needed to design a magnetic charging expansion card for a Framework Laptop. This is a preliminary source review, not a substitute for checking the target laptop and a printed prototype.

## Salvaged connector candidate

The supplied photos match a MacBook MagSafe 3 DC-in board. Earlier notes identified the likely replacement part as iFixit **821-03504**, used on 14-inch and 16-inch MacBook Pro models from 2021 through 2023, including A2992. iFixit's repair guides show the receptacle board detaching from the logic board by a press connector and being held to the chassis with two screws, plus two set screws. That is a useful load-path precedent: the magnetic receptacle needs a rigid enclosure mount, with its flex carrying signals rather than cable-pull loads. The board marking is still not readable, so confirm the revision on the actual part before using a pinout or ordering a replacement.

The first keyboard photo has no reliable scale. Two later photos include a Framework USB-C card box with the card's USB-C plug visible, which gives a usable but imperfect scale. Photo estimates are recorded in [photo measurements](photo-measurements.md). The remeasurement puts the metal body width near 25 mm and the full flange-to-rear projection near 16–17 mm. The [Rev 0.4 fit-check](../design/README.md#rev-04-fit-check) uses these as study dimensions pending calipers.

![User-provided photo of the suspected A2992 MagSafe 3 DC-in board](assets/a2992-magsafe-board-photo.png)

![Top view of the MagSafe board beside a Framework USB-C card box](assets/magsafe-board-top-with-usb-c-box.png)

![Face view of the MagSafe receptacle beside a Framework USB-C card box](assets/magsafe-receptacle-face-with-usb-c-box.png)

## Research result and design decision

The Framework reference model gives a 30 × 32 × 6.8 mm shell, 1.5 mm walls, a 26 × 30 × 0.8 mm typical PCB, and named rail, USB-C plug, and mounting-boss geometry. Framework's product listing separately gives an overall 38 × 7 × 30 mm size. The native reference model is the stronger fit source because it exposes coordinate-based geometry; the product-page number is an external envelope, not a drawing.

Rev 0.1 kept the reference shell and boss locations, shortened the custom PCB to **26 × 24 × 0.8 mm**, and reserved the first **6 mm** at the exposed end for the MagSafe board and bezel. That layout used an open front. A MagSafe receptacle needs a closed front wall, and Framework's reference shell uses a **1.5 mm** wall. With that wall in place, a 6 mm donor bay and a 24 mm PCB no longer both fit in the remaining internal length.

Rev 0.2 closed the front wall and kept the unmeasured 26 × 6 mm donor proxy. Photo estimates then showed a deeper board, so the Rev 0.3 fit-check used the following study values:

- Front wall: 1.5 mm, with a generous trial opening of **20.0 × 5.2 mm**.
- Donor-board proxy: photo-estimate study envelope of **25.0 × 12.0 × 3.3 mm**.
- Custom PCB: **26 × 16.4 × 0.8 mm**, with bosses moved to `y = 17.1 mm` because the stock `y = 10.5 mm` bosses collide with the deeper bay. The USB-C end has two **0.8 × 4.0 mm** corner notches to clear the shell latch ribs.
- Cavity height under the reference lid: **3.8 mm**. The 3.3 mm donor proxy sits on a **0.25 mm seat** on the cavity floor, so it stays centred with 0.25 mm to the lid above. Only 1.45 mm sits above the PCB for components.

These Rev 0.3 sizes are photo-derived study values, not caliper measurements. See [package Rev 0.3](package-rev-0.3.md). A receptacle face near the 28 mm photo estimate would be wider than the 27 mm cavity. Rev 0.4 adds 5 mm at the exposed end to accommodate the full donor projection while preserving the laptop-side geometry and the 16.4 mm main-board depth. The reference lid module is still marked incomplete in Framework's source.

Unofficial connector listings describe a MagSafe 3 receptacle around 14.2 mm wide and 3.3 mm tall, and a cable plug around 13.2 mm wide and 4.5 mm thick. Those figures are not used as controlling dimensions. They do show why height is the tight axis: a 3.3 mm receptacle already consumes most of the 3.8 mm cavity.

![Rev 0.3 fit-check layout, in millimetres](../design/magsafe_card_layout.svg)

- [Parametric OpenSCAD assembly](../design/magsafe_card_concept.scad)
- [Rev 0.4 printable fit-check](../design/magsafe_fit_check.scad)
- [Design notes and assumptions](../design/README.md)
- [Measurement checklist](measurement-checklist.md)
- [Photo measurements](photo-measurements.md)
- [Package Rev 0.3](package-rev-0.3.md)

### Power path finding

Apple documents MagSafe 3 as a cable used with a USB-C power adapter. The MacBook's MagSafe board and the Framework-facing USB-C plug are therefore two different interfaces. Framework's USB-C card is a passive pass-through; it does not convert MagSafe power into a USB-C PD source. Public MagSafe 3 reports describe a five-contact magnetic interface with a centre sense line, while USB-PD occurs on the USB-C end of Apple's cable. The available sources still do not publish a pinout for the donor board's flex, so its output cannot be assumed to be a simple VBUS pair. See [power-path notes](power-path.md).

Keep the electrical design at block level until the exact board/flex revision and source behavior are characterized:

```text
Apple USB-C adapter ── USB-PD ── Apple MagSafe 3 cable
                                      │
                                MagSafe contacts
                                      │
                          Apple MagSafe receptacle and flange
                                      │ custom direct-solder interconnect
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
           │ receptacle + custom flex ┼──┐
           │                          │  │
           │ custom PCB: input stage, │  │ J1 solder lands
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
   │ short supported custom flex                │
   │ custom PCB seated on base standoffs          │
   │ USB-C plug fixed to PCB/base datum           │
   └──────────────────────────────────────────────┘
   Base: front bezel opening + side rails + latch
```

**Top-view PCB zones**

```text
 exposed end                                             laptop end
 ┌───────────────────────────────────────────────────────────────┐
 │ [J1 donor solder lands] [input/protection] [PD source stage] │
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
| Typical PCB, OpenSCAD | 26 × 30 × 0.8 mm | Same OpenSCAD model (`pcb = [26.0, 30.0, 0.8]`). |
| Printable PCB drawing | 26.05 ± 0.20 × 29.70 ± 0.20 × 0.80 ± 0.08 mm | Framework `ExpansionCard_Printable_M2.pdf`. Hole diameter 2.20 mm, hole spacing 22.60 mm, hole inset about 1.73 mm from the long edge, USB-C plug Molex 105444-0011. |
| Retrofit PCB drawing | 24.00 ± 0.20 mm wide, 26.90 ± 0.20 mm long, 0.90 ± 0.10 mm thick | Framework `ExpansionCard_Retrofit.pdf`. This outline is for reuse inside existing Framework card shells, not for the printable OpenSCAD enclosure. |
| KiCad printable template | 26.0 × 30.0 mm outline, 2.2 mm holes | Framework `Expansion_Card.kicad_pcb`. Hole centres are 1.7 mm from the side edges and 10.5 mm from the exposed-end edge (19.5 mm from the inboard USB-C-plug end), matching OpenSCAD `boss_x` / `boss_y`. The stock position falls inside the MagSafe donor bay, so this card relocates its bosses. |
| PCB vertical placement | `pcb_h = 3.05 mm` | Same model; a model parameter for PCB placement, not a guaranteed component-height allowance. |
| Side wall | 1.5 mm | Same model's default shell side-wall parameter. |
| Rail height | 4.25 mm | Same model, measured to the top of the rail. |
| Boss coordinates | `boss_x = 3.7 mm`, `boss_y = 10.5 mm` | Same model; coordinates are relative to its OpenSCAD axes and place the bosses 10.5 mm from the exposed end, matching the KiCad template. That location sits inside this card's deeper donor bay, so the MagSafe layout relocates the bosses. |
| USB-C plug geometry | `usb_c_r = 1.315 mm`; `usb_c_h = 2.2 mm`; width is calculated in the model | Same model. Connector clearance and insertion geometry are part of fit, not just the PCB outline. |

### Reconciling the two overall dimensions

The product page reports 38 × 7 × 30 mm, while the reference enclosure base is 30 × 32 × 6.8 mm. These values come from different representations: one is a short product-spec line with unlabeled axes; the other is a parametric shell model with a defined base and connector geometry. The model's overall length may include the USB-C plug beyond its 32 mm shell dimension, but that interpretation should be checked against the generated CAD geometry before relying on it. Do not silently substitute one value for the other.

For early PCB layout, use the reference-model PCB footprint and placement as starting constraints. For the external envelope, latch, rail, port opening, and slot fit, use the complete official CAD/model and then verify against the exact laptop generation and slot. The 38 × 7 × 30 mm product listing is not enough to reconstruct those features.

## Design implications for a magnetic charging card

1. Use the 26 × 16.4 × 0.8 mm main-board envelope in the Rev 0.4 extended shell. Candidate A adds a donor-side tongue to study direct soldering. The stock 26 × 30 × 0.8 mm PCB spans the donor bay. Add corner notches at the USB-C end for the shell latch ribs, and use 2.2 mm mounting holes on relocated bosses at board Y = 13.4 mm (card Y = 17.1 mm). Plan for no more than 1.45 mm of component height above the PCB.
2. Reserve mechanical space for the USB-C plug, rails, latch and shell. The nominal PCB rectangle is not the card's usable internal volume.
3. Treat component-height clearance as unconfirmed. The `pcb_h` value locates the PCB in the model; it does not certify clearance for the charging coil, magnets, shielding, or components.
4. Validate the final assembly in CAD against the official model, then check insertion, retention, neighboring-card clearance, and removal on the intended laptop generation.
5. For a charging design, separately verify electrical limits, thermal behavior, magnetic alignment/retention, and interference with nearby electronics. Mechanical fit alone does not establish safe or functional charging.

## Evidence gaps and verification plan

- Confirm whether the design targets Framework Laptop 13, 16, 12, or another product. Expansion cards interchange across Laptop 13 and 16, but Framework has stated that neighbouring-slot spacing differs by product, so MagSafe cable-head clearance still has to be checked on the target chassis.
- Official mechanical files were rechecked on 19 December 2026. `Mechanical/OpenSCAD/ExpansionCard.scad` still matches the local reference copy and was last committed on 17 May 2021. Printable and retrofit 2D drawings are now recorded above.
- Measure an original card, the donor board, the MagSafe plug, and the target laptop slot with calipers. Use the [measurement checklist](measurement-checklist.md).
- Print the [Rev 0.4 candidate fit plates](../design/README.md#build-both-prototypes) before committing to the charging PCB or magnets.
- Measure the available internal volume and component clearances in the target design; use a component keepout drawing rather than inferring it from the outside envelope.
- Map the exposed donor terminals and measure the MagSafe cable output before designing the charging circuit.

## References

1. Framework Computer, [USB-C Expansion Card product page](https://frame.work/products/usb-c-expansion-card). Product specifications list weight and external dimensions.
2. Framework Computer, [ExpansionCards reference-design repository](https://github.com/FrameworkComputer/ExpansionCards). Official documentation and mechanical/electrical design material for custom Expansion Cards.
3. Framework Computer, [parametric OpenSCAD enclosure model](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/OpenSCAD/ExpansionCard.scad). Source of the base, PCB, wall, rail, boss and connector parameters transcribed above.
4. Apple, [MagSafe 3 cable and adapter support](https://support.apple.com/en-au/102397). Apple's charging setup uses a USB-C power adapter with a USB-C-to-MagSafe 3 cable.
5. Framework Computer, [printable Expansion Card PCB drawing](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/Printable/2D/ExpansionCard_Printable_M2.pdf) and [KiCad template](https://github.com/FrameworkComputer/ExpansionCards/tree/main/Electrical/KiCad_templates/Expansion_Card). Controlling PCB outline, thickness, hole size, and USB-C plug part.
6. Framework Computer, [retrofit PCB drawing](https://github.com/FrameworkComputer/ExpansionCards/blob/main/Mechanical/Retrofit/2D/ExpansionCard_Retrofit.pdf). Smaller outline used inside existing Framework card shells.
7. iFixit, [MagSafe 3 DC-In Board, part 821-03504](https://www.ifixit.com/products/macbook-pro-14-a2442-a2779-a2918-a2992-and-16-a2485-a2780-a2991-magsafe-3-dc-in-board). Replacement-board identification and compatibility listing.
8. iFixit, [MacBook Pro 14-inch (Late 2023, M3) MagSafe port replacement](https://www.ifixit.com/Guide/MacBook%2BPro%2B14-Inch%2BLate%2B2023%2B%28M3%29%2BMagSafe%2BPort%2BReplacement/167784). First-hand repair sequence showing board connector and chassis fasteners.
9. USB Charging Blog, [Apple 140W USB-C PD 3.1 EPR Power Adapter, Part 1](https://web.archive.org/web/20220423222115/https://usbchargingblog.wordpress.com/2022/04/22/apple-140w-usb-c-pd-3-1-epr-power-adapter-part-1-how-it-charges-a-16-inch-macbook-pro-2021/) (archived copy; the original page now returns 404). PD trace showing the MagSafe 3 cable acting as an active USB-C participant.
10. Framework community, [NRP on expansion-card spacing](https://community.frame.work/t/tandem-expansion-cards/69925). Adjacent-slot spacing is not the same on every Framework laptop.

## Search record

Search terms: `Framework Expansion Card mechanical dimensions`, `FrameworkComputer ExpansionCards OpenSCAD ExpansionCard.scad`, `Framework USB-C Expansion Card dimensions`, `A2992 MagSafe 3 DC-In Board`, `821-03504 MagSafe 3 DC-In Board`, `MagSafe 3 pinout`, and `Framework printable expansion card PCB drawing`. Checked 19 December 2026. Recheck the live product page and repository before freezing a design because specifications and reference files can change.

Connector identification note: `A2992` was supplied by the user; iFixit's compatible replacement listing supports the MagSafe 3 board identification. The actual donor board's printed revision remains unverified from the supplied photos.
