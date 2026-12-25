#!/usr/bin/env python3
"""Check that the card is built to be soldered on one face.

Every part must sit on F.Cu. The ten test pads are bare copper, so they do not
need soldering and may sit on either face; the check reports where they are.
Run from the pcb directory, or as `make side`.
"""

from pathlib import Path
import re

BOARD = Path(__file__).resolve().parent / "o2-co2-card.kicad_pcb"
TEST_PADS = {f"TP{i}" for i in range(1, 11)}


def block_end(text, start):
    depth = 0
    i = start
    while True:
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        elif c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        i += 1


def main():
    text = BOARD.read_text()
    bad = []
    tests = {"F.Cu": 0, "B.Cu": 0}
    parts = 0
    i = 0
    while True:
        j = text.find("\t(footprint ", i)
        if j < 0:
            break
        k = block_end(text, j + 1)
        block = text[j : k + 1]
        i = k + 1
        ref = re.search(r'"Reference" "([^"]+)"', block).group(1)
        layer = re.search(r'\n\t\t\(layer "([^"]+)"\)', block).group(1)
        if ref in TEST_PADS:
            tests[layer] = tests.get(layer, 0) + 1
        elif layer != "F.Cu":
            parts += 1
            bad.append(f"{ref} on {layer}")

    if bad:
        print("parts on the bottom face:")
        for line in bad:
            print(f"  {line}")
        return 1

    print(
        "one-side check: every part is on F.Cu; "
        f"test pads {tests.get('F.Cu', 0)} on F.Cu, {tests.get('B.Cu', 0)} on B.Cu"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
