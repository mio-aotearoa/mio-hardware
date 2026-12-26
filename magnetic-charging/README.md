# Magnetic charging expansion card

Research and CAD for a Framework Laptop expansion card that accepts a MagSafe 3 cable through a salvaged MacBook MagSafe receptacle. The two candidates replace the Apple flex with either a rigid PCB soldered directly to the donor or a rigid PCB connected by a custom flex tail.

**Status: unpowered fit-check prototype only.** The CAD and KiCad files are not fabrication or operating designs yet: the donor pinout, power-path conversion, input protection, USB-C PD source, and physical fit still require measurement and validation.

- [Expansion card dimensions, MagSafe board research, and package notes](research/framework-expansion-card-dimensions.md)
- [Measurement checklist](research/measurement-checklist.md)
- [Donor measurements using the pink USB-C Expansion Card](research/photo-measurements.md)
- [Earlier Rev 0.3 package study](research/package-rev-0.3.md)
- [Power-path feasibility notes](research/power-path.md)
- [Rev 0.4 extended-shell fit-check CAD](design/README.md)
- [KiCad rigid and flex candidates](pcb/README.md)
- [Build both unpowered fit prototypes](design/README.md#build-both-prototypes)
- [Check and export commands](Makefile)
- [Rev 0.3 fit-check history](design/README.md#rev-03-fit-check-history)
