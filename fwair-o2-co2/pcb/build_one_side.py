#!/usr/bin/env python3
"""Build the one-side version of the O2/CO2 card.

Every assembled part goes on F.Cu. The ten test pads move to B.Cu: they are
bare copper, they cost nothing to assemble, and they keep the probe points
usable.

The 23 parts that sat on B.Cu cannot simply flip where they are: they sit
under the RP2354A. The O2 front-end therefore moves south of the thermal
slots, beside the J1 pod pads, and the two analog rows it frees take the MCU
decoupling. That keeps the decoupling 3 to 5 mm from U1.

The routing is dropped. The parts move, so the tracks no longer fit and have
to be drawn again in the GUI. The script writes an unrouted placement, the
same way build_board.py does.

Run from anywhere: python3 build_one_side.py
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "o2-co2-card.kicad_pcb"
DST = ROOT / "build" / "o2-co2-card-1side.kicad_pcb"

# O2 front-end, moved south of the slots. Each entry is (x, y, rotation).
# U5 sits 2.0 mm right of the sensor island and 0.6 mm from the H2 boss.
ANALOG_MOVE = {
    "U5": (145.2, 147.3, 0),
    "R12": (144.0, 149.9, 0),
    "R13": (146.0, 149.9, 0),
    "R14": (148.0, 149.9, 0),
    "R15": (150.0, 149.9, 0),
    "C29": (144.0, 151.3, 0),
    "C25": (146.0, 151.3, 0),
    "R16": (148.0, 151.3, 0),
    "R17": (150.0, 151.3, 0),
    "C26": (144.0, 152.7, 0),
    "C27": (146.0, 152.7, 0),
    "R18": (148.0, 152.7, 0),
    "C28": (150.0, 152.7, 0),
}

# Parts that were on B.Cu, flipped to F.Cu at a new place.
FLIP_TO_TOP = {
    # One row 1.0 mm below the U1 courtyard: the closest decoupling.
    "C8": (145.2, 138.45, 180),
    "C9": (147.2, 138.45, 180),
    "C10": (149.2, 138.45, 180),
    "C11": (151.2, 138.45, 180),
    # The two rows the O2 front-end left behind.
    "C12": (131.0, 141.2, 180),
    "C13": (133.0, 141.2, 180),
    "C14": (135.0, 141.2, 180),
    "C15": (137.0, 141.2, 180),
    "C16": (139.0, 141.2, 180),
    "C17": (141.0, 141.2, 180),
    "C22": (143.0, 141.2, 180),
    "C18": (131.0, 142.7, 180),
    "C19": (133.0, 142.7, 180),
    "C1": (135.0, 142.7, 180),
    "C2": (137.0, 142.7, 180),
    "C3": (139.0, 142.7, 180),
    "C4": (141.0, 142.7, 180),
    "R4": (143.0, 142.7, 180),
    "R6": (145.0, 142.7, 180),
    "R7": (147.0, 142.7, 180),
    "R8": (149.0, 142.7, 180),
    "R9": (151.2, 142.7, 180),
    # The core inductor stays above U1, where it was, now on the top face.
    "L1": (149.95, 128.45, 0),
}

TEST_PADS = {f"TP{i}" for i in range(1, 11)}

ROUTING = ("segment", "via", "zone")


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


def iter_blocks(text, kind):
    """Yield (start, end) for each top-level block of the given kind."""
    i = 0
    pattern = re.compile(rf"^\t\({kind}\b", re.M)
    while True:
        m = pattern.search(text, i)
        if not m:
            return
        j = m.start()
        k = block_end(text, j + 1)
        yield j, k + 1
        i = k + 1


def tidy(text):
    """Drop the -0 that mirroring leaves behind."""
    return re.sub(r"-0(?=[ )\n])", "0", text)


def mirror_local(block):
    """Mirror a footprint body about its own Y axis, the way a flip does."""
    def mir(m):
        x, y, rest = m.group(1), m.group(2), m.group(3) or ""
        sign = "" if x.startswith("-") else "-"
        x = sign + x.lstrip("-")
        if rest.strip():
            a = rest.strip()
            sign = "" if a.startswith("-") else "-"
            rest = " " + sign + a.lstrip("-")
        return f"(at {x} {y}{rest})"

    block = re.sub(r"\(at ([-0-9.]+) ([-0-9.]+)((?: [-0-9.]+)?)\)", mir, block)
    for tag in ("start", "end", "center"):
        block = re.sub(
            rf"\({tag} ([-0-9.]+) ([-0-9.]+)\)",
            lambda m, t=tag: f"({t} "
            + ("" if m.group(1).startswith("-") else "-")
            + m.group(1).lstrip("-")
            + f" {m.group(2)})",
            block,
        )
    block = re.sub(
        r"\(xy ([-0-9.]+) ([-0-9.]+)\)",
        lambda m: "(xy "
        + ("" if m.group(1).startswith("-") else "-")
        + m.group(1).lstrip("-")
        + f" {m.group(2)})",
        block,
    )
    return tidy(block)


def set_text_mirror(block, mirror):
    """Add or drop the mirror flag on every text effect in a footprint."""
    lines = block.splitlines(keepends=True)
    out = []
    depth_stack = []
    inside = []          # indent of each open (effects ...) block
    has_justify = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("(effects"):
            inside.append(len(line) - len(line.lstrip()))
            has_justify.append(False)
        elif inside:
            if stripped.startswith("(justify"):
                if not mirror:
                    continue
                has_justify[-1] = mirror
            elif stripped == ")" and len(line) - len(line.lstrip()) == inside[-1]:
                if mirror and not has_justify[-1]:
                    out.append(" " * (inside[-1] + 1) + "(justify mirror)\n")
                inside.pop()
                has_justify.pop()
        out.append(line)
    return "".join(out)


def set_position(block, x, y, rot):
    block = re.sub(
        r"\n\t\t\(at [-0-9.]+ [-0-9.]+(?: [-0-9.]+)?\)",
        f"\n\t\t(at {x:g} {y:g}" + (f" {rot:g}" if rot else "") + ")",
        block,
        count=1,
    )
    return block


SIDE = {
    "B.Cu": "F.Cu",
    "B.Mask": "F.Mask",
    "B.Paste": "F.Paste",
    "B.SilkS": "F.SilkS",
    "B.Fab": "F.Fab",
    "B.CrtYd": "F.CrtYd",
}


def to_top(block, x, y, rot):
    for old, new in SIDE.items():
        block = block.replace(f'"{old}"', f'"{new}"')
    head, sep, body = block.partition("\n\t\t(at ")
    body = sep + body
    body = mirror_local(body)
    body = set_text_mirror(body, False)
    return set_position(head + body, x, y, rot)


def to_bottom(block):
    for old, new in SIDE.items():
        block = block.replace(f'"{new}"', f'"{old}"')
    return set_text_mirror(block, True)


def main():
    text = SRC.read_text()

    # Drop the routing: the parts move, so every track and pour is wrong now.
    spans = []
    for kind in ROUTING:
        spans += list(iter_blocks(text, kind))
    for start, end in sorted(spans, reverse=True):
        text = text[:start] + text[end:]

    out = []
    pos = 0
    moved = 0
    for start, end in iter_blocks(text, "footprint"):
        block = text[start:end]
        out.append(text[pos:start])
        pos = end
        ref = re.search(r'"Reference" "([^"]+)"', block).group(1)
        if ref in FLIP_TO_TOP:
            x, y, rot = FLIP_TO_TOP[ref]
            block = to_top(block, x, y, rot)
            moved += 1
        elif ref in ANALOG_MOVE:
            x, y, rot = ANALOG_MOVE[ref]
            block = set_position(block, x, y, rot)
            moved += 1
        elif ref in TEST_PADS:
            block = to_bottom(block)
        out.append(block)
    out.append(text[pos:])
    text = "".join(out)

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(text)
    print(f"wrote {DST.relative_to(ROOT)}: {moved} parts moved, routing dropped")


if __name__ == "__main__":
    main()
