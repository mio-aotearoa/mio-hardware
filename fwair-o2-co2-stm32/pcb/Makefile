BOARD := o2-co2-card
.PHONY: check render
check:
	mkdir -p build
	python3 check_models.py
	python3 check_one_side.py
	kicad-cli sch erc --severity-error --exit-code-violations -o build/erc.rpt $(BOARD).kicad_sch
	kicad-cli pcb drc --severity-error --schematic-parity --exit-code-violations -o build/drc.rpt $(BOARD).kicad_pcb

render:
	mkdir -p build
	kicad-cli pcb render --zoom 0.72 --rotate 25,0,0 -o build/top.png $(BOARD).kicad_pcb
	kicad-cli pcb render --zoom 0.7 --side bottom -o build/bottom.png $(BOARD).kicad_pcb
