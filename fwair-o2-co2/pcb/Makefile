# Checks and generated fabrication outputs for the single-PCB O2/CO2 card.
# Generated files go to build/ and are not committed (see ../../.gitignore).
# The release flow is: make check, then make fab.

BUILD := build
FAB   := $(BUILD)/fab
BOARD := o2-co2-card
LAYERS := F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts

.PHONY: check erc drc bom models side fab preflight clean

check: erc drc bom models side
	@echo "check passed"

erc:
	@mkdir -p $(BUILD)
	kicad-cli sch erc --severity-error -o $(BUILD)/$(BOARD)-erc.rpt $(BOARD).kicad_sch
	@! grep -q '^\[' $(BUILD)/$(BOARD)-erc.rpt || (echo "ERC errors found"; exit 1)

drc:
	@mkdir -p $(BUILD)
	kicad-cli pcb drc --severity-error --schematic-parity -o $(BUILD)/$(BOARD)-drc.rpt $(BOARD).kicad_pcb
	@if grep -q '(segment\|(arc' $(BOARD).kicad_pcb; then \
		! grep -q '^\[' $(BUILD)/$(BOARD)-drc.rpt || (echo "DRC errors found"; exit 1); \
	else \
		if grep '^\[' $(BUILD)/$(BOARD)-drc.rpt | grep -v '^\[unconnected_items\]' | grep -q .; then \
			echo "DRC errors found"; exit 1; \
		fi; \
		echo "board is an unrouted placement:"; \
		grep -c '^\[unconnected_items\]' $(BUILD)/$(BOARD)-drc.rpt | sed 's/^/  unconnected items: /'; \
	fi

# Every assembled part belongs on F.Cu (single-sided SMT). Test pads are bare copper on B.Cu.
side:
	@python3 check_one_side.py

models:
	@mkdir -p $(BUILD)
	@python3 check_models.py
	@kicad-cli pcb export step -o $(BUILD)/$(BOARD)-models.step $(BOARD).kicad_pcb \
		> $(BUILD)/$(BOARD)-models.log 2>&1 || true
	@sed 's/\.step"/.stpZ"/g' $(BOARD).kicad_pcb > $(BUILD)/$(BOARD)-models-stpz.kicad_pcb
	@ln -sfn ../o2-co2.3dshapes $(BUILD)/o2-co2.3dshapes
	@kicad-cli pcb export step -o $(BUILD)/$(BOARD)-models-stpz.step \
		$(BUILD)/$(BOARD)-models-stpz.kicad_pcb \
		> $(BUILD)/$(BOARD)-models-stpz.log 2>&1 || true
	@if grep -q 'File not found' $(BUILD)/$(BOARD)-models.log; then \
		if ! grep -q 'File not found' $(BUILD)/$(BOARD)-models-stpz.log; then \
			echo "3D models: the stock library on this machine is .stpZ only."; \
			echo "The local 3D viewer will not show those parts; use a KiCad"; \
			echo "whose library holds .step files."; \
		else \
			echo "3D model files missing:"; \
			grep 'File not found' $(BUILD)/$(BOARD)-models.log; \
			exit 1; \
		fi; \
	else \
		echo "3D models: all found"; \
	fi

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

preflight: drc
	@if ! grep -q '(segment\|(arc' $(BOARD).kicad_pcb; then \
		echo "STOP: $(BOARD).kicad_pcb has no routed copper."; \
		exit 1; \
	fi

fab: $(if $(filter 1,$(ALLOW_UNROUTED)),,preflight)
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
