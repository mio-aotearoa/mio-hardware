# MagSafe Expansion Card CAD

## Rev 0.4 fit-check

Open [magsafe_fit_check.scad](magsafe_fit_check.scad) in OpenSCAD. The default configuration uses a **25 × 17 × 3.3 mm** donor study envelope. Width and depth come from the [photo remeasurement](../research/photo-measurements.md#direct-solder-design-remeasurement). The donor model is a thin 22.6 mm carrier PCB with two front mounting ears and holes, a raised 25 mm MagSafe receptacle shell, a recessed five-contact mating opening, and a short rear tail; thickness and hole placement remain study assumptions. The dummy uses **13.25 mm** hole spacing and **2.7 mm** diameter for comparison with the actual flange. Set `donor_hole_spacing=16.3` to make the previous spacing gauge.

| Configuration | Body length | Length with bezel | Rigid PCB envelope |
| --- | ---: | ---: | ---: |
| Rev 0.4 extended front, default | 37 mm | 38 mm | 26 × 16.4 mm |
| Stock-length comparison, `front_extension=0` | 32 mm | 33 mm | 26 × 11.4 mm |

The extension adds 5 mm at the exposed MagSafe end. The laptop-side rails, latch geometry, USB-C location, and PCB envelope retain their reference coordinates. In the default configuration the PCB begins at card Y = 14.1 mm, its relocated bosses are at card Y = 17.1 mm (board Y = 13.4 mm), and J1 is at card Y = 16.3 mm. The stock-length comparison has its own dummy PCB and boss positions. The 20 × 5.2 mm opening remains a generous fit gauge for the magnetic plug.

### Two candidates

Both candidates keep the Apple receptacle and its mounting flange, remove the Apple flex, and use the same rigid-board envelope for protection, conversion, and USB-C PD. The enclosure carries the magnetic plug loads.

| Candidate | Interface | Condition to advance |
| --- | --- | --- |
| **A. One rigid PCB** | A 0.8 mm rigid PCB tongue extends directly to the receptacle terminations. There is no separate tail in this candidate. Set `assembly_candidate="rigid_tongue"` to see the trial tongue. Red marks the overlap with the unmeasured donor envelope. | Measure the exposed terminal plane and check that the tongue clears the body, flange and insulation. The [rigid-tongue KiCad prototype](../pcb/pcb-only/magsafe-rigid-tongue.kicad_pro) models that overlap and the generic landing row. Final land positions depend on those measurements. |
| **B. Rigid PCB plus flexible tail** | A custom flexible tail is soldered to the verified donor terminations and fans out to J1 on the rigid PCB. Set `assembly_candidate="flex_tail"` for the current KiCad board's assembly study. The [flex coupon](../pcb/pcb-and-flex/magsafe-flex-tail.kicad_pro) routes the six channels one-to-one. | Set the donor-side pattern after continuity mapping. Verify bend radius, strain relief, copper capacity, and joint height. The model allows 1.45 mm over the rigid PCB and only 0.05 mm over the 0.20 mm flex proxy at the donor end, before solder or insulation. |

Develop B first because its tail accommodates the likely height change and preserves the current KiCad board. Short insulated leads can serve as an early electrical fixture for J1 while the tail is designed. Advance A in parallel as a fit candidate once the donor's solderable surfaces are exposed.

## Donor without Apple flex

The [standalone OpenSCAD donor](magsafe_donor_no_flex.scad) models the photographed Apple 821-03504 / 821-03838 assembly as a thin 22.6 mm carrier PCB with two front mounting ears and holes, a raised 25 mm central MagSafe receptacle shell, a recessed mating opening with five contacts, and a low-profile rear cable/press-connector tail. Both assembly candidates use this same model. The nominal study envelope remains 25 × 17 × 3.3 mm, with a 25.5 mm face and provisional 13.25 mm hole spacing; the modeled carrier width is 22.6 mm. At the default seat, the model's mating face is 2.7 mm behind the bezel front. Verify that the real plug reaches the contact face and seats fully. The donor's rear termination geometry stays open for measurement. The stock Framework bosses at card Y = 10.5 mm sit inside the donor bay, so the Rev 0.4 shell and both KiCad candidates relocate the PCB bosses to card Y = 17.1 mm (board Y = 13.4 mm). Verify that relocation and the mounting ears against the real shell. See the [paired KiCad symbol and orientation notes](../pcb/README.md#donor-symbol-and-3d-model).

## Build both prototypes

With Python 3, OpenSCAD and KiCad 10 on PATH, run from the repository root or from `magnetic-charging/`:

```sh
make -C magnetic-charging check
make -C magnetic-charging prototypes
```

`make check` runs KiCad ERC and DRC on all three board files (with schematic parity), verifies the known prototype baseline, and renders the OpenSCAD fit-check plate. `make prototypes` writes `magnetic-charging/build/magsafe-fit-prototypes.zip` with both candidate print plates, exact PCB-outline gauges, the flex paper gauge, CAD models, and KiCad reports. The script verifies watertight meshes, exact STL/STEP plan dimensions, nominal board thickness (with a small STEP allowance for pad/mask protrusions), and the expected KiCad status baseline. It regenerates shared shell meshes from the current OpenSCAD source. Generated STLs are ignored by git; the old `design/stl/` files were historical Rev 0.3 exports and are no longer tracked.

To export a shared Rev 0.4 part manually, set `export_part` to `print_plate`, `base_print`, `lid_print`, `dummy_pcb_print`, or `dummy_donor_print`. Check the real donor, the magnetic plug, and adjacent-card clearance with the exposed extension fitted. The shell and fasteners are fit-check parts. The lid still lacks finished retention.

## Rev 0.3 fit-check history

### What Rev 0.3 changes

- Uses a photo-estimate donor proxy of **25.0 × 12.0 × 3.3 mm**. Width follows the ~24.8 mm body estimate. Depth adds about 15% to the foreshortened ~10.4 mm body estimate. Thickness is still the unofficial 3.3 mm placeholder.
- Removes the stock Framework bosses at `y = 10.5 mm`, because that location falls inside the deeper donor bay. PCB bosses move to card `y = 17.1 mm` (board `y = 13.4 mm`), which remains the Rev 0.4 position.
- Shortens the dummy PCB to **26.0 × 16.4 × 0.8 mm**. It has two **0.8 × 4.0 mm** corner notches at the USB-C end, from `y = 26.5 mm`, to clear the shell latch ribs.
- Keeps a generous **20.0 × 5.2 mm** trial opening. The photo pin-slot is about 14.3 mm, but plug size and face height are still unmeasured.
- The donor proxy sits on a **0.25 mm seat** on the cavity floor. This keeps it centred, with 0.25 mm to the lid above.
- Adds an assembly-only flex proxy. It models the route from the donor body to the PCB top and passes 0.25 mm under the lid. The [KiCad design](../pcb/README.md) uses a custom direct-solder interconnect after removal of the Apple flex. The printable parts are envelope proxies for that route.
- Adds donor-board mounting posts at the 16.3 mm study hole spacing. Each 2.8 mm post has a **1.5 mm blind pilot** down to 0.8 mm above the card bottom. The lid gets two **4.2 mm × 0.9 mm** pockets for low-profile M2x4 wafer-head screw heads. Use heads no larger than 4.0 mm wide and 1.1 mm tall.
- Adds a simple front bezel frame around the trial opening as a study proxy. The opening is 5.2 mm tall in the 6.8 mm card, so the bezel top and bottom rails are 0.8 mm. The bezel adds 1.0 mm to the front, so the printed card is 33.0 mm long. Check slot and latch clearance with the bezel on.

These photo-derived sizes are study values, not caliper measurements. The arithmetic is in [package Rev 0.3](../research/package-rev-0.3.md). If the receptacle face is really about 28 mm wide, it will not fit inside the 27 mm cavity and has to be rechecked against the front opening.

The lid is still Framework's incomplete lid module, with only two screw-head pockets added. It has no ledge, snap, or latch yet. The donor-board mounting posts, donor seat, and front bezel added in this revision are study proxies only. Latch hardware, finished fasteners, and a final bezel are not designed yet.

## Rev 0.2 fit-check

Rev 0.2 closed the front wall and used an unmeasured 26 × 6 × 3.3 mm donor proxy with a 26 × 22.5 mm PCB. That bay is too shallow for the photo-estimated board. Use the Rev 0.4 fit-check for the current packaging study.

## Rev 0.1 concept

`magsafe_card_concept.scad` remains as the earlier open-front packaging study. It still uses a 26 × 24 mm PCB and an 18 × 4.4 mm opening proxy. Open it with OpenSCAD. Adjust `explode_lid` to `0` for a closed assembly, or set `show_shell` to `false` for a parts view. That model is a packaging concept, not a print-ready shell.

The companion [packaging sketch](magsafe_card_layout.svg) remains a Rev 0.3 historical study; use the Rev 0.4 SCAD and generated fit-build outputs for current work.

`framework_expansion_card_reference.scad` is Framework Computer's 2021 parametric Expansion Card model, retained with its original CC BY 4.0 attribution header. Both local models call its shell and lid modules through OpenSCAD's `use` statement.
