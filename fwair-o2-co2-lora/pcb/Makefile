# Checks, 3D renders, and generated fabrication outputs for the STM32U575/U585 O2/CO2/LoRa card.
# Generated files go to build/ and are not committed (see .gitignore).
# The release flow is: make check render fab

BUILD := build
FAB   := $(BUILD)/fab
BOARD := o2-co2-lora-card
LAYERS := F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts

.PHONY: check erc drc bom models side render preflight fab clean

check: erc drc bom models side
	@python3 check_pinout.py
	@echo "check passed"

erc:
	@mkdir -p $(BUILD)
	kicad-cli sch erc --severity-all --exit-code-violations -o $(BUILD)/erc.rpt $(BOARD).kicad_sch

drc:
	@mkdir -p $(BUILD)
	kicad-cli pcb drc --severity-error --schematic-parity --exit-code-violations -o $(BUILD)/drc.rpt $(BOARD).kicad_pcb
	kicad-cli pcb drc --severity-all --all-track-errors --exit-code-violations -o $(BUILD)/drc-all.rpt $(BOARD).kicad_pcb

# Every assembled part belongs on F.Cu (single-sided SMT). Test pads are bare copper on B.Cu.
side:
	@python3 check_one_side.py

models:
	@mkdir -p $(BUILD)
	@python3 check_models.py

bom:
	@mkdir -p $(BUILD)
	kicad-cli sch export bom \
		--fields "Reference,Value,Footprint,LCSC" \
		--labels "Designator,Comment,Footprint,LCSC Part #" \
		--group-by "Value,Footprint,LCSC" \
		--sort-field Reference \
		--ref-range-delimiter "" \
		--exclude-dnp \
		-o $(BUILD)/$(BOARD)-bom.csv $(BOARD).kicad_sch

render:
	@mkdir -p $(BUILD)
	kicad-cli pcb render --zoom 0.72 --rotate 25,0,0 -o $(BUILD)/top.png $(BOARD).kicad_pcb
	kicad-cli pcb render --zoom 0.7 --side bottom -o $(BUILD)/bottom.png $(BOARD).kicad_pcb

preflight: check
	@if ! grep -q '(segment\|(arc' $(BOARD).kicad_pcb; then \
		echo "STOP: $(BOARD).kicad_pcb has no routed copper."; \
		exit 1; \
	fi

fab: preflight
	@mkdir -p $(FAB)/gerbers $(FAB)/drill $(FAB)/assembly
	kicad-cli pcb export gerbers --layers "$(LAYERS)" -o $(FAB)/gerbers $(BOARD).kicad_pcb
	kicad-cli pcb export drill \
		--format excellon --excellon-separate-th \
		--generate-map --map-format gerberx2 \
		--generate-report --report-path $(FAB)/drill/drill-report.txt \
		-o $(FAB)/drill $(BOARD).kicad_pcb
	kicad-cli sch export pdf -o $(FAB)/assembly/$(BOARD)-schematic.pdf $(BOARD).kicad_sch
	kicad-cli sch export bom \
		--fields "Reference,Value,Footprint,LCSC" \
		--labels "Designator,Comment,Footprint,LCSC Part #" \
		--group-by "Value,Footprint,LCSC" \
		--sort-field Reference \
		--ref-range-delimiter "" \
		--exclude-dnp \
		-o $(FAB)/assembly/$(BOARD)-bom.csv $(BOARD).kicad_sch
	kicad-cli pcb export pos --side both --format csv --units mm --smd-only \
		--exclude-dnp -o $(FAB)/assembly/$(BOARD)-pos.csv $(BOARD).kicad_pcb
	# P1 straddles both faces and is hand-soldered after reflow.
	sed -i '/^"P1",/d' $(FAB)/assembly/$(BOARD)-bom.csv $(FAB)/assembly/$(BOARD)-pos.csv
	sed -i '1s/.*/Designator,Val,Package,Mid X,Mid Y,Rotation,Layer/' $(FAB)/assembly/$(BOARD)-pos.csv
	rm -f $(FAB)/$(BOARD)-fabrication.zip
	(cd $(FAB) && zip -q $(BOARD)-fabrication.zip gerbers/$(BOARD)-*.g?? gerbers/$(BOARD)-*.g[12] drill/$(BOARD)-PTH.drl drill/$(BOARD)-NPTH.drl)
	@echo "wrote fabrication files under $(FAB)/"

clean:
	rm -rf $(BUILD)
