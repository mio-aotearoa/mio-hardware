# fwair 21VOC card fabrication package

Generated from `fwair-21voc-card.kicad_pcb` and `fwair-21voc-card.kicad_sch`
with KiCad 10.0.9.

Run `fwair/pcb/generate_fab.sh` from the repository root to regenerate the
package. The generated Gerbers, drill files, BOM/placement CSV files, and zip
archive are local outputs and are ignored by git. Only this order-note file is
tracked.

## Files produced locally

- `fwair-21voc-card-fabrication.zip`: Gerbers and drill files for PCB
  fabrication.
- `gerbers/`: 4 copper layers, solder masks, paste layers, silkscreen, and
  `Edge.Cuts`, plus the KiCad job file.
- `drill/`: Excellon plated and non-plated drill files, maps, and report.
- `assembly/fwair-21voc-card-bom.csv`: JLCPCB BOM for the 38 placed parts.
- `assembly/fwair-21voc-card-pos.csv`: placement file for both sides. The
  hand-soldered J3 wire pads, test pads, and mounting holes are excluded.

## Order notes

- PCB: 4 layers, 0.8 mm thick, 1 oz copper if available. No controlled
  impedance stackup was calculated for USB D+/D−; review the fab stackup before
  ordering.
- Finish: lead-free HASL or ENIG.
- Via in pad: the 0.35/0.2 mm via at U1 pad 54 / C9 pad 1 (148.2, 130.2425 mm)
  needs plugged and filled vias (POFV), or the builder must accept solder
  wicking risk.
- Several vias use 0.2 mm drills (21 holes), 0.25 mm drills, and one 0.28 mm
  drill. JLCPCB may add a small-via surcharge. Re-check current capabilities
  and prices.
- Silkscreen has no reference labels or graphics. Use the placement plan and
  assembly files for part locations.
- Hand-solder the 21VOC to J3 using the [edge-pad views](../placement-plan.md#21voc-soldering-views).
  Confirm pad access and measure startup current before ordering.
