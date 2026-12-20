# MagSafe Expansion Card CAD

## Rev 0.3 fit-check

Open `magsafe_fit_check.scad` with OpenSCAD. This is the current mechanical step: a printable Framework-style tray, lid, dummy PCB, and dummy donor board sized from the photo estimates.

Set `export_part` to one of:

- `assembly` — preview
- `print_plate` — all four parts
- `base_print`, `lid_print`, `dummy_pcb_print`, `dummy_donor_print` — individual print orientations

Printable STLs exported from this revision are in [`stl/`](stl/).

### What Rev 0.3 changes

- Uses a photo-estimate donor proxy of **25.0 × 12.0 × 3.3 mm**. Width follows the ~24.8 mm body estimate. Depth adds about 15% to the foreshortened ~10.4 mm body estimate. Thickness is still the unofficial 3.3 mm placeholder.
- Removes the stock Framework bosses at `y = 10.5 mm`, because that location falls inside the deeper donor bay. PCB bosses move to `y = 17.1 mm`.
- Shortens the dummy PCB to **26.0 × 16.4 × 0.8 mm**. It has two **0.8 × 4.0 mm** corner notches at the USB-C end, from `y = 26.5 mm`, to clear the shell latch ribs.
- Keeps a generous **20.0 × 5.2 mm** trial opening. The photo pin-slot is about 14.3 mm, but plug size and face height are still unmeasured.
- The donor proxy sits on a **0.25 mm seat** on the cavity floor. This keeps it centred, with 0.25 mm to the lid above.
- Adds an assembly-only flex proxy. It leaves the rear top of the donor board and lands flat on the PCB top. It passes 0.5 mm under the lid.
- Adds donor-board mounting posts at the 16.3 mm study hole spacing. Each 2.8 mm post has a **1.5 mm blind pilot** down to 0.8 mm above the card bottom. The lid gets two **4.2 mm × 0.9 mm** pockets for low-profile M2x4 wafer-head screw heads. Use heads no larger than 4.0 mm wide and 1.1 mm tall.
- Adds a simple front bezel frame around the trial opening as a study proxy. The opening is 5.2 mm tall in the 6.8 mm card, so the bezel top and bottom rails are 0.8 mm. The bezel adds 1.0 mm to the front, so the printed card is 33.0 mm long. Check slot and latch clearance with the bezel on.

These photo-derived sizes are study values, not caliper measurements. The arithmetic is in [package Rev 0.3](../research/package-rev-0.3.md). If the receptacle face is really about 28 mm wide, it will not fit inside the 27 mm cavity and has to be rechecked against the front opening.

The lid is still Framework's incomplete lid module, with only two screw-head pockets added. It has no ledge, snap, or latch yet. The donor-board mounting posts, donor seat, and front bezel added in this revision are study proxies only. Latch hardware, finished fasteners, and a final bezel are not designed yet.

## Rev 0.2 fit-check

Rev 0.2 closed the front wall and used an unmeasured 26 × 6 × 3.3 mm donor proxy with a 26 × 22.5 mm PCB. That bay is too shallow for the photo-estimated board. Prefer Rev 0.3 for printing.

## Rev 0.1 concept

`magsafe_card_concept.scad` remains as the earlier open-front packaging study. It still uses a 26 × 24 mm PCB and an 18 × 4.4 mm opening proxy. Open it with OpenSCAD. Adjust `explode_lid` to `0` for a closed assembly, or set `show_shell` to `false` for a parts view. That model is a packaging concept, not a print-ready shell.

The companion [packaging sketch](magsafe_card_layout.svg) is updated to the Rev 0.3 layout.

`framework_expansion_card_reference.scad` is Framework Computer's 2021 parametric Expansion Card model, retained with its original CC BY 4.0 attribution header. Both local models call its shell and lid modules through OpenSCAD's `use` statement.
