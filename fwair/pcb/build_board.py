#!/usr/bin/env python3
"""Build the fwair 21VOC Framework card PCB with KiCad's Python API.

Run with a Python that can import KiCad 10's pcbnew module, for example:

    PYTHONPATH=/nix/store/.../kicad-base-10.0.9/lib/python3.14/site-packages \
        python3 fwair/pcb/build_board.py

The generated board is fwair-21voc-card.kicad_pcb. The script uses the
Framework Expansion Card outline, the Molex 105444 USB-C plug at the insertion
end, the 20 x 16.5 mm sensor relief at X=130-150, Y=138.5-155, and the RP2354A
minimum support circuit from the pico2 reference design.
"""

from __future__ import annotations

import glob
import math
import os
import sys
from pathlib import Path

try:
    import pcbnew
except ModuleNotFoundError:
    candidates = glob.glob("/nix/store/*kicad-base-10.0.9/lib/python3.14/site-packages")
    if not candidates:
        raise
    sys.path.insert(0, candidates[0])
    import pcbnew

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("fwair-21voc-card.kicad_pcb")
LOCAL_LIB = str(Path(__file__).with_name("fwair.pretty"))

footprint_roots = glob.glob("/nix/store/*kicad-footprints-*/share/kicad/footprints")
if not footprint_roots:
    raise SystemExit("KiCad footprint library not found under /nix/store")
FP_ROOT = sorted(footprint_roots)[0]

BOARD_SIZE = (0.8,)  # mm; 4-layer 0.8 mm stack like the pico2 reference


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


def add_outline(board):
    """Closed outline from the Framework template plus the sensor relief."""
    segments: list[tuple[tuple[float, float], tuple[float, float]]] = []

    def line(a, b):
        segments.append((a, b))

    def arc(center, start, end, steps=6):
        # KiCad template arcs are 90-degree corner radii. Sample them as
        # short chords so the Edge.Cuts loop is a simple closed polygon.
        cx, cy = center
        a0 = math.atan2(start[1] - cy, start[0] - cx)
        a1 = math.atan2(end[1] - cy, end[0] - cx)
        while a1 - a0 > math.pi:
            a1 -= 2 * math.pi
        while a1 - a0 < -math.pi:
            a1 += 2 * math.pi
        radius = math.hypot(start[0] - cx, start[1] - cy)
        pts = [start]
        for i in range(1, steps):
            t = a0 + (a1 - a0) * i / steps
            pts.append((cx + math.cos(t) * radius, cy + math.sin(t) * radius))
        pts.append(end)
        for p, q in zip(pts, pts[1:]):
            line(p, q)

    # Framework outline, clockwise from the left side, with the P1 plug
    # cutout from the Expansion_Card template footprint at (140, 129).
    line((127.0, 130.8), (127.0, 156.7))
    arc((127.3, 156.7), (127.0, 156.7), (127.3, 157.0))
    line((127.3, 157.0), (152.7, 157.0))
    arc((152.7, 156.7), (152.7, 157.0), (153.0, 156.7))
    line((153.0, 156.7), (153.0, 130.8))
    arc((152.7, 130.8), (153.0, 130.8), (152.7, 130.5))
    line((152.7, 130.5), (152.3, 130.5))
    arc((152.3, 130.2), (152.3, 130.5), (152.0, 130.2))
    line((152.0, 130.2), (152.0, 127.3))
    arc((151.7, 127.3), (152.0, 127.3), (151.7, 127.0))
    line((151.7, 127.0), (145.0, 127.0))
    arc((145.0, 127.3), (145.0, 127.0), (144.7, 127.3))
    line((144.7, 127.3), (144.7, 128.7))
    arc((144.4, 128.7), (144.7, 128.7), (144.4, 129.0))
    line((144.4, 129.0), (144.3, 129.0))
    # P1 plug edge cutout (from the Framework template footprint).
    line((144.3, 129.0), (143.35, 129.0))
    arc((143.35, 128.7), (143.35, 129.0), (143.05, 128.7))
    line((143.05, 128.7), (143.05, 128.34))
    arc((142.75, 128.34), (143.05, 128.34), (142.75, 128.04))
    line((142.75, 128.04), (137.25, 128.04))
    arc((137.25, 128.34), (137.25, 128.04), (136.95, 128.34))
    line((136.95, 128.34), (136.95, 128.7))
    arc((136.65, 128.7), (136.95, 128.7), (136.65, 129.0))
    line((136.65, 129.0), (135.7, 129.0))
    # Back to the left top corner of the Framework outline.
    line((135.7, 129.0), (135.6, 129.0))
    arc((135.6, 128.7), (135.6, 129.0), (135.3, 128.7))
    line((135.3, 128.7), (135.3, 127.3))
    arc((135.0, 127.3), (135.3, 127.3), (135.0, 127.0))
    line((135.0, 127.0), (128.3, 127.0))
    arc((128.3, 127.3), (128.3, 127.0), (128.0, 127.3))
    line((128.0, 127.3), (128.0, 130.2))
    arc((127.7, 130.2), (128.0, 130.2), (127.7, 130.5))
    line((127.7, 130.5), (127.3, 130.5))
    arc((127.3, 130.8), (127.3, 130.5), (127.0, 130.8))

    # Sensor relief: X=130..150, Y=138.5..155 with two 0.5 mm support tabs.
    # The tabs run Y=142.5..150.5 so tracks can pass the mounting holes.
    relief = [
        (130.0, 138.5), (150.0, 138.5), (150.0, 142.5), (149.5, 142.5),
        (149.5, 150.5), (150.0, 150.5), (150.0, 155.0), (130.0, 155.0),
        (130.0, 150.5), (130.5, 150.5), (130.5, 142.5), (130.0, 142.5),
        (130.0, 138.5),
    ]
    for a, b in zip(relief, relief[1:]):
        line(a, b)

    for a, b in segments:
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(vec(*a))
        sh.SetEnd(vec(*b))
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetWidth(mm(0.05))
        board.Add(sh)


# ---------------------------------------------------------------------------
# Circuit definition (card revision A)
# ---------------------------------------------------------------------------

# Reference: (library, footprint, value, x, y, rotation, side)
COMPONENTS = {
    "P1": ("Connector_USB", "USB_C_Plug_Molex_105444", "USB_C_Plug_Molex_105444", 140.0, 129.0, 0, "F"),
    "U1": (LOCAL_LIB, "RP2350-QFN-60-1EP_7x7_P0.4mm_EP3.4x3.4mm_ThermalVias", "RP2354A", 148.60, 133.68, 0, "F"),
    "U2": ("Package_TO_SOT_SMD", "SOT-23-5", "AP2112K-3.3", 131.2, 131.4, 0, "F"),
    "L1": (LOCAL_LIB, "IND-SMD_L2.0-W1.6_AOTA-B201610S3R3-101-T", "3.3uH", 149.95, 128.45, 180, "B"),
    "Y1": ("Crystal", "Crystal_SMD_Abracon_ABM8G-4Pin_3.2x2.5mm", "ABM8-272-T3", 141.8, 136.0, 0, "F"),
    "D1": ("Package_TO_SOT_SMD", "SOT-23-6", "SRV05-4", 136.9, 132.9, 0, "F"),
    "D2": ("LED_SMD", "LED_0603_1608Metric", "KT-0603R", 129.8, 134.3, 0, "F"),
    "C7": ("Capacitor_SMD", "C_0805_2012Metric", "10uF", 131.0, 128.55, 0, "F"),
    "C5": ("Capacitor_SMD", "C_0402_1005Metric", "1uF", 134.15, 131.4, 90, "F"),
    "C6": ("Capacitor_SMD", "C_0402_1005Metric", "1uF", 134.15, 133.6, 90, "F"),
    "C20": ("Capacitor_SMD", "C_0402_1005Metric", "15pF", 136.8, 135.4, 0, "F"),
    "C21": ("Capacitor_SMD", "C_0402_1005Metric", "15pF", 136.8, 136.75, 0, "F"),
    "R1": ("Resistor_SMD", "R_0402_1005Metric", "5.1k", 134.0, 128.35, 90, "F"),
    "R2": ("Resistor_SMD", "R_0402_1005Metric", "27", 143.1, 132.0, 0, "F"),
    "R3": ("Resistor_SMD", "R_0402_1005Metric", "27", 143.1, 133.15, 0, "F"),
    "R5": ("Resistor_SMD", "R_0402_1005Metric", "1k", 132.4, 134.3, 0, "F"),
    "J2": (LOCAL_LIB, "SensorWirePads_2mm", "21VOC_THROUGH_HOLE_WIRE_PADS", 139.0, 156.1, 0, "F"),
    "J3": (LOCAL_LIB, "SensorWirePads_2mm54", "21VOC_EDGE_WIRE_PADS", 147.61, 156.1, 0, "F"),
    # Bottom-side decoupling and support passives.
    "C8": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 145.65, 130.45, 0, "B"),
    "C9": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 147.65, 130.45, 0, "B"),
    "C10": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 149.65, 130.45, 0, "B"),
    "C11": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 145.65, 135.97, 0, "B"),
    "C12": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 147.65, 135.97, 0, "B"),
    "C13": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 149.65, 135.97, 0, "B"),
    "C14": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 145.65, 137.09, 0, "B"),
    "C15": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 147.65, 137.09, 0, "B"),
    "C16": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 149.65, 137.09, 0, "B"),
    "C17": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 141.1, 133.15, 0, "B"),
    "C18": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 145.35, 132.0, 90, "B"),
    "C19": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 145.35, 133.9, 90, "B"),
    "C2": ("Capacitor_SMD", "C_0402_1005Metric", "4.7uF", 150.95, 132.0, 90, "B"),
    "C3": ("Capacitor_SMD", "C_0402_1005Metric", "4.7uF", 150.95, 134.0, 90, "B"),
    "C4": ("Capacitor_SMD", "C_0402_1005Metric", "4.7uF", 139.1, 131.95, 0, "B"),
    "C1": ("Capacitor_SMD", "C_0402_1005Metric", "4.7uF", 141.1, 131.95, 0, "B"),
    "R4": ("Resistor_SMD", "R_0402_1005Metric", "33", 137.1, 131.95, 0, "B"),
    "R6": ("Resistor_SMD", "R_0402_1005Metric", "5.1k", 137.1, 133.15, 0, "B"),
    "C22": ("Capacitor_SMD", "C_0402_1005Metric", "100nF", 139.1, 133.15, 0, "B"),
    "R7": ("Resistor_SMD", "R_0402_1005Metric", "1k", 137.1, 134.35, 0, "B"),
    "R8": ("Resistor_SMD", "R_0402_1005Metric", "1k", 139.1, 134.35, 0, "B"),
    "R9": ("Resistor_SMD", "R_0402_1005Metric", "0R", 141.1, 134.35, 0, "B"),
}

# Test pads around the sensor relief, on the 3 mm side rails.
TESTPADS = {
    "TP_VBUS": ("VBUS", 128.5, 139.8),
    "TP_3V3": ("+3V3", 128.5, 141.9),
    "TP_GND": ("GND", 128.5, 150.1),
    "TP_BOOT": ("BOOT_PAD", 128.5, 152.2),
    "TP_RUN": ("nRST", 128.5, 154.3),
    "TP_UART_RX": ("SENSOR_TX", 151.5, 139.8),
    "TP_UART_TX": ("SENSOR_RX", 151.5, 141.9),
    "TP_SWDIO": ("SWDIO", 151.5, 150.1),
    "TP_SWCLK": ("SWCLK", 151.5, 152.2),
    "TP_SENSOR_VCC": ("SENSOR_VCC", 151.5, 154.3),
}

NET_PADS = {
    "P1": {
        "A1": "GND", "A4": "VBUS", "A5": "CC1", "A6": "USB_DP_CONN",
        "A7": "USB_DM_CONN", "A9": "VBUS", "A12": "GND", "B1": "GND",
        "B4": "VBUS", "B9": "VBUS", "B12": "GND", "SH": "GND",
    },
    "U1": {
        "1": "+3V3", "2": "SENSOR_RX", "3": "SENSOR_TX", "6": "+1V1",
        "11": "+3V3", "20": "+3V3", "21": "XIN", "22": "XOUT", "23": "+1V1",
        "24": "SWCLK", "25": "SWDIO", "26": "nRST", "30": "+3V3",
        "38": "+3V3", "39": "+1V1", "44": "+3V3", "45": "+3V3",
        "46": "VREG_AVDD", "47": "GND", "48": "VREG_LX", "49": "+3V3",
        "50": "+1V1", "51": "USB_DM", "52": "USB_DP", "53": "+3V3",
        "54": "+3V3", "60": "BOOT", "61": "GND",
    },
    "U2": {"1": "VBUS", "2": "GND", "3": "VBUS", "5": "+3V3"},
    "L1": {"1": "+1V1", "2": "VREG_LX"},
    "Y1": {"1": "XIN", "2": "GND", "3": "XTAL3", "4": "GND"},
    "D1": {"1": "USB_DP_CONN", "2": "GND", "3": "USB_DM_CONN", "5": "VBUS"},
    "D2": {"1": "GND", "2": "LED_A"},
    "R1": {"1": "CC1", "2": "GND"},
    "R2": {"1": "USB_DP_CONN", "2": "USB_DP"},
    "R3": {"1": "USB_DM_CONN", "2": "USB_DM"},
    "R4": {"1": "+3V3", "2": "VREG_AVDD"},
    "R5": {"1": "+3V3", "2": "LED_A"},
    "R6": {"1": "+3V3", "2": "nRST"},
    "R7": {"1": "BOOT", "2": "BOOT_PAD"},
    "R8": {"1": "XOUT", "2": "XTAL3"},
    "R9": {"1": "+3V3", "2": "SENSOR_VCC"},
    "C1": {"1": "+3V3", "2": "GND"},
    "C2": {"1": "+1V1", "2": "GND"},
    "C3": {"1": "+1V1", "2": "GND"},
    "C4": {"1": "VREG_AVDD", "2": "GND"},
    "C5": {"1": "VBUS", "2": "GND"},
    "C6": {"1": "+3V3", "2": "GND"},
    "C7": {"1": "VBUS", "2": "GND"},
    "C8": {"1": "+3V3", "2": "GND"},
    "C9": {"1": "+3V3", "2": "GND"},
    "C10": {"1": "+3V3", "2": "GND"},
    "C11": {"1": "+3V3", "2": "GND"},
    "C12": {"1": "+3V3", "2": "GND"},
    "C13": {"1": "+3V3", "2": "GND"},
    "C14": {"1": "+3V3", "2": "GND"},
    "C15": {"1": "+3V3", "2": "GND"},
    "C16": {"1": "+3V3", "2": "GND"},
    "C17": {"1": "+3V3", "2": "GND"},
    "C18": {"1": "+1V1", "2": "GND"},
    "C19": {"1": "+1V1", "2": "GND"},
    "C20": {"1": "XIN", "2": "GND"},
    "C21": {"1": "XTAL3", "2": "GND"},
    "C22": {"1": "nRST", "2": "GND"},
    "J2": {"1": "SENSOR_VCC", "2": "SENSOR_TX", "3": "SENSOR_RX", "4": "GND"},
    "J3": {"1": "GND", "2": "SENSOR_TX", "3": "SENSOR_RX", "4": "SENSOR_VCC"},
}

ALL_NETS = sorted({n for m in NET_PADS.values() for n in m.values()})


def main():
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.m_CopperEdgeClearance = mm(0.254)
    ds.m_MinClearance = mm(0.1)
    ds.m_TrackMinWidth = mm(0.127) if hasattr(ds, "m_TrackMinWidth") else None
    try:
        ds.SetBoardThickness(mm(0.8))
    except AttributeError:
        board.GetDesignSettings().SetBoardThickness(mm(0.8))

    nets = {}
    for name in ALL_NETS:
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        nets[name] = net

    add_outline(board)

    # Add mounting holes at the Framework boss positions.
    for ref, x, y in (("H1", 128.7, 146.5), ("H2", 151.3, 146.5)):
        fp = fp_load("MountingHole", "MountingHole_2.2mm_M2")
        fp.SetReference(ref)
        fp.SetValue("M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetPosition(vec(x, y))
        board.Add(fp)

    for ref, (lib, name, value, x, y, rot, side) in COMPONENTS.items():
        fp = fp_load(lib, name)
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPosition(vec(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        if side == "B":
            fp.Flip(fp.GetPosition(), False)
        netmap = NET_PADS.get(ref, {})
        for pad in fp.Pads():
            n = pad.GetNumber()
            if n in netmap:
                pad.SetNet(nets[netmap[n]])

    for ref, (netname, x, y) in TESTPADS.items():
        fp = fp_load("TestPoint", "TestPoint_Pad_1.0x1.0mm")
        fp.SetReference(ref)
        fp.SetValue("TP")
        fp.SetPosition(vec(x, y))
        board.Add(fp)
        for pad in fp.Pads():
            pad.SetNet(nets[netname])

    # Set footprint library links for readability in KiCad.
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref in COMPONENTS:
            lib, name, *_ = COMPONENTS[ref]
            if lib == LOCAL_LIB:
                fp.SetFPID(pcbnew.LIB_ID("fwair", name))
            else:
                fp.SetFPID(pcbnew.LIB_ID(lib, name))
        elif ref in TESTPADS:
            fp.SetFPID(pcbnew.LIB_ID("TestPoint", "TestPoint_Pad_1.0x1.0mm"))

    # Default net class (used by Specctra export and routed copper).
    try:
        nc = board.GetAllNetClasses()["Default"]
        nc.SetClearance(mm(0.1))
        nc.SetTrackWidth(mm(0.15))
        nc.SetViaDiameter(mm(0.6))
        nc.SetViaDrill(mm(0.3))
    except Exception as exc:
        print("warning: could not set net class:", exc)

    pcbnew.SaveBoard(str(OUT), board)
    print(f"wrote {OUT}")

    # Print key pad positions for layout review.
    print("Footprints:", len(board.GetFootprints()))
    for ref in ("U1", "L1", "U2", "Y1", "D1", "P1"):
        fp = board.FindFootprintByReference(ref)
        print(ref, fp.GetLayerName(), round(pcbnew.ToMM(fp.GetPosition().x), 2), round(pcbnew.ToMM(fp.GetPosition().y), 2))
        for pad in fp.Pads():
            if pad.GetNumber() in ("1", "2", "21", "22", "46", "47", "48", "50", "51", "52", "60"):
                p = pad.GetPosition()
                print("  pad", pad.GetNumber(), round(pcbnew.ToMM(p.x), 2), round(pcbnew.ToMM(p.y), 2), pad.GetNetname())


if __name__ == "__main__":
    main()
