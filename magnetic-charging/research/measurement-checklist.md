# Measurement checklist

Record caliper measurements before treating any MagSafe or donor-board number as a fit dimension. The keyboard photo has no reliable scale. Photo estimates from the USB-C-box pictures are in [photo measurements](photo-measurements.md); confirm them with calipers.

Use millimetres. Note the instrument and date.

## Donor board, suspected 821-03504

- [ ] Board marking / revision, transcribed exactly
- [ ] Overall width, including mounting ears (photo estimates ~23–28 mm depending on the feature and photo)
- [ ] Overall depth, from receptacle face to flex exit or rear edge (photo estimate at least ~10 mm for the board body, ~19 mm including the press connector)
- [ ] Maximum thickness, including receptacle and any shield
- [ ] Receptacle face width and height (photo estimate of face width ~28 mm; height still unmeasured)
- [ ] Receptacle pin-slot width (photo estimate ~14 mm)
- [ ] Receptacle protrusion beyond the board or bracket
- [ ] Mounting-ear hole diameter and centre spacing (photo estimate ~3.0 mm holes, ~16 mm spacing)
- [ ] Flex width, thickness, exposed length, and minimum bend radius
- [ ] Press-connector pin count, pitch, stacked height, orientation and mating connector
- [ ] Unpowered continuity map from each flex pin to the five magnetic contacts and shield
- [ ] Before removing the flex, photograph both sides, identify components on the flex and receptacle assembly, and measure the receptacle terminations and attachment geometry
- [ ] If replacing the flex, compare a modified spare with an intact donor for voltage drop, temperature rise and attach/detach behavior
- [ ] Resistance in both directions for any contact without direct continuity, with the donor disconnected
- [ ] Whether the two chassis screws and two set screws are present

## MagSafe 3 cable plug

- [ ] Plug face width, height, and depth
- [ ] Cable-head width behind the magnetic face
- [ ] Clearance needed to attach and pull free
- [ ] With a known-working MacBook, record the upstream USB-C PD contract and correlate it with magnetic-side voltage and sense captures on attach and detach
- [ ] Record which voltages appear with the donor alone and under load, including detach behavior and current limit. Keep the prototype isolated from the Framework laptop during these measurements.

## Framework card and laptop

- [ ] Target laptop model and generation
- [ ] Original USB-C card outer width, length, and thickness
- [ ] Slot opening width and height
- [ ] Centre-to-centre spacing of neighbouring expansion-card slots
- [ ] Whether a MagSafe plug on the exposed card face would hit a neighbouring card or the chassis

## Fit-check print

Print the Rev 0.3 parts from `design/magsafe_fit_check.scad`, then check:

- [ ] Base inserts, latches, and withdraws from the intended slot, also with the 1.0 mm front bezel on (printed card length 33.0 mm)
- [ ] Dummy or real donor board drops into the 25.0 × 12.0 mm front bay and sits on the 0.25 mm seat
- [ ] MagSafe plug can seat through the 20.0 × 5.2 mm trial opening
- [ ] Donor-board holes line up with the 16.3 mm study spacing
- [ ] Low-profile M2x4 wafer-head screws (head no more than 4.0 mm wide and 1.1 mm tall) fit the lid pockets and hold the donor board
- [ ] Lid closes without crushing the flex; flex proxy passes 0.5 mm under the lid
- [ ] Neighbouring card or chassis clearance with the cable attached
- [ ] Dummy PCB 2.2 mm holes line up with the relocated bosses at `y = 17.1 mm`
- [ ] Dummy PCB corner notches clear the shell latch ribs near the USB-C end
- [ ] KiCad board profile seats against the Molex connector and the assembled plug reaches the laptop receptacle at full latch engagement
- [ ] Charging PCB part heights fit the 1.45 mm space above the PCB

If the real donor board is thicker than 3.3 mm, wider than 25.0 mm, or deeper than 12.0 mm, stop and revise the package before laying out a charging PCB. If the receptacle face is wider than 27 mm, it will not fit inside the stock cavity.
