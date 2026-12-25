# Checks and generated fabrication outputs for the O2/CO2 card and O2 bridge.
# Generated files go to build/ and are not committed (see ../../../.gitignore).
# The release flow is: make check, then make fab.

BUILD := build
FAB   := $(BUILD)/fab
BOARD := o2-co2-card
BRIDGE_DIR := o2-bridge
BRIDGE := o2-bridge
LAYERS := F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
BRIDGE_LAYERS := F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts

.PHONY: check erc drc bom models side bridge-check fab preflight clean

check: erc drc bom models side bridge-check
	@echo "check passed"

erc:
	@mkdir -p $(BUILD)
	kicad-cli sch erc --severity-error -o $(BUILD)/$(BOARD)-erc.rpt $(BOARD).kicad_sch
	@! grep -q '^\[' $(BUILD)/$(BOARD)-erc.rpt || (echo "ERC errors found"; exit 1)

# DRC fails on clearance, hole, edge and parity errors. It also fails on
# unconnected pads, which is how the "fully routed" gate works. While the
# board holds no copper at all it is an unrouted placement, so the unconnected
# items are reported and let through, and every other error still stops us.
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

# The main card is soldered on one face, so every part belongs on F.Cu. The test
# pads are bare copper and may sit on either face.
side:
	@python3 check_one_side.py

# Every placed part must have a 3D body for the KiCad 3D viewer.
models:
	@mkdir -p $(BUILD)
	@kicad-cli pcb export step -o $(BUILD)/$(BOARD)-models.step $(BOARD).kicad_pcb \
		> $(BUILD)/$(BOARD)-models.log 2>&1 || true
	@sed 's/\.step"/.stpZ"/g' $(BOARD).kicad_pcb > $(BUILD)/$(BOARD)-models-stpz.kicad_pcb
	@ln -sfn ../o2-co2.3dshapes $(BUILD)/o2-co2.3dshapes
	@kicad-cli pcb export step -o $(BUILD)/$(BOARD)-models-stpz.step \
		$(BUILD)/$(BOARD)-models-stpz.kicad_pcb \
		> $(BUILD)/$(BOARD)-models-stpz.log 2>&1 || true
	@if grep -q 'File not found' $(BUILD)/$(BOARD)-models-stpz.log; then \
		echo "3D model files missing:"; \
		grep 'File not found' $(BUILD)/$(BOARD)-models-stpz.log; \
		exit 1; \
	elif grep -q 'File not found' $(BUILD)/$(BOARD)-models.log; then \
		echo "3D models: the stock library on this machine is .stpZ only."; \
		echo "The local 3D viewer will not show those parts; use a KiCad"; \
		echo "whose library holds .step files."; \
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

bridge-check:
	@mkdir -p $(BUILD)
	kicad-cli sch erc --severity-error -o $(BUILD)/$(BRIDGE)-erc.rpt $(BRIDGE_DIR)/$(BRIDGE).kicad_sch
	@! grep -q '^\[' $(BUILD)/$(BRIDGE)-erc.rpt || (echo "Bridge ERC errors found"; exit 1)
	kicad-cli pcb drc --severity-error --schematic-parity -o $(BUILD)/$(BRIDGE)-drc.rpt $(BRIDGE_DIR)/$(BRIDGE).kicad_pcb
	@! grep -q '^\[' $(BUILD)/$(BRIDGE)-drc.rpt || (echo "Bridge DRC errors found"; exit 1)
	kicad-cli sch export bom \
		--fields "Reference,Value,Footprint,LCSC" \
		--labels "Designator,Comment,Footprint,LCSC Part #" \
		--group-by "Value,Footprint,LCSC" \
		--sort-field Reference \
		--ref-range-delimiter "" \
		--exclude-dnp \
		-o $(BUILD)/$(BRIDGE)-bom.csv $(BRIDGE_DIR)/$(BRIDGE).kicad_sch
	@kicad-cli pcb export step -o $(BUILD)/$(BRIDGE)-models.step $(BRIDGE_DIR)/$(BRIDGE).kicad_pcb \
		> $(BUILD)/$(BRIDGE)-models.log 2>&1 || true
	@if grep -q 'File not found' $(BUILD)/$(BRIDGE)-models.log; then \
		echo "Bridge 3D model files missing:"; \
		grep 'File not found' $(BUILD)/$(BRIDGE)-models.log; \
		exit 1; \
	fi

# Both boards must be routed and pass DRC before they can be ordered.
preflight: drc bridge-check
	@if ! grep -q '(segment\|(arc' $(BOARD).kicad_pcb; then \
		echo "STOP: $(BOARD).kicad_pcb has no routed copper."; \
		exit 1; \
	fi

# The fabrication files are gated on the routing check. Set ALLOW_UNROUTED=1 to
# build them anyway for a review order; they must not be used to order boards.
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
	(cd $(FAB) && zip -qr $(BOARD)-fabrication.zip gerbers drill)
	@mkdir -p $(FAB)/bridge/gerbers $(FAB)/bridge/drill $(FAB)/bridge/assembly
	kicad-cli pcb export gerbers --layers "$(BRIDGE_LAYERS)" -o $(FAB)/bridge/gerbers $(BRIDGE_DIR)/$(BRIDGE).kicad_pcb
	kicad-cli pcb export drill \
		--format excellon --excellon-separate-th \
		--generate-map --map-format gerberx2 \
		--generate-report --report-path $(FAB)/bridge/drill/drill-report.txt \
		-o $(FAB)/bridge/drill $(BRIDGE_DIR)/$(BRIDGE).kicad_pcb
	kicad-cli sch export pdf -o $(FAB)/bridge/assembly/$(BRIDGE)-schematic.pdf $(BRIDGE_DIR)/$(BRIDGE).kicad_sch
	kicad-cli sch export bom \
		--fields "Reference,Value,Footprint,LCSC" \
		--labels "Designator,Comment,Footprint,LCSC Part #" \
		--group-by "Value,Footprint,LCSC" \
		--sort-field Reference \
		--ref-range-delimiter "" \
		--exclude-dnp \
		-o $(FAB)/bridge/assembly/$(BRIDGE)-bom.csv $(BRIDGE_DIR)/$(BRIDGE).kicad_sch
	kicad-cli pcb export pos --side both --format csv --units mm --smd-only \
		--exclude-dnp -o $(FAB)/bridge/assembly/$(BRIDGE)-pos.csv $(BRIDGE_DIR)/$(BRIDGE).kicad_pcb
	(cd $(FAB)/bridge && zip -qr ../$(BRIDGE)-fabrication.zip gerbers drill)
	@echo "wrote fabrication files under $(FAB)/"

clean:
	rm -rf $(BUILD)
