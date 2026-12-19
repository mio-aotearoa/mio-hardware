# FW16 dual USB expansion card recreation

This repository starts a photo-based recreation of the Framework Laptop 16
concept that combines a full-featured USB-C port and a USB 2.0 Type-A port in
one expansion card. The board reuses a spare Input Module USB 2.0 connection
for Type-A while retaining the card's normal USB-C connection. The source
post's five images are saved in `reference/`.

## Model

Open `dual_usb_expansion.scad` in OpenSCAD. The default exploded assembly shows
the tray, USB-C and USB-A connector placeholders, PCB placeholder, FPC path,
and separate cover. Change `exploded = false` for an installed arrangement.
Set the `part` parameter near the top to `"shell"`, `"cover"`, `"pcb"`, or
`"connectors"` to export or inspect one piece. Main dimensions and port
positions are at the top of the file.

This is a photo-based recreation, not a manufacturing-ready design. It uses
Framework's nominal card envelope and adapts the official rail profile; the
port positions, board, connector bodies, cover, latch-pin clearance, and cable
route remain approximate. Verify the rail placement and all connector and PCB
dimensions against the official CAD and real parts before fabrication. The
original post notes that the enclosure was CNC aluminium and that the Mid Plate
cable connectors are 10156000-051100LF and 10156001-051100LF; the flexible
cable path here is a visual placeholder.

Internet research notes and additional references are collected in
[`LITERATURE_RESEARCH.md`](LITERATURE_RESEARCH.md).

## Reference images

- `reference/fw16-fats1-model.jpeg`
- `reference/fw16-fats1-ribbon.jpeg`
- `reference/fw16-fats1-underside.jpeg`
- `reference/fw16-fats1-side.jpeg`
- `reference/fw16-fats1-charging.jpeg`
