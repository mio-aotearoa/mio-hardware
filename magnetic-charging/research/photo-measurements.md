# Photo measurements

## Current card-based estimates

The pink shell is the Framework USB-C Expansion Card. Its outer top edges define a nominal **30 × 32 mm** rectangle. Use the [top photo](assets/magsafe-board-top-with-usb-c-box.png) for the flange and the [face photo](assets/magsafe-receptacle-face-with-usb-c-box.png) for the opening. The filenames retain the original “box” description.

Run `python3 research/measure_donor.py` from `magnetic-charging/` to reproduce the measurements. The script maps each photo’s four outer pink corners to the card rectangle using a separate perspective transform, then measures distances between mapped endpoints. It excludes the USB-C plug and the vertical front wall from the reference rectangle.

| Feature | Rectified estimate (mm) | CAD gauge (mm) |
| --- | ---: | ---: |
| Metal body width | 20.7 | 21 |
| Face width | 21.4 | 21.5 |
| Flange to rear metal edge, excluding flex | 13.7 | 14 |
| Flange width | 15.0 | 15 |
| Mounting-hole centres | 11.25 | 11.3 |
| Hole diameter | 2.23 | 2.2 |
| Slot width | 11.3 | 11.3 |
| Contact pitch, four intervals | 7.83 / 4 | 2 |
| Flex pair at exit | 9.1 | 9.2 |
| Inner spot pitch on back | 7.52 / 4 | Unassigned |

The transform corrects perspective on the card plane only. The donor sits at a different height, and the face is vertical. Horizontal spans on the face are approximate. Rounded corners and extrapolation beyond the card especially affect depth. The decimals show how the gauge was chosen, not measurement accuracy. Thickness (3.3 mm), hole offset from the face (2.5 mm), hidden carrier shape and terminal geometry remain assumptions. Verify with [calipers](measurement-checklist.md) before fixing the mount or laying out donor pads.

## Earlier USB-C plug estimates (superseded)

The following measurements and annotated crops document the earlier scaling method. Use the card-based table above for the current fit check.

Scale object: the USB-C plug of a Framework USB-C Expansion Card, projecting from the pink shell. USB-IF plug width is **8.25 mm**. Each photo is scaled independently.

- Top view: [`magsafe-board-top-with-usb-c-box.png`](assets/magsafe-board-top-with-usb-c-box.png)
- Face view: [`magsafe-receptacle-face-with-usb-c-box.png`](assets/magsafe-receptacle-face-with-usb-c-box.png)
- Annotated top view: [`magsafe-top-photo-measurements.png`](assets/magsafe-top-photo-measurements.png)
- Annotated face view: [`magsafe-face-photo-measurements.png`](assets/magsafe-face-photo-measurements.png)

The earlier keyboard photo still has no usable scale.

## Method and uncertainty

The USB-C plug and the MagSafe board are not at the same distance from the camera, so the plug scale has an unknown bias. Perspective, edge picking, and plug foreshortening can move these estimates by about 10–15%. Horizontal sizes are more trustworthy than vertical sizes, because both photos are taken at an angle.

The face photo and the top photo do not give the same width. Treat width as a range until calipers are used.

Rev 0.3 uses a labeled study envelope derived from these estimates. Calipers are still required before any fit claim.

## Estimates

| Feature | Photo | Pixel size | Estimate | Notes |
| --- | --- | --- | --- | --- |
| USB-C plug width, face photo | face | 59 px | 8.25 mm scale | Plug width used as scale. |
| USB-C plug width, top photo | top | 78 px | 8.25 mm scale | Plug width used as scale. |
| Receptacle housing width | face | 200 px | **28.0 mm** | Gold face, including the magnet wings beside the pin slot. |
| Metal body width | top | 234 px | **24.8 mm** | Widest metal body below the pin housing. |
| Mounting-ear span | top | 214 px | **22.6 mm** | Ear plate is narrower than the metal body in this photo. |
| Pin-slot width | face | 102 px | **14.3 mm** | Opening around the five pins. |
| Pin pitch, average | face | 20.8 px | 2.9 mm | Centres of the five visible pins. |
| Outer pin-centre span | face | 83 px | 11.6 mm | First pin centre to fifth pin centre. |
| Mounting-hole spacing | top | 154 px | **16.3 mm** | Centre to centre. |
| Mounting-hole diameter | top | 28 px | **3.0 mm** | Both holes measure the same in this photo. |
| Ear-plate depth | top | 47 px | 5.0 mm | Top-view depth of the mounting-ear plate; foreshortened. |
| Board depth, ear top to body front | top | 98 px | **10.4 mm** | Plan-view depth of the board body; foreshortened, so true depth is likely larger. |
| Depth including flex and press connector | top | 178 px | 18.8 mm | Flex continues past the board body. |
| Receptacle face height | face | 48 px | not converted | Same-photo vertical scale is foreshortened. |
| Pin-slot height | face | 18 px | not converted | Same vertical-scale problem. |

## Direct-solder design remeasurement (superseded)

I remeasured the original 964 × 1280 images at the outer metal edges of the USB-C plug. The visible shell spans about **96 px in the top photo** and **72 px in the face photo**, giving independent approximate scales of 0.086 and 0.115 mm/px. These scales differ from the earlier annotated crops. The ranges below absorb edge-picking uncertainty and are approximate image projections. The reference and donor sit at different distances from the camera, so the ranges do not bound the true dimensions.

| Feature | Approximate pixel span | Photo estimate |
| --- | --- | --- |
| Metal body width, top | 281–288 px | **24–25 mm** |
| Receptacle face width, face | 222–228 px | **25–26 mm** |
| Mounting-hole centres, top | 151–156 px | **13–13.5 mm** |
| Mounting-hole diameter, top | 29–32 px | **2.5–2.8 mm** |
| Full assembly projected depth, flange to rear metal edge, top | 191–201 px | **16–17 mm projected** |
| Flex pair at the exit, top | 122–132 px | **10.5–11.5 mm** |
| Five inner solder-like spots, centre-to-centre span, top | 100–105 px | **8.6–9.0 mm** |
| Mean pitch of those five visible spots, top | 25–26 px | **about 2.2 mm** |
| Outer solder-like spots, centre-to-centre span, top | 200–206 px | **17–18 mm** |
| Magnetic pin-slot width, face | 115–120 px | **13–14 mm** |

The top photo shows five bright spots between two darker features, with a larger bright spot outboard of each dark feature. Their electrical functions and the flex attachment under the housing remain unverified. The visible inner row is useful for planning probe access. It cannot establish a solder footprint or pin mapping. A straight-on photo after exposure of the flex terminations, with a ruler in the same plane, would resolve the attachment geometry.

The newer measurement spans the full flange-to-metal silhouette. The earlier 10.4 mm value covers a shorter image segment. The 13–13.5 mm hole-spacing estimate also disagrees with the earlier 16.3 mm. The initial Rev 0.4 model used the deeper 17 mm envelope and a 13.25 mm spacing gauge for a provisional fit check. Compare the gauge to the actual flange before setting the final bosses. The custom main-board J1 landings use independent pad numbering and spacing.

## What the photos show about the board

- The receptacle face has five pins in one row.
- A sticker on the top of the housing is too blurred to read as a part number.
- The flex leaves the bottom of the board and ends in a flat press connector.
- The board marking on the flex/body is still not readable enough to confirm 821-03504 or any other revision.

## Historical package implication

Rev 0.2 reserved a **6.0 mm** donor-bay depth and a **26.0 mm** board width. The photo estimates put body width near 25 mm and board-body depth at least about 10 mm, with the flex extending further. Rev 0.3 therefore studies a **25.0 × 12.0 mm** donor bay, moves the PCB bosses off `y = 10.5 mm`, and shortens the dummy PCB. See [package Rev 0.3](package-rev-0.3.md).

A face-width estimate of about 28 mm would be wider than the 27 mm cavity. Confirm width, depth, thickness, and hole spacing with calipers, using the [measurement checklist](measurement-checklist.md), before freezing the enclosure or PCB outline.
