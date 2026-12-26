# Checks and generated outputs for the FW16 free USB-A card.
# Generated files go to build/ and are not committed.

BUILD := build
FAB   := $(BUILD)/fab
STL   := $(BUILD)/stl
BOARDS := normal_pcb flex_pcb
LAYERS_NORMAL := F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
# The flex F.Fab layer holds the 0.30 +/- 0.05 mm total-thickness stiffener note.
LAYERS_FLEX := F.Cu,F.Paste,F.Silkscreen,F.Mask,Edge.Cuts,F.Fab

.PHONY: check erc drc render bom fab stl preflight clean

check: erc drc render

erc:
	@mkdir -p $(BUILD)
	@for b in $(BOARDS); do \
		echo "ERC $$b"; \
		kicad-cli sch erc --severity-error -o $(BUILD)/$$b-erc.rpt $$b.kicad_sch || exit 1; \
	done
	@! grep -q '^\[.*\]:' $(BUILD)/*-erc.rpt 2>/dev/null || (echo "ERC errors found"; exit 1)

# DRC runs at full severity: the card must have 0 violations and 0 warnings.
drc:
	@mkdir -p $(BUILD)
	@for b in $(BOARDS); do \
		echo "DRC $$b"; \
		kicad-cli pcb drc --schematic-parity -o $(BUILD)/$$b-drc.rpt $$b.kicad_pcb || exit 1; \
	done
	@! grep -q '^\[.*\]:' $(BUILD)/*-drc.rpt 2>/dev/null || (echo "DRC errors found"; exit 1)

# STL export only: PNG preview needs an OpenGL context and fails headless.
render:
	@mkdir -p $(BUILD)
	openscad -o $(BUILD)/case-shell.stl -D 'part="shell"' case.scad
	openscad -o $(BUILD)/assembly.stl dual_usb_expansion.scad

bom:
	@mkdir -p $(BUILD)
	@for b in $(BOARDS); do \
		echo "BOM $$b"; \
		kicad-cli sch export bom --exclude-dnp -o $(BUILD)/$$b-bom.csv $$b.kicad_sch || exit 1; \
	done

# A board without placed footprints and routed copper cannot be fabricated.
# Override with FORCE=1 only to exercise the export path on a placeholder board.
preflight:
	@for b in $(BOARDS); do \
		if [ "$(FORCE)" != "1" ]; then \
			if ! grep -q '(footprint' $$b.kicad_pcb; then \
				echo "STOP: $$b.kicad_pcb has no footprints."; \
				echo "It is a planning outline, not a fabrication release."; \
				echo "Run 'make fab FORCE=1' only to test the export path."; \
				exit 1; \
			fi; \
			if ! grep -q '(segment' $$b.kicad_pcb; then \
				echo "STOP: $$b.kicad_pcb has no routed copper."; \
				echo "Place and route all parts and pass 'make check' first."; \
				exit 1; \
			fi; \
		fi; \
	done

# PCB package: Gerbers, drill files and report, zip archive.
# Assembly files: schematic PDF, BOM CSV and position CSV per board.
fab: check preflight
	@mkdir -p $(FAB)/assembly
	@for b in $(BOARDS); do \
		echo "FAB $$b"; \
		rm -rf $(FAB)/$$b $(FAB)/$$b-fabrication.zip; \
		mkdir -p $(FAB)/$$b; \
		if [ $$b = flex_pcb ]; then layers="$(LAYERS_FLEX)"; else layers="$(LAYERS_NORMAL)"; fi; \
		kicad-cli pcb export gerbers --layers "$$layers" -o $(FAB)/$$b/ $$b.kicad_pcb || exit 1; \
		kicad-cli pcb export drill \
			--format excellon --excellon-separate-th \
			--generate-map --map-format gerberx2 \
			--generate-report --report-path $(FAB)/$$b/drill-report.txt \
			-o $(FAB)/$$b/ $$b.kicad_pcb || exit 1; \
		kicad-cli sch export pdf -o $(FAB)/$$b-schematic.pdf $$b.kicad_sch || exit 1; \
		kicad-cli sch export bom --exclude-dnp \
			-o $(FAB)/assembly/$$b-bom.csv $$b.kicad_sch || exit 1; \
		kicad-cli pcb export pos --side both --format csv --units mm \
			--smd-only --exclude-dnp \
			-o $(FAB)/assembly/$$b-pos.csv $$b.kicad_pcb || exit 1; \
		(cd $(FAB) && zip -qr $$b-fabrication.zip $$b) || exit 1; \
	done
	@echo "wrote fabrication files under $(FAB)/"

stl:
	@mkdir -p $(STL)
	openscad -o $(STL)/shell.stl -D 'part="shell"' case.scad
	openscad -o $(STL)/cover.stl -D 'part="cover"' case.scad
	openscad -o $(STL)/pcb.stl   -D 'part="pcb"'   case.scad

clean:
	rm -rf $(BUILD)
