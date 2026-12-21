#!/usr/bin/env bash
# Regenerate the local fabrication outputs for the fwair 21VOC card.
# Generated files stay under fwair/pcb/fab/ and are ignored by git.
set -euo pipefail

cd "$(dirname "$0")"
PCB="fwair-21voc-card.kicad_pcb"
SCH="fwair-21voc-card.kicad_sch"
OUT="fab"

rm -rf "$OUT/gerbers" "$OUT/drill" "$OUT/assembly" "$OUT/fwair-21voc-card-fabrication.zip"
mkdir -p "$OUT/gerbers" "$OUT/drill" "$OUT/assembly"

kicad-cli pcb export gerbers \
  --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts" \
  -o "$OUT/gerbers" "$PCB"

kicad-cli pcb export drill \
  --format excellon --excellon-separate-th --generate-map --map-format gerberx2 \
  --generate-report --report-path "$OUT/drill/drill-report.txt" \
  -o "$OUT/drill" "$PCB"

kicad-cli sch export bom \
  --fields "Value,Reference,Footprint,LCSC" \
  --labels "Comment,Designator,Footprint,LCSC Part #" \
  --group-by "Value,Footprint,LCSC" \
  --sort-field Reference \
  --ref-range-delimiter "" \
  -o "$OUT/assembly/fwair-21voc-card-bom.csv" "$SCH"

kicad-cli pcb export pos \
  --side both --format csv --units mm --smd-only \
  --exclude-dnp -o "$OUT/assembly/pos-raw.csv" "$PCB"
# J2/J3 are PCB wire-pad footprints, not assembled parts.
grep -v -E '^"(J2|J3)"' "$OUT/assembly/pos-raw.csv" > "$OUT/assembly/fwair-21voc-card-pos.csv"
rm -f "$OUT/assembly/pos-raw.csv"

(cd "$OUT" && zip -qr fwair-21voc-card-fabrication.zip gerbers drill)
echo "wrote generated fabrication files under fwair/pcb/$OUT/"
