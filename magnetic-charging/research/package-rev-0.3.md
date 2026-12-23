# Package study, Rev 0.3

This revision uses the USB-C-scaled photo estimates as a mechanical study envelope. The numbers are not caliper measurements and are not a frozen design.

## Photo inputs

From [photo measurements](photo-measurements.md):

| Feature | Photo estimate | Rev 0.3 study value |
| --- | --- | --- |
| Metal body width | 24.8 mm | **25.0 mm** |
| Mounting-ear span | 22.6 mm | covered by the 25.0 mm body |
| Receptacle face width | 28.0 mm | **not used as the in-cavity width** |
| Board-body depth | at least 10.4 mm, foreshortened | **12.0 mm** |
| Depth with flex | 18.8 mm | 12.0 mm body plus an 8.0 mm flex proxy |
| Hole spacing / diameter | 16.3 mm / 3.0 mm | same study values |
| Pin-slot width | 14.3 mm | **20.0 mm** generous trial opening |
| Thickness | unmeasured | 3.3 mm unofficial placeholder |

The 12.0 mm depth is the 10.4 mm photo estimate plus about 15% for foreshortening. Thickness and receptacle height still need calipers.

## Shell limits

Framework's reference shell gives a closed cavity of **27.0 × 29.0 × 3.8 mm**.

- A 25.0 mm board leaves 1.0 mm each side in that cavity.
- A 28.0 mm receptacle face would be 1.0 mm wider than the cavity (0.5 mm on each side). If calipers confirm a face near 28 mm, the face has to live in the front opening rather than fully inside the tray.
- Stock PCB bosses at `y = 10.5 mm` occupy about `y = 8.2–12.8 mm`. A donor starting at `y = 1.7 mm` and running 12.0 mm deep ends at `y = 13.7 mm`, so those bosses collide with the board.

## Rev 0.3 layout

- Front wall stays 1.5 mm, with a generous **20.0 × 5.2 mm** trial opening. The photo pin-slot is about 14.3 mm; plug size and face height are still unmeasured.
- Donor proxy: **25.0 × 12.0 × 3.3 mm**, with 16.3 mm hole spacing.
- Stock front bosses are removed. PCB bosses move to `y = 17.1 mm`.
- Dummy PCB: **26.0 × 16.4 × 0.8 mm**, starting at `y = 14.1 mm`. It has **0.8 × 4.0 mm** corner notches at the USB-C end, from `y = 26.5 mm`, because the shell latch ribs reach 0.5 mm inward over about `y = 27.0–30.5 mm`.
- Donor proxy sits on a **0.25 mm seat** on the cavity floor. It stays centred, with 0.25 mm to the lid above.
- Donor posts are 2.8 mm wide with a 1.5 mm blind pilot (0.65 mm wall) for a low-profile M2x4 wafer-head screw. The lid has 4.2 × 0.9 mm pockets for the screw heads. Donor top is at 5.05 mm; the pocket ceiling is at 6.2 mm, so heads up to 1.1 mm tall fit.
- An assembly-only flex proxy leaves the rear top of the donor board and lands flat on the PCB top. It passes 0.25 mm under the lid.
- The trial opening is 5.2 mm tall in the 6.8 mm card, so the front-wall bridges and bezel rails are 0.8 mm. The bezel adds 1.0 mm to the front; total printed length is 33.0 mm.

That leaves a short PCB. A charging board with protection and a USB-C PD source stage may not fit in 16.4 mm. After calipers, the options are a longer custom shell, a stacked or folded layout, or a different donor orientation.

Component height is also tight. The PCB top is at `z = 3.85 mm` and the lid underside is at `z = 5.3 mm`, so only **1.45 mm** sits above the PCB. The flex proxy takes 0.2 mm of that where it lands. Confirm part heights before the PCB layout.

## What this revision is for

Print the Rev 0.3 fit-check and compare the dummy donor with the real board. Use the print to check width, depth, hole spacing, and whether the MagSafe plug can seat through the 20.0 mm opening. Do not lay out the charging PCB from these photo-derived numbers.
