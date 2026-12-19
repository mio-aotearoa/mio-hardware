# Photo measurements

These numbers are pixel estimates from two phone photos. They are not caliper measurements and are not controlling CAD dimensions.

Scale object: the USB-C plug of a Framework USB-C Expansion Card, sticking out of its box. USB-IF plug width is **8.25 mm**. Each photo is scaled independently.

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

## What the photos show about the board

- The receptacle face has five pins in one row.
- A sticker on the top of the housing is too blurred to read as a part number.
- The flex leaves the bottom of the board and ends in a flat press connector.
- The board marking on the flex/body is still not readable enough to confirm 821-03504 or any other revision.

## Package implication

Rev 0.2 reserved a **6.0 mm** donor-bay depth and a **26.0 mm** board width. The photo estimates put body width near 25 mm and board-body depth at least about 10 mm, with the flex extending further. Rev 0.3 therefore studies a **25.0 × 12.0 mm** donor bay, moves the PCB bosses off `y = 10.5 mm`, and shortens the dummy PCB. See [package Rev 0.3](package-rev-0.3.md).

A face-width estimate of about 28 mm would be wider than the 27 mm cavity. Confirm width, depth, thickness, and hole spacing with calipers, using the [measurement checklist](measurement-checklist.md), before freezing the enclosure or PCB outline.
