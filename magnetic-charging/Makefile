# Checks and unpowered fit-prototype exports for the magnetic charging card.
# These targets never emit fabrication data. Generated files go to build/.

BUILD := build
KICAD_CLI ?= kicad-cli
OPENSCAD ?= openscad
BOARDS := pcb-and-flex/magsafe-charge-card pcb-and-flex/magsafe-flex-tail pcb-only/magsafe-rigid-tongue

.PHONY: check prototypes stl clean

check:
	@command -v $(KICAD_CLI) >/dev/null 2>&1 || { echo "STOP: $(KICAD_CLI) not found (KiCad 10 required)"; exit 1; }
	@command -v $(OPENSCAD) >/dev/null 2>&1 || { echo "STOP: $(OPENSCAD) not found"; exit 1; }
	@mkdir -p $(BUILD)/reports
	@for b in $(BOARDS); do \
		name=$$(basename $$b); \
		echo "DRC $$name"; \
		$(KICAD_CLI) pcb drc --schematic-parity -o $(BUILD)/reports/$$name-drc.rpt pcb/$$b.kicad_pcb || exit 1; \
		echo "ERC $$name"; \
		$(KICAD_CLI) sch erc -o $(BUILD)/reports/$$name-erc.rpt pcb/$$b.kicad_sch || exit 1; \
	done
	@! grep -q '^\*\* Found [1-9][0-9]* DRC violations' $(BUILD)/reports/*-drc.rpt || { echo "DRC violations found"; exit 1; }
	@! grep -q '^\*\* Found [1-9][0-9]* Footprint errors' $(BUILD)/reports/*-drc.rpt || { echo "Footprint errors found"; exit 1; }
	@! grep -q '^\*\* Found [1-9][0-9]* schematic parity issues' $(BUILD)/reports/*-drc.rpt || { echo "Schematic parity issues found"; exit 1; }
	@! grep -q 'Errors [1-9][0-9]*' $(BUILD)/reports/*-erc.rpt || { echo "ERC errors found"; exit 1; }
	@grep -q '^\*\* Found 8 unconnected pads' $(BUILD)/reports/magsafe-charge-card-drc.rpt && grep -q '^\*\* Found 8 unconnected pads' $(BUILD)/reports/magsafe-rigid-tongue-drc.rpt || { echo "Unexpected main-board unconnected-pad baseline"; exit 1; }
	@grep -q '^\*\* Found 0 unconnected pads' $(BUILD)/reports/magsafe-flex-tail-drc.rpt || { echo "Flex coupon has unconnected pads"; exit 1; }
	@grep -q 'Errors 0  Warnings 7' $(BUILD)/reports/magsafe-charge-card-erc.rpt && grep -q 'Errors 0  Warnings 7' $(BUILD)/reports/magsafe-rigid-tongue-erc.rpt || { echo "Unexpected main-board ERC baseline"; exit 1; }
	@grep -q 'Errors 0  Warnings 0' $(BUILD)/reports/magsafe-flex-tail-erc.rpt || { echo "Flex coupon ERC is not clean"; exit 1; }
	@$(OPENSCAD) -o $(BUILD)/reports/magsafe-fit-check.stl -D 'export_part="print_plate"' design/magsafe_fit_check.scad >/dev/null 2>&1
	@echo "Checks complete. Main boards intentionally report 8 open VBUS/GND pad connections on P1 and 7 single-ended labels; flex coupon must report 0."

prototypes:
	@command -v python3 >/dev/null 2>&1 || { echo "STOP: python3 not found"; exit 1; }
	@python3 design/build_fit_prototypes.py

stl:
	@mkdir -p $(BUILD)/stl
	@$(OPENSCAD) -o $(BUILD)/stl/print_plate.stl -D 'export_part="print_plate"' design/magsafe_fit_check.scad >/dev/null 2>&1
	@$(OPENSCAD) -o $(BUILD)/stl/base_print.stl -D 'export_part="base_print"' design/magsafe_fit_check.scad >/dev/null 2>&1
	@$(OPENSCAD) -o $(BUILD)/stl/lid_print.stl -D 'export_part="lid_print"' design/magsafe_fit_check.scad >/dev/null 2>&1
	@$(OPENSCAD) -o $(BUILD)/stl/dummy_donor_print.stl -D 'export_part="dummy_donor_print"' design/magsafe_fit_check.scad >/dev/null 2>&1

clean:
	@rm -rf $(BUILD)
