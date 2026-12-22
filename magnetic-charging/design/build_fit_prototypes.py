#!/usr/bin/env python3
"""Export the two unpowered MagSafe fit builds using OpenSCAD and KiCad."""

from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

DESIGN = Path(__file__).resolve().parent
PROJECT = DESIGN.parent
VERTEX = re.compile(r"(^\s*vertex\s+)(\S+)\s+(\S+)\s+(\S+)", re.M)
STEP_POINT = re.compile(
    r"CARTESIAN_POINT\('',\(([-+0-9.Ee]+),([-+0-9.Ee]+),([-+0-9.Ee]+)\)\)"
)


def run(*args):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode or re.search(r"^(ERROR|Error):", result.stdout, re.M):
        raise RuntimeError(f"{' '.join(map(str, args))}\n{result.stdout}")
    return result.stdout


def bounds(mesh):
    vertices = [tuple(map(Decimal, match.groups()[1:])) for match in VERTEX.finditer(mesh)]
    return [(min(axis), max(axis)) for axis in zip(*vertices)]


def step_bounds(path):
    points = [tuple(map(Decimal, match.groups())) for match in STEP_POINT.finditer(path.read_text())]
    if not points:
        raise ValueError(f"No STEP points in {path}")
    return [(min(axis), max(axis)) for axis in zip(*points)]


def move(mesh, dx, dy, thickness=None):
    x, y, z = bounds(mesh)
    factor = thickness / (z[1] - z[0]) if thickness is not None else 1

    def translate(match):
        vx, vy, vz = map(Decimal, match.groups()[1:])
        return f"{match[1]}{vx - x[0] + dx} {vy - y[0] + dy} {(vz - z[0]) * factor}"

    return VERTEX.sub(translate, mesh)


def verify_mesh(mesh, expected_solids):
    vertices = [tuple(map(Decimal, match.groups()[1:])) for match in VERTEX.finditer(mesh)]
    edges = defaultdict(list)
    for face, (a, b, c) in enumerate(zip(vertices[::3], vertices[1::3], vertices[2::3])):
        if len({a, b, c}) != 3:
            raise ValueError("Degenerate STL facet")
        for edge in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted(edge))].append(face)
    neighbors = defaultdict(set)
    for faces in edges.values():
        if len(faces) != 2:
            raise ValueError("Non-manifold STL edge")
        a, b = faces
        neighbors[a].add(b)
        neighbors[b].add(a)
    unseen = set(neighbors)
    solids = 0
    while unseen:
        solids += 1
        pending = [unseen.pop()]
        while pending:
            connected = unseen & neighbors[pending.pop()]
            unseen -= connected
            pending.extend(connected)
    if solids != expected_solids:
        raise ValueError(f"Expected {expected_solids} solids, got {solids}")
    return f"{len(vertices) // 3} triangles, {solids} watertight solids"


def export_donor_vrml(mesh, path):
    """Convert the donor STL to KiCad's 2.54 mm VRML units."""
    vertices = {}
    indices = []
    for match in VERTEX.finditer(mesh):
        vertex = tuple(Decimal(value) / Decimal("2.54") for value in match.groups()[1:])
        indices.append(vertices.setdefault(vertex, len(vertices)))
    points = "\n".join("      " + " ".join(f"{value:.8f}" for value in xyz) + ","
                       for xyz in vertices)
    faces = "\n".join(f"      {a}, {b}, {c}, -1,"
                      for a, b, c in zip(indices[::3], indices[1::3], indices[2::3]))
    path.write_text(f"""#VRML V2.0 utf8
Shape {{
  appearance Appearance {{
    material Material {{ diffuseColor 0.72 0.68 0.56 }}
  }}
  geometry IndexedFaceSet {{
    coord Coordinate {{
      point [
{points}
      ]
    }}
    coordIndex [
{faces}
    ]
  }}
}}
""")


def export_board(board, folder, reports, width, depth, thickness):
    name = board.stem
    schematic = board.with_suffix(".kicad_sch")
    declared = re.search(r"\(thickness ([0-9.]+)\)", board.read_text())
    if not declared or Decimal(declared.group(1)) != Decimal(thickness):
        raise ValueError(f"{name} board thickness does not match {thickness} mm")
    stl = folder / f"{name}-fit-gauge.stl"
    run("kicad-cli", "pcb", "export", "stl", "--board-only", "--drill-origin", "-o", stl, board)
    mesh = move(stl.read_text(), 0, 0, Decimal(thickness))
    actual = [hi - lo for lo, hi in bounds(mesh)]
    if any(abs(size - Decimal(wanted)) > Decimal("0.002")
           for size, wanted in zip(actual, (width, depth, thickness))):
        raise ValueError(f"{name} dimensions differ from the fit envelope: {actual}")
    verify_mesh(mesh, 1)
    stl.write_text(mesh)
    step = folder / f"{name}.step"
    run("kicad-cli", "pcb", "export", "step", "--board-only", "--drill-origin", "-o", step, board)
    step_sizes = [hi - lo for lo, hi in step_bounds(step)]
    if any(abs(size - Decimal(wanted)) > Decimal("0.002")
           for size, wanted in zip(step_sizes[:2], (width, depth))):
        raise ValueError(f"{name} STEP plan dimensions differ from the fit envelope: {step_sizes}")
    # KiCad's STEP exporter builds the body from the dielectric layer and adds
    # pad/mask protrusions; allow that small positive overhang but reject a
    # thinner-than-nominal body.
    if not Decimal(thickness) <= step_sizes[2] <= Decimal(thickness) + Decimal("0.05"):
        raise ValueError(f"{name} STEP thickness is outside the expected envelope: {step_sizes[2]}")
    run("kicad-cli", "pcb", "export", "svg", "--mode-single", "--fit-page-to-board",
        "--exclude-drawing-sheet", "--layers", "Edge.Cuts,F.Cu,F.Silkscreen",
        "-o", folder / f"{name}.svg", board)
    run("kicad-cli", "sch", "export", "pdf", "-o", folder / f"{name}-schematic.pdf", schematic)
    strict = ["--exit-code-violations"] if name == "magsafe-flex-tail" else []
    drc = reports / f"{name}-drc.rpt"
    erc = reports / f"{name}-erc.rpt"
    run("kicad-cli", "pcb", "drc", "--schematic-parity", *strict, "-o", drc, board)
    run("kicad-cli", "sch", "erc", *strict, "-o", erc, schematic)
    # The two main boards intentionally leave the eight P1 power pads open for
    # the future conversion stage. Still reject real DRC/ERC errors and any
    # unexpected unconnected or parity count.
    if name == "magsafe-flex-tail":
        if "Found 0 DRC violations" not in drc.read_text() or "Found 0 unconnected pads" not in drc.read_text():
            raise ValueError(f"{name} DRC is not clean")
        if "Errors 0  Warnings 0" not in erc.read_text():
            raise ValueError(f"{name} ERC is not clean")
    else:
        if "Found 0 DRC violations" not in drc.read_text() or "Found 8 unconnected pads" not in drc.read_text():
            raise ValueError(f"{name} DRC changed from the fit-prototype baseline")
        if "Errors 0  Warnings 7" not in erc.read_text():
            raise ValueError(f"{name} ERC changed from the fit-prototype baseline")
    return mesh


def build(output):
    shared, reports = output / "shared", output / "reports"
    source = DESIGN / "magsafe_fit_check.scad"
    for path in (shared, reports):
        path.mkdir(parents=True)
    donor_model = DESIGN / "magsafe_donor_no_flex.scad"
    donor_symbols = PROJECT / "pcb" / "magsafe-donor.kicad_sym"
    for path in (source, donor_model, donor_symbols, DESIGN / "framework_expansion_card_reference.scad"):
        shutil.copy2(path, shared)
    donor_stl = shared / "magsafe-donor-no-flex.stl"
    run("openscad", "-o", donor_stl, donor_model)
    donor_mesh = donor_stl.read_text()
    verify_mesh(donor_mesh, 1)
    export_donor_vrml(donor_mesh, shared / "magsafe-donor-no-flex.wrl")
    run("kicad-cli", "sym", "export", "svg", "--output", f"{shared}/",
        "--symbol", "MagSafe_3_Donor_No_Flex", donor_symbols)
    shared_parts = []
    for part, x, y in (("base_print", 0, 0), ("lid_print", 36, 0), ("dummy_donor_print", 36, 40)):
        target = shared / f"{part}.stl"
        run("openscad", "-o", target, "-D", f'export_part="{part}"', source)
        mesh = move(target.read_text(), x, y)
        verify_mesh(mesh, 1)
        shared_parts.append(mesh)
    checks = []
    for label, candidate, board_dir, name, depth in (
        ("rigid-only", "rigid_tongue", "pcb-only", "magsafe-rigid-tongue", "18.1"),
        ("rigid-plus-flex", "flex_tail", "pcb-and-flex", "magsafe-charge-card", "16.4"),
    ):
        folder = output / label
        folder.mkdir()
        board = PROJECT / "pcb" / board_dir / f"{name}.kicad_pcb"
        main_board = export_board(board, folder, reports, "26", depth, "0.8")
        plate_parts = [*shared_parts, move(main_board, 0, 20)]
        plate_boxes = []
        for part in plate_parts:
            box = bounds(part)
            if any(not any(a[1] < b[0] or b[1] < a[0] for a, b in zip(box, other))
                   for other in plate_boxes):
                raise ValueError(f"Overlapping print plate parts for {label}")
            plate_boxes.append(box)
        facets = "\n".join("\n".join(part.splitlines()[1:-1]) for part in plate_parts)
        plate = f"solid magsafe_fit_plate\n{facets}\nendsolid magsafe_fit_plate\n"
        checks.append(f"{label}: {verify_mesh(plate, 4)}")
        (folder / "print-plate.stl").write_text(plate)
        (folder / "assembly.scad").write_text(
            f'include <../shared/magsafe_fit_check.scad>\nassembly_candidate = "{candidate}";\n'
        )
        run("openscad", "-o", folder / "assembly.csg", folder / "assembly.scad")
    folder = output / "rigid-plus-flex"
    flex_board = PROJECT / "pcb" / "pcb-and-flex" / "magsafe-flex-tail.kicad_pcb"
    export_board(flex_board, folder, reports, "14", "9", "0.2")
    shutil.copy2(DESIGN / "flex-paper-gauge.svg", folder)
    (reports / "geometry-check.txt").write_text("\n".join(checks) + "\n")
    (output / "README.md").write_text(
        "# MagSafe unpowered fit builds\n\n"
        "Print each candidate's print-plate.stl at 100%. Each plate includes the shell, lid, "
        "donor proxy and the exact PCB outline at nominal board thickness. "
        "Candidate B includes a separate flex paper gauge with a 20 mm scale bar. "
        "The shared folder includes the donor symbol library, its preview, and the STL and VRML models. "
        "CAD assemblies use estimated donor dimensions. These are unpowered fit-check files, "
        "not fabrication data: verify the donor terminals, mechanical fit, and power-path design "
        "before fabrication or powered testing.\n"
    )
    for check in checks:
        print(check)


def main():
    destination = PROJECT / "build"
    destination.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination) as temp:
        staging = Path(temp) / "fit-prototypes"
        build(staging)
        archive = Path(temp) / "magsafe-fit-prototypes.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as package:
            for path in sorted(staging.rglob("*")):
                if path.is_file():
                    package.write(path, path.relative_to(staging.parent))
        shutil.copytree(staging, destination / staging.name, dirs_exist_ok=True)
        archive.replace(destination / archive.name)
    print(destination / archive.name)


if __name__ == "__main__":
    main()
