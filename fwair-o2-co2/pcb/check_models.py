#!/usr/bin/env python3
"""Check that every 3D model the board asks for exists.

A wrong path or a wrong extension (for example `.step` where the stock
library has `.stpZ`) makes the part invisible in the 3D viewer. This check
expands ${KIPRJMOD} and ${KICAD10_3DMODEL_DIR} and looks for each model file.
Run from the pcb directory, or as `make models`.
"""

from pathlib import Path
import glob
import os
import re
import sys

HERE = Path(__file__).resolve().parent
BOARD = HERE / "o2-co2-card.kicad_pcb"

STOCK_DIRS = (
    "/usr/share/kicad/3dmodels",
    "/usr/local/share/kicad/3dmodels",
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels",
)


def stock_model_dir():
    env = os.environ.get("KICAD10_3DMODEL_DIR")
    if env and os.path.isdir(env):
        return env
    found = glob.glob("/nix/store/*kicad-packages3d*/share/kicad/3dmodels")
    for path in sorted(found):
        if os.path.isdir(path):
            return path
    for path in STOCK_DIRS:
        if os.path.isdir(path):
            return path
    return None


def main():
    stock = stock_model_dir()
    models = re.findall(r'\(model "([^"]+)"', BOARD.read_text())
    missing = []
    for model in models:
        path = model.replace("${KIPRJMOD}", str(HERE))
        if "${KICAD10_3DMODEL_DIR}" in path:
            if stock is None:
                missing.append(f"{model} (KICAD10_3DMODEL_DIR not found)")
                continue
            path = path.replace("${KICAD10_3DMODEL_DIR}", stock)
        if not os.path.exists(path):
            missing.append(model)

    if missing:
        print("3D model files missing:")
        for item in sorted(set(missing)):
            print(f"  {item}")
        return 1

    print(f"3D models: all {len(models)} references found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
