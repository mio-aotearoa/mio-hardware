# Checks and generated outputs for the FW16 free USB-A card.
# Generated files go to build/ and are not committed.

BUILD := build
FAB   := $(BUILD)/fab
STL   := $(BUILD)/stl
BOARDS := normal_pcb flex_pcb

.PHONY: check erc drc render fab stl preflight clean

check: erc drc render

erc:
	@mkdir -p $(BUILD)
	@for b in $(BOARDS); do \
		echo "ERC $$b"; \
		kicad-cli sch erc --severity-error -o $(BUILD)/$$b-erc.rpt $$b.kicad_sch || exit 1; \
	done
	@! grep -q '^\\[.*\\]:' $(BUILD)/*-erc.rpt 2>/dev/null || (echo "ERC errors found"; exit 1)

drc:
	@mkdir -p $(BUILD)
	@for b in $(BOARDS); do \
		echo "DRC $$b"; \
		kicad-cli pcb drc --severity-error --schematic-parity -o $(BUILD)/$$b-drc.rpt $$b.kicad_pcb || exit 1; \
	done
	@! grep -q '^\\[.*\\]:' $(BUILD)/*-drc.rpt 2>/dev/null || (echo "DRC errors found"; exit 1)

# STL export only: PNG preview needs an OpenGL context and fails headless.
render:
	@mkdir -p $(BUILD)
	openscad -o $(BUILD)/case-shell.stl -D 'part="shell"' case.scad
	openscad -o $(BUILD)/assembly.stl dual_usb_expansion.scad

# A board with no footprints cannot be fabricated. Override with FORCE=1
# to exercise the export path on a placeholder board.
preflight:
	@for b in $(BOARDS); do \
		if ! grep -q '(footprint ' $$b.kicad_pcb && [ "$(FORCE)" != "1" ]; then \
			echo "STOP: $$b.kicad_pcb has no footprints, no copper and no routing."; \
			echo "It is a planning outline, not a release candidate."; \
			echo "Run 'make fab FORCE=1' only to test the export path."; \
			exit 1; \
		fi; \
	done

fab: preflight
	@mkdir -p $(FAB)
	@for b in $(BOARDS); do \
		echo "FAB $$b"; \
		kicad-cli pcb export gerbers -o $(FAB)/$$b/ $$b.kicad_pcb || exit 1; \
		kicad-cli pcb export drill -o $(FAB)/$$b/ $$b.kicad_pcb || exit 1; \
		kicad-cli sch export pdf -o $(FAB)/$$b-schematic.pdf $$b.kicad_sch || exit 1; \
	done

stl:
	@mkdir -p $(STL)
	openscad -o $(STL)/shell.stl -D 'part="shell"' case.scad
	openscad -o $(STL)/cover.stl -D 'part="cover"' case.scad
	openscad -o $(STL)/pcb.stl   -D 'part="pcb"'   case.scad

clean:
	rm -rf $(BUILD)
