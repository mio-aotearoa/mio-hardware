#!/usr/bin/env python3
"""Build the O2 and CO2 Framework card PCB from the fwair Rev A card.

Run with a Python that can import KiCad 10's pcbnew module:

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3.9 \
        fwair-o2-co2/pcb/build_board.py

The script loads fwair/pcb/fwair-21voc-card.kicad_pcb, keeps its routed
RP2354A and USB-C block, and replaces the 21VOC relief and J3 pads with the
O2/CO2 sensor block from fwair-o2-co2/card-plan.md:

- Two 1.0 mm thermal-relief slots at case Y = 12.0..13.0.
- STCC4 U3, SHT40 U4, O2 front-end U5, and the J1 pod cable pads.
- STCC4 pull-ups and decoupling, the O2 bias network, TIA, and ADC filter.
- U1 pin 27 (GPIO16) = CO2_SDA, pin 28 (GPIO17) = CO2_SCL, pin 40
  (GPIO26/ADC0) = O2_ADC. The CO2 pair is on I2C0; GPIO4/GPIO5 on the left
  column have no second escape channel.

Tracks that cross the new slots and the removed sensor nets are deleted so
the router can reconnect them. The script writes o2-co2-card.kicad_pcb as an
unrouted placement: it reads the fwair base board, not the routed card, so
running it discards the hand routing. Route in the GUI, then run make check.

The card board is now the one-side layout: every part on F.Cu, the test pads
on B.Cu. This script still builds the earlier two-sided placement, so running
it on the current board puts 23 parts back on B.Cu. Keep it for a return to
two-sided assembly only.
"""

from __future__ import annotations

import glob
import os
import sys
from pathlib import Path

try:
    import pcbnew
except ModuleNotFoundError:
    for pattern in (
        "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/*/lib/python*/site-packages",
        "/nix/store/*kicad-base-10.*/lib/python*/site-packages",
    ):
        candidates = glob.glob(pattern)
        if candidates:
            sys.path.insert(0, candidates[0])
            break
    import pcbnew

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "fwair/pcb/fwair-21voc-card.kicad_pcb"
OUT = Path(__file__).with_name("o2-co2-card.kicad_pcb")
LOCAL_LIB = str(Path(__file__).with_name("o2-co2.pretty"))

footprint_roots = [
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints",
    *glob.glob("/nix/store/*kicad-footprints-*/share/kicad/footprints"),
]
FP_ROOT = next((p for p in footprint_roots if os.path.isdir(p)), None)
if FP_ROOT is None:
    raise SystemExit("KiCad footprint library not found")

SLOTS = [(128.2, 144.0, 135.8, 145.0), (144.2, 144.0, 151.8, 145.0)]
RELIEF = (130.0, 138.5, 150.0, 155.0)


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def vec(x: float, y: float) -> "pcbnew.VECTOR2I":
    return pcbnew.VECTOR2I(mm(x), mm(y))


def fp_load(lib: str, name: str):
    path = lib if os.path.isdir(lib) else os.path.join(FP_ROOT, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {lib}:{name}")
    return fp


# Reference: (library, footprint, value, x, y, rotation, side)
NEW_COMPONENTS = {
    "U3": (LOCAL_LIB, "STCC4", "STCC4", 140.0, 150.8, 90, "F"),
    "U4": (LOCAL_LIB, "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "SHT40", 140.0, 147.4, 0, "F"),
    "U5": ("Package_SO", "VSSOP-8_3x3mm_P0.65mm", "OPA2391", 133.5, 142.0, 0, "F"),
    "J1": (LOCAL_LIB, "J1_4x_Pad_1.2x2.5mm", "O2_POD_PADS", 134.0, 154.0, 0, "F"),
    "R10": ("Resistor_SMD", "R_0402_1005Metric", "2.2k", 143.0, 139.6, 0, "F"),
    "R11": ("Resistor_SMD", "R_0402_1005Metric", "2.2k", 145.2, 139.6, 0, "F"),
    "C23": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 147.4, 139.6, 0, "F"),
    "C24": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 149.6, 139.6, 0, "F"),
    "C29": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 138.0, 141.2, 0, "F"),
    "R12": ("Resistor_SMD", "R_0402_1005Metric", "10k", 140.0, 141.2, 0, "F"),
    "R13": ("Resistor_SMD", "R_0402_1005Metric", "10k", 142.0, 141.2, 0, "F"),
    "R14": ("Resistor_SMD", "R_0402_1005Metric", "10k", 144.0, 141.2, 0, "F"),
    "R15": ("Resistor_SMD", "R_0402_1005Metric", "18k", 146.0, 141.2, 0, "F"),
    "C25": ("Capacitor_SMD", "C_0402_1005Metric", "1uF", 148.2, 141.2, 0, "F"),
    "C26": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 138.0, 142.7, 0, "F"),
    "R16": ("Resistor_SMD", "R_0402_1005Metric", "100", 140.0, 142.7, 0, "F"),
    "R17": ("Resistor_SMD", "R_0402_1005Metric", "1k", 142.0, 142.7, 0, "F"),
    "C27": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 144.0, 142.7, 0, "F"),
    "R18": ("Resistor_SMD", "R_0402_1005Metric", "20k", 146.0, 142.7, 0, "F"),
    "C28": ("Capacitor_SMD", "C_0402_1005Metric", "10nF", 148.2, 142.7, 0, "F"),
}

# Bench test pads. They sit at the exposed end, left of the O2 pod pads, so
# the 1.0 mm pads and their 2.1 mm courtyards do not overlap other parts.
# Reference designators must not end in a letter: kicad-cli then counts the
# part as unannotated and refuses to export a BOM. The net name is on the pad.
NEW_TESTPADS = {
    "TP9": ("CO2_SDA", 151.6, 139.8),
    "TP10": ("CO2_SCL", 151.5, 141.9),
}

NET_PADS = {
    "U3": {
        "1": "CO2_SCL", "2": "SHT_SDA", "3": "GND", "4": "GND",
        "5": "CO2_SDA", "6": "SENSOR_VCC", "7": "SENSOR_VCC", "8": "SHT_SCL",
    },
    "U4": {"1": "SHT_SDA", "2": "SHT_SCL", "3": "SENSOR_VCC", "4": "GND"},
    "U5": {
        "1": "O2_CE_DRV", "2": "O2_RE", "3": "O2_VRE", "4": "GND",
        "5": "O2_VBIAS", "6": "O2_WE", "7": "O2_TIA", "8": "SENSOR_VCC",
    },
    "J1": {"1": "O2_WE", "2": "O2_RE", "3": "O2_CE", "4": "GND"},
    "R10": {"1": "SENSOR_VCC", "2": "CO2_SDA"},
    "R11": {"1": "SENSOR_VCC", "2": "CO2_SCL"},
    "C23": {"1": "SENSOR_VCC", "2": "GND"},
    "C24": {"1": "SENSOR_VCC", "2": "GND"},
    "C29": {"1": "SENSOR_VCC", "2": "GND"},
    "R12": {"1": "SENSOR_VCC", "2": "O2_VBIAS"},
    "R13": {"1": "O2_VBIAS", "2": "GND"},
    "R14": {"1": "SENSOR_VCC", "2": "O2_VRE"},
    "R15": {"1": "O2_VRE", "2": "GND"},
    "C25": {"1": "O2_VBIAS", "2": "GND"},
    "C26": {"1": "O2_VRE", "2": "GND"},
    "R16": {"1": "O2_CE_DRV", "2": "O2_CE"},
    "R17": {"1": "O2_TIA", "2": "O2_ADC"},
    "C27": {"1": "O2_ADC", "2": "GND"},
    "R18": {"1": "O2_WE", "2": "O2_TIA"},
    "C28": {"1": "O2_WE", "2": "O2_TIA"},
}

# U1 pad number -> net (RP2350A QFN-60: 7 = GPIO4, 8 = GPIO5, 40 = GPIO26/ADC0).
# CO2 I2C on GPIO16/GPIO17 (I2C0), which have a clear escape to the south.
U1_NETS = {"27": "CO2_SDA", "28": "CO2_SCL", "40": "O2_ADC"}
U1_CLEAR = ("2", "3")

# Keepouts are added after routing, not exported to the Specctra router.
KEEPOUTS = []


def seg_hits_rect(x1, y1, x2, y2, rect, margin):
    x0, y0, xa, ya = rect
    x0 -= margin
    y0 -= margin
    xa += margin
    ya += margin
    # Liang-Barsky clip test.
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - x0), (dx, xa - x1), (-dy, y1 - y0), (dy, ya - y1)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return t0 <= t1


def remove_relief(board):
    for d in list(board.GetDrawings()):
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        bb = d.GetBoundingBox()
        x0, y0 = pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY())
        x1, y1 = x0 + pcbnew.ToMM(bb.GetWidth()), y0 + pcbnew.ToMM(bb.GetHeight())
        if x0 >= RELIEF[0] - 0.1 and y0 >= RELIEF[1] - 0.1 and x1 <= RELIEF[2] + 0.1 and y1 <= RELIEF[3] + 0.1:
            board.Delete(d)
    # Round the slot ends: JLCPCB cuts slots with a router, so a square corner
    # is not supported. A 0.5 mm radius keeps the 1.0 mm width and the length.
    for x0, y0, x1, y1 in SLOTS:
        r = (y1 - y0) / 2
        cx0, cx1, cy = x0 + r, x1 - r, (y0 + y1) / 2
        for a, b in (((cx0, y0), (cx1, y0)), ((cx1, y1), (cx0, y1))):
            sh = pcbnew.PCB_SHAPE(board)
            sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
            sh.SetStart(vec(*a))
            sh.SetEnd(vec(*b))
            sh.SetLayer(pcbnew.Edge_Cuts)
            sh.SetWidth(mm(0.05))
            board.Add(sh)
        for a, m, b in (((cx1, y0), (x1, cy), (cx1, y1)), ((cx0, y1), (x0, cy), (cx0, y0))):
            sh = pcbnew.PCB_SHAPE(board)
            sh.SetShape(pcbnew.SHAPE_T_ARC)
            sh.SetArcGeometry(vec(*a), vec(*m), vec(*b))
            sh.SetLayer(pcbnew.Edge_Cuts)
            sh.SetWidth(mm(0.05))
            board.Add(sh)


def remove_slot_crossings(board):
    """Delete old tracks that cross the new thermal slots."""
    removed = 0
    for t in list(board.GetTracks()):
        if isinstance(t, pcbnew.PCB_VIA):
            x, y = pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)
            if any(seg_hits_rect(x, y, x, y, r, 0.45) for r in SLOTS):
                board.Delete(t)
                removed += 1
            continue
        s, e = t.GetStart(), t.GetEnd()
        x1, y1, x2, y2 = (pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y))
        if any(seg_hits_rect(x1, y1, x2, y2, r, 0.45) for r in SLOTS):
            board.Delete(t)
            removed += 1
    return removed


def strip_silkscreen(board):
    """Hide reference/value fields and delete silkscreen graphics like fwair."""
    for fp in board.GetFootprints():
        for text in (fp.Reference(), fp.Value()):
            text.SetVisible(False)
        for item in list(fp.GraphicalItems()):
            layer = item.GetLayer()
            if layer in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                fp.Delete(item)


# The SHT40 datasheet allows no copper under the sensor except at the pads.
# Its footprint carries that rule area for F.Cu. Repeat the same shape on the
# inner and bottom layers so no trace runs under the package.
SHT40_POLY = [
    (0.75, -0.55), (0.45, -0.55), (0.45, -0.25), (0.75, -0.25), (0.75, 0.25),
    (0.45, 0.25), (0.45, 0.55), (0.75, 0.55), (0.75, 0.75), (-0.75, 0.75),
    (-0.75, 0.55), (-0.45, 0.55), (-0.45, 0.25), (-0.75, 0.25), (-0.75, -0.25),
    (-0.45, -0.25), (-0.45, -0.55), (-0.75, -0.55), (-0.75, -0.75), (0.75, -0.75),
]
SHT40_AT = (140.0, 147.4)


def add_sht40_inner_keepout(board):
    zone = pcbnew.ZONE(board)
    zone.SetNet(board.FindNet("GND"))
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    outline = zone.Outline()
    outline.NewOutline()
    for dx, dy in SHT40_POLY:
        outline.Append(mm(SHT40_AT[0] + dx), mm(SHT40_AT[1] + dy))
    layers = pcbnew.LSET()
    for layer in (pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        layers.AddLayer(layer)
    zone.SetLayerSet(layers)
    zone.SetZoneName("SHT40 no copper inner")
    board.Add(zone)


# The card carries a GND pour on both outer layers. The pour must not fill
# under the STCC4 cap, because copper there couples the thermal-conductivity
# sensor to the board. Tracks and vias stay allowed in that area.
STCC4_AT = (140.0, 150.8)
_POLY_KEEP: list = []


def add_gnd_pours(board):
    outline = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outline, True)
    # SetOutline keeps a pointer to this polygon, not a copy, so hold it for
    # as long as the board lives.
    _POLY_KEEP.append(outline)
    gnd = board.FindNet("GND")
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetNet(gnd)
        zone.SetLayer(layer)
        zone.SetOutline(outline)
        zone.SetLocalClearance(mm(0.2))
        zone.SetMinThickness(mm(0.2))
        zone.SetThermalReliefGap(mm(0.3))
        zone.SetThermalReliefSpokeWidth(mm(0.4))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        zone.SetZoneName("GND pour %s" % board.GetLayerName(layer))
        board.Add(zone)

    zone = pcbnew.ZONE(board)
    zone.SetNet(gnd)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowTracks(False)
    zone.SetDoNotAllowVias(False)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in ((STCC4_AT[0] - 1.5, STCC4_AT[1] - 2.0), (STCC4_AT[0] + 1.5, STCC4_AT[1] - 2.0),
                 (STCC4_AT[0] + 1.5, STCC4_AT[1] + 2.0), (STCC4_AT[0] - 1.5, STCC4_AT[1] + 2.0)):
        outline.Append(mm(x), mm(y))
    zone.SetLayerSet(pcbnew.LSET.AllCuMask())
    zone.SetZoneName("STCC4 no pour")
    board.Add(zone)


def add_keepout(board, net, name, x0, y0, x1, y1):
    zone = pcbnew.ZONE(board)
    zone.SetNet(net)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowPads(False)
    zone.SetDoNotAllowFootprints(False)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        outline.Append(mm(x), mm(y))
    zone.SetLayerSet(pcbnew.LSET.AllCuMask())
    zone.SetZoneName(name)
    board.Add(zone)


def main():
    board = pcbnew.LoadBoard(str(SRC))

    # The base card's inductor footprint has no attribute line.  KiCad then
    # treats it as an unknown-type part and leaves L1 out of the position file,
    # so the assembly house would not place it.
    for fp in board.GetFootprints():
        pads = [p for p in fp.Pads()]
        if fp.GetAttributes() == 0 and pads and all(
            p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for p in pads
        ):
            fp.SetAttributes(pcbnew.FP_SMD)

    nets = {}
    needed = {n for m in NET_PADS.values() for n in m.values()} | set(U1_NETS.values())
    for name in sorted(needed):
        net = board.FindNet(name)
        if net is None:
            net = pcbnew.NETINFO_ITEM(board, name)
            board.Add(net)
        nets[name] = net
    net0 = board.GetNetInfo().GetNetItem(0)

    # Remove the 21VOC pads, the two UART test pads, and the old UART nets.
    for ref in ("J3", "TP_UART_RX", "TP_UART_TX"):
        for fp in list(board.GetFootprints()):
            if fp.GetReference() == ref:
                board.Delete(fp)
    for t in list(board.GetTracks()):
        if t.GetNetname() in ("SENSOR_TX", "SENSOR_RX"):
            board.Delete(t)
    u1 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "U1")
    for pad in u1.Pads():
        num = pad.GetNumber()
        if num in U1_CLEAR:
            pad.SetNet(net0)
        elif num in U1_NETS:
            pad.SetNet(nets[U1_NETS[num]])

    remove_relief(board)
    removed = remove_slot_crossings(board)
    print("tracks removed near slots:", removed)

    for ref, (lib, name, value, x, y, rot, side) in NEW_COMPONENTS.items():
        fp = fp_load(lib, name)
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPosition(vec(x, y))
        fp.SetOrientationDegrees(rot)
        fpid = pcbnew.LIB_ID("o2-co2", name) if lib == LOCAL_LIB else pcbnew.LIB_ID(lib, name)
        fp.SetFPID(fpid)
        board.Add(fp)
        if side == "B":
            fp.Flip(fp.GetPosition(), False)
        for pad in fp.Pads():
            n = NET_PADS.get(ref, {}).get(pad.GetNumber())
            if n:
                pad.SetNet(nets[n])

    for ref, (netname, x, y) in NEW_TESTPADS.items():
        fp = fp_load("TestPoint", "TestPoint_Pad_1.0x1.0mm")
        fp.SetReference(ref)
        fp.SetValue("TP")
        fp.SetPosition(vec(x, y))
        fp.SetFPID(pcbnew.LIB_ID("TestPoint", "TestPoint_Pad_1.0x1.0mm"))
        board.Add(fp)
        for pad in fp.Pads():
            pad.SetNet(nets[netname])

    add_sht40_inner_keepout(board)
    add_gnd_pours(board)
    for name, x0, y0, x1, y1 in KEEPOUTS:
        add_keepout(board, nets["GND"], name, x0, y0, x1, y1)

    # 3D bodies for the parts the KiCad libraries have no model for.
    # The local library footprints carry the STCC4 and SHT40 models already.
    for ref, name in (
        ("U1", "RP2350A_QFN60.wrl"),
        ("L1", "AOTA_B201610S3R3.wrl"),
        ("P1", "Molex_105444.wrl"),
    ):
        fp = next((f for f in board.GetFootprints() if f.GetReference() == ref), None)
        if fp is None:
            continue
        fp.Models().clear()
        model = pcbnew.FP_3DMODEL()
        model.m_Filename = "${KIPRJMOD}/o2-co2.3dshapes/" + name
        fp.Add3DModel(model)

    strip_silkscreen(board)
    try:
        board.RemoveUnusedNets(None)
    except Exception:
        pass
    pcbnew.SaveBoard(str(OUT), board)
    print(f"wrote {OUT}")
    print("Footprints:", len(board.GetFootprints()))


if __name__ == "__main__":
    main()
