#!/usr/bin/env python3
"""Generate and route fwair-o2-co2-lora/pcb/o2-co2-lora-card.kicad_pcb.

4-layer 26x30x0.80 mm Framework Expansion Card (single-sided F.Cu SMT):
- STM32U585CIU6 / STM32U575CIU6 (UFQFPN-48, crystal-less USB OTG FS + 14-bit ADC)
- Semtech SX1262 (915 MHz +22 dBm LoRa) + 32 MHz TCXO + PE4259 RF switch + Hirose U.FL
- Sensirion STCC4 CO2 + SHT40 Temp/RH on thermally isolated sensor island
- EC Sense ES1-O2-25-01 (bottom-entry Harwin M50-3150542) + TI TLV2333 AFE + C46 stability cap
- AP2112K-3.3 (600 mA LDO), TPD2EUSB30 ESD, XL-3210RGBC-YG side-view RGB LED, B3U-1000P BOOT0
"""

from __future__ import annotations

import os
import glob
import heapq
import math
import sys
from pathlib import Path

try:
    import pcbnew
except ModuleNotFoundError:
    cands = glob.glob("/nix/store/*kicad-base-10.0.9/lib/python3.14/site-packages")
    if not cands:
        raise
    sys.path.insert(0, cands[0])
    import pcbnew

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent.parent / "fwair-o2-co2" / "pcb" / "o2-co2-card.kicad_pcb"
OUT = HERE / "o2-co2-lora-card.kicad_pcb"
LOCAL_PRETTY = str(HERE / "o2-co2-lora.pretty")
STOCK_FP = os.getenv("KICAD10_FOOTPRINT_DIR") or sorted(glob.glob("/nix/store/*kicad-footprints*/share/kicad/footprints"))[0]

MM = 1_000_000
mm = lambda v: v / 1e6


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def load_fp(board: pcbnew.BOARD, lib: str, name: str, ref: str, val: str, x: float, y: float,
            rot: float = 0.0, layer: str = "F.Cu", model_override: str | None = None) -> pcbnew.FOOTPRINT:
    lib_path = LOCAL_PRETTY if lib == "o2-co2-lora" else f"{STOCK_FP}/{lib}.pretty"
    fp = pcbnew.FootprintLoad(lib_path, name)
    if fp is None:
        raise RuntimeError(f"Failed to load footprint {lib}:{name} from {lib_path}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(val)
    board.Add(fp)
    fp.SetPosition(pt(x, y))
    if layer == "B.Cu":
        fp.Flip(pt(x, y), False)
    if rot != 0.0:
        fp.SetOrientationDegrees(rot)
    if model_override:
        models = fp.Models()
        models.clear()
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = model_override
        fp.Add3DModel(m)
    fp.Value().SetVisible(False)
    if ref.startswith(("C", "R", "TP")) or ref in {"U3", "D1", "U7"}:
        for item in list(fp.GraphicalItems()):
            if isinstance(item, pcbnew.PCB_SHAPE) and item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                item.SetLayer(pcbnew.B_Fab if layer == "B.Cu" else pcbnew.F_Fab)
    fp.Reference().SetTextThickness(int(0.15 * MM))
    fp.Reference().SetTextSize(pcbnew.VECTOR2I(int(0.65 * MM), int(1.0 * MM)))
    return fp


NETS: dict[str, list[tuple[str, str]]] = {
    "VBUS": [
        ("P1", "A4"), ("P1", "A9"), ("P1", "B4"), ("P1", "B9"),
        ("C7", "1"), ("C5", "1"), ("U2", "1"), ("U2", "3"),
        ("D2", "4"), ("TP3", "1"),
    ],
    "CC1": [("P1", "A5"), ("R1", "1")],
    "USB_DM_CONN": [("P1", "A7"), ("D1", "1"), ("U1", "32")],
    "USB_DP_CONN": [("P1", "A6"), ("D1", "2"), ("U1", "33")],
    "+3V3": [
        ("U2", "5"), ("C6", "1"), ("C30", "1"), ("JP1", "1"), ("TP1", "1"),
        ("R25", "1"),
        ("U1", "1"), ("U1", "9"), ("U1", "24"), ("U1", "36"), ("U1", "48"),
        ("C1", "1"), ("C8", "1"), ("C9", "1"), ("C10", "1"), ("C11", "1"),
        ("U6", "1"), ("U6", "10"), ("U6", "11"),
        ("C31", "1"), ("C32", "1"), ("C33", "1"),
        ("U7", "6"),
    ],
    "VCAP": [("U1", "22"), ("C2", "1")],
    "nRST": [("U1", "7"), ("C22", "1"), ("TP5", "1")],
    "BOOT0": [("U1", "44"), ("SW1", "1"), ("R26", "1")],
    "BOOT0_SW": [("SW1", "2"), ("R25", "2")],
    "SWDIO": [("U1", "34"), ("TP8", "1")],
    "SWCLK": [("U1", "37"), ("TP7", "1")],
    "SENSOR_VCC": [
        ("JP1", "2"), ("TP4", "1"),
        ("R10", "1"), ("R11", "1"),
        ("U3", "6"), ("U3", "7"), ("C23", "1"),
        ("U4", "3"), ("C24", "1"),
        ("U5", "8"), ("C29", "1"),
        ("R12", "1"), ("R14", "1"),
    ],
    "CO2_SCL": [("U1", "42"), ("R11", "2"), ("U3", "1"), ("TP10", "1")],
    "CO2_SDA": [("U1", "43"), ("R10", "2"), ("U3", "5"), ("TP9", "1")],
    "SHT_SDA": [("U3", "2"), ("U4", "1")],
    "SHT_SCL": [("U3", "8"), ("U4", "2")],
    "RED": [("U1", "41"), ("R21", "1")],
    "GREEN": [("U1", "39"), ("R22", "1")],
    "BLUE": [("U1", "40"), ("R23", "1")],
    "LED_R": [("R21", "2"), ("D2", "1")],
    "LED_G": [("R22", "2"), ("D2", "2")],
    "LED_B": [("R23", "2"), ("D2", "3")],
    "O2_CE": [("J1", "1"), ("U5", "1"), ("C46", "1"), ("TP14", "1")],
    "O2_RE": [("J1", "9"), ("U5", "2"), ("C46", "2")],
    "O2_VRE": [("U5", "3"), ("R14", "2"), ("R15", "1"), ("C26", "1"), ("TP13", "1")],
    "O2_VBIAS": [("U5", "5"), ("R12", "2"), ("R13", "1"), ("C25", "1"), ("TP12", "1")],
    "O2_WE_CELL": [("J1", "5"), ("R16", "1")],
    "O2_WE": [("R16", "2"), ("U5", "6"), ("R18", "1"), ("C28", "1")],
    "O2_TIA_MID": [("R18", "2"), ("R20", "1")],
    "O2_TIA": [("U5", "7"), ("R20", "2"), ("C28", "2"), ("R17", "1"), ("TP6", "1")],
    "O2_ADC": [("R17", "2"), ("C27", "1"), ("U1", "13"), ("TP11", "1")],
    # 915 MHz LoRa SX1262 digital & power
    "LORA_NSS": [("U1", "14"), ("U6", "19")],
    "LORA_SCK": [("U1", "15"), ("U6", "18")],
    "LORA_MISO": [("U1", "16"), ("U6", "16")],
    "LORA_MOSI": [("U1", "17"), ("U6", "17")],
    "LORA_BUSY": [("U1", "18"), ("U6", "14")],
    "LORA_DIO1": [("U1", "19"), ("U6", "13")],
    "LORA_NRESET": [("U1", "20"), ("U6", "15")],
    "LORA_RF_CTRL": [("U6", "12"), ("U7", "4")],
    "LORA_TCXO_VDD": [("U6", "6"), ("Y1", "4"), ("C35", "1")],
    "LORA_TCXO_OUT": [("Y1", "3"), ("C34", "1")],
    "LORA_XTA": [("C34", "2"), ("U6", "3")],
    "LORA_VREG": [("U6", "7"), ("C36", "1"), ("L1", "1")],
    "LORA_DCC_SW": [("U6", "9"), ("L1", "2")],
    "LORA_VR_PA": [("U6", "24"), ("C37", "1"), ("C38", "1"), ("L2", "1")],
    # 915 MHz LoRa RF path
    "RF_RFO": [("U6", "23"), ("L2", "2"), ("L3", "1")],
    "RF_TX1": [("L3", "2"), ("C39", "1"), ("L4", "1")],
    "RF_TX2": [("L4", "2"), ("C40", "1"), ("C41", "1")],
    "RF_TX_SW": [("C41", "2"), ("U7", "1")],
    "RF_RX_SW": [("U7", "3"), ("C42", "1")],
    "RF_RX0": [("C42", "2"), ("L5", "1"), ("C43", "1")],
    "RF_RFI_P": [("L5", "2"), ("C44", "1"), ("U6", "21")],
    "RF_RFI_N": [("C43", "2"), ("L6", "1"), ("U6", "22")],
    "RF_ANT_SW": [("U7", "5"), ("C45", "1")],
    "RF_ANT_UFL": [("C45", "2"), ("J2", "1")],
    "GND": [
        ("P1", "A1"), ("P1", "A12"), ("P1", "B1"), ("P1", "B12"), ("P1", "SH"),
        ("R1", "2"), ("D1", "3"),
        ("U2", "2"), ("C5", "2"), ("C6", "2"), ("C7", "2"), ("C30", "2"),
        ("U1", "8"), ("U1", "23"), ("U1", "35"), ("U1", "47"), ("U1", "49"),
        ("C1", "2"), ("C2", "2"), ("C8", "2"), ("C9", "2"), ("C10", "2"), ("C11", "2"),
        ("C22", "2"), ("C27", "2"), ("R26", "2"),
        ("U3", "3"), ("U3", "4"), ("C23", "2"),
        ("U4", "4"), ("C24", "2"),
        ("U5", "4"), ("C25", "2"), ("C26", "2"), ("C29", "2"), ("R13", "2"), ("R15", "2"),
        ("U6", "2"), ("U6", "5"), ("U6", "20"), ("U6", "8"), ("U6", "25"),
        ("C31", "2"), ("C32", "2"), ("C33", "2"), ("C35", "2"), ("C36", "2"),
        ("C37", "2"), ("C38", "2"), ("C39", "2"), ("C40", "2"), ("C44", "2"), ("L6", "2"),
        ("Y1", "2"), ("U7", "2"), ("J2", "2"),
        ("TP2", "1"), ("TP15", "1"),
    ],
}


def build_board() -> pcbnew.BOARD:
    board = pcbnew.LoadBoard(str(TEMPLATE))

    for t in list(board.GetTracks()):
        board.Delete(t)
    for fp in list(board.GetFootprints()):
        board.Delete(fp)
    for d in list(board.GetDrawings()):
        if d.GetLayerName() != "Edge.Cuts":
            board.Delete(d)

    for z in board.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == "GND":
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)

    net_objs: dict[str, pcbnew.NETINFO_ITEM] = {}
    for name in sorted(NETS.keys()):
        ni = board.FindNet(name)
        if ni is None:
            ni = pcbnew.NETINFO_ITEM(board, name)
            board.Add(ni)
        net_objs[name] = ni

    c0402 = ("Capacitor_SMD", "C_0402_1005Metric")
    c0603 = ("Capacitor_SMD", "C_0603_1608Metric")
    r0402 = ("Resistor_SMD", "R_0402_1005Metric")
    l0402 = ("Inductor_SMD", "L_0402_1005Metric")
    l0603 = ("Inductor_SMD", "L_0603_1608Metric")
    tp_fp = ("TestPoint", "TestPoint_Pad_1.0x1.0mm")

    u1_model = "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm.stpZ"
    d1_model = "${KIPRJMOD}/o2-co2-lora.3dshapes/SOT_723.wrl"

    parts = [
        # ---- Mechanical & USB-C ----
        ("MountingHole", "MountingHole_2.2mm_M2", "H1", "M2", 128.70, 146.50, 0, "F.Cu", None),
        ("MountingHole", "MountingHole_2.2mm_M2", "H2", "M2", 151.30, 146.50, 0, "F.Cu", None),
        ("o2-co2-lora", "USB_C_Plug_YWF_PTCMW-H16B-023", "P1", "PTCMW-H16B-023", 140.00, 133.36, 0, "F.Cu", None),
        ("Package_TO_SOT_SMD", "SOT-723", "D1", "TPD2EUSB30", 140.00, 136.40, -90, "F.Cu", d1_model),
        (*r0402, "R1", "5.1k", 134.30, 128.45, 90, "F.Cu", None),

        # ---- 3.3 V 600 mA LDO (top-left) ----
        ("Package_TO_SOT_SMD", "SOT-23-5", "U2", "AP2112K-3.3", 131.40, 131.20, 0, "F.Cu", None),
        (*c0603, "C7", "10uF", 131.10, 128.45, 0, "F.Cu", None),
        (*c0402, "C5", "1uF", 128.60, 131.30, 90, "F.Cu", None),
        (*c0402, "C6", "1uF", 134.30, 131.20, 90, "F.Cu", None),
        (*c0603, "C30", "10uF", 133.60, 133.80, 180, "F.Cu", None),

        # ---- STM32U585CIU6 (UFQFPN-48, upper-right, rot=180) ----
        # X=148.60 -> courtyard [144.42..152.78] clears P1 [135.60..144.40] & gives right pins clean 152.70 exit!
        ("Package_DFN_QFN", "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm", "U1", "STM32U585CIU6", 148.60, 137.55, 180, "F.Cu", u1_model),
        ("Button_Switch_SMD", "SW_SPST_B3U-1000P", "SW1", "B3U-1000P", 147.20, 128.80, 0, "F.Cu", None),
        (*r0402, "R25", "1k", 150.70, 128.20, 0, "F.Cu", None),
        (*r0402, "R26", "10k", 150.70, 129.45, 0, "F.Cu", None),
        (*c0402, "C2", "4.7uF", 145.55, 131.15, 0, "F.Cu", None),
        (*c0402, "C8", "100nF", 147.55, 131.15, 0, "F.Cu", None),
        (*c0402, "C1", "4.7uF", 149.55, 131.15, 0, "F.Cu", None),
        (*c0402, "C9", "100nF", 151.55, 131.15, 0, "F.Cu", None),
        (*c0402, "C10", "100nF", 146.00, 143.35, 0, "F.Cu", None),
        (*c0402, "C11", "100nF", 148.50, 143.35, 180, "F.Cu", None),
        (*c0402, "C22", "100nF", 151.40, 143.35, 180, "F.Cu", None),
        # JP1 vertical (rot=-90: Pad 1 +3V3 on TOP, Pad 2 SENSOR_VCC on BOTTOM) well clear of J1 left peg!
        ("NetTie", "NetTie-2_SMD_Pad0.5mm", "JP1", "SENSOR_PWR", 135.75, 146.60, -90, "F.Cu", None),

        # ---- 915 MHz LoRa SX1262 + 32 MHz TCXO + PE4259 + Hirose U.FL ----
        # U6 at (137.75, 140.00) rot=90: clears D1 (bot 137.34) & opens Y=142.65..143.91 for C34/C35/C38!
        ("Package_DFN_QFN", "QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm", "U6", "SX1262", 137.75, 140.00, 90, "F.Cu", None),
        ("Crystal", "Crystal_SMD_2016-4Pin_2.0x1.6mm", "Y1", "32MHz_TCXO", 142.55, 142.35, 180, "F.Cu", None),
        (*c0402, "C34", "10nF", 137.90, 143.25, 0, "F.Cu", None),
        (*c0402, "C35", "100nF", 139.85, 143.25, 0, "F.Cu", None),
        (*l0603, "L1", "15uH", 141.65, 139.35, 90, "F.Cu", None),
        (*c0402, "C36", "470nF", 143.10, 139.35, 90, "F.Cu", None),
        (*c0603, "C31", "10uF", 142.65, 136.45, 180, "F.Cu", None),
        # C30/C32/C33 aligned so +3V3 pads all face each other (zero crossing, leaves U6 SPI fanout wide open!)
        (*c0402, "C32", "100nF", 133.90, 135.55, 180, "F.Cu", None),
        (*c0402, "C33", "47nF", 135.85, 135.95, 0, "F.Cu", None),

        # RF RX balun on TOP (matches U6.21 RFI_P / U6.22 RFI_N -> U7.3 RX_SW)
        (*c0402, "C44", "3.3pF", 133.90, 136.65, 180, "F.Cu", None),
        (*l0402, "L5", "12nH", 133.90, 137.70, 0, "F.Cu", None),
        (*c0402, "C43", "3.3pF", 133.90, 138.75, 0, "F.Cu", None),
        (*l0402, "L6", "15nH", 133.90, 139.80, 180, "F.Cu", None),
        (*c0402, "C42", "100pF", 131.95, 139.10, 0, "F.Cu", None),

        # RF TX matching/LPF + PA choke on BOTTOM (matches U6.23 RFO / U6.24 VR_PA -> U7.1 TX_SW)
        (*l0402, "L3", "3.3nH", 133.90, 141.25, 180, "F.Cu", None),
        (*l0402, "L2", "47nH", 134.45, 142.75, 90, "F.Cu", None),
        (*c0402, "C38", "47pF", 135.95, 143.25, 0, "F.Cu", None),
        (*c0402, "C37", "47nF", 132.55, 143.45, 180, "F.Cu", None),
        (*c0402, "C39", "5.6pF", 131.95, 140.20, 180, "F.Cu", None),
        (*l0402, "L4", "4.7nH", 131.95, 141.30, 180, "F.Cu", None),
        (*c0402, "C40", "3.3pF", 131.95, 142.35, 0, "F.Cu", None),
        (*c0402, "C41", "100pF", 130.30, 143.45, 180, "F.Cu", None),

        # PE4259 RF Switch + DC block + Hirose U.FL (U7 shifted right for clean 0.25 mm ANT corridor!)
        ("Package_TO_SOT_SMD", "SOT-363_SC-70-6", "U7", "PE4259-63", 129.45, 141.70, 180, "F.Cu", None),
        (*c0402, "C45", "100pF", 129.35, 139.55, 90, "F.Cu", None),
        ("Connector_Coaxial", "U.FL_Hirose_U.FL-R-SMT-1_Vertical", "J2", "U.FL-R-SMT-1", 129.35, 136.00, 90, "F.Cu", None),

        # ---- Sensor Island (BELOW thermal slots, Y = 145..157) ----
        ("o2-co2-lora", "PinSocket_2x05_P1.27mm_H2.15_BottomEntry_SMD", "J1", "M50-3150542", 140.00, 146.885, 0, "F.Cu", None),
        ("o2-co2-lora", "STCC4", "U3", "STCC4", 130.00, 154.10, 0, "F.Cu", None),
        ("o2-co2-lora", "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "U4", "SHT40", 130.00, 150.20, 0, "F.Cu", None),
        (*c0402, "C23", "100nF", 133.00, 153.20, 0, "F.Cu", None),
        (*c0402, "C24", "100nF", 132.60, 150.60, 0, "F.Cu", None),
        (*r0402, "R10", "2k", 132.60, 148.05, 180, "F.Cu", None),
        (*r0402, "R11", "2k", 132.60, 149.25, 180, "F.Cu", None),
        ("o2-co2-lora", "LED_RGB_XINGLIGHT_XL-3210RGBC-YG_SideView", "D2", "XL-3210RGBC-YG", 140.00, 155.40, 180, "F.Cu", None),
        (*r0402, "R21", "470", 143.75, 155.45, 180, "F.Cu", None),
        (*r0402, "R22", "330", 136.00, 153.50, 0, "F.Cu", None),
        (*r0402, "R23", "330", 136.00, 155.00, 0, "F.Cu", None),
        # O2 ADC RC filter in open gap between J1 and D2
        (*r0402, "R17", "1k", 141.60, 151.30, 0, "F.Cu", None),
        (*c0402, "C27", "100nF", 141.60, 152.65, 0, "F.Cu", None),
        # O2 AFE (TLV2333 + passives + C46 stability cap)
        ("Package_SO", "VSSOP-8_3x3mm_P0.65mm", "U5", "TLV2333", 149.20, 150.70, 0, "F.Cu", None),
        (*c0402, "C25", "1uF", 147.00, 153.10, 180, "F.Cu", None),
        (*c0402, "C26", "100nF", 144.45, 150.55, 180, "F.Cu", None),
        (*c0402, "C28", "100nF", 149.35, 155.28, 0, "F.Cu", None),
        (*c0402, "C29", "100nF", 145.65, 147.15, 180, "F.Cu", None),
        (*c0402, "C46", "100nF", 145.65, 148.35, 0, "F.Cu", None),
        (*r0402, "R12", "10k", 149.35, 153.10, 180, "F.Cu", None),
        (*r0402, "R13", "10k", 147.00, 155.28, 180, "F.Cu", None),
        (*r0402, "R14", "5.1k", 144.45, 152.00, 0, "F.Cu", None),
        (*r0402, "R15", "10k", 144.45, 153.45, 180, "F.Cu", None),
        (*r0402, "R16", "100", 147.95, 147.85, 90, "F.Cu", None),
        (*r0402, "R18", "10k", 151.60, 153.10, 0, "F.Cu", None),
        (*r0402, "R20", "10k", 151.60, 155.28, 0, "F.Cu", None),

        # ---- B.Cu Bare-Copper Test Pads ----
        (*tp_fp, "TP1", "TP", 128.50, 141.90, 0, "B.Cu", None),
        (*tp_fp, "TP2", "TP", 128.50, 136.90, 0, "B.Cu", None),
        (*tp_fp, "TP3", "TP", 128.50, 139.10, 0, "B.Cu", None),
        (*tp_fp, "TP4", "TP", 135.50, 148.80, 0, "B.Cu", None),
        (*tp_fp, "TP5", "TP", 150.90, 128.80, 0, "B.Cu", None),
        (*tp_fp, "TP6", "TP", 152.00, 156.00, 0, "B.Cu", None),
        (*tp_fp, "TP7", "TP", 145.90, 141.30, 0, "B.Cu", None),
        (*tp_fp, "TP8", "TP", 146.20, 146.50, 0, "B.Cu", None),
        (*tp_fp, "TP9", "TP", 151.50, 139.80, 0, "B.Cu", None),
        (*tp_fp, "TP10", "TP", 151.50, 135.40, 0, "B.Cu", None),
        (*tp_fp, "TP11", "TP", 151.50, 137.60, 0, "B.Cu", None),
        (*tp_fp, "TP12", "TP", 152.00, 151.90, 0, "B.Cu", None),
        (*tp_fp, "TP13", "TP", 147.70, 153.40, 0, "B.Cu", None),
        (*tp_fp, "TP14", "TP", 148.20, 149.80, 0, "B.Cu", None),
        (*tp_fp, "TP15", "TP", 152.00, 153.95, 0, "B.Cu", None),
    ]

    fps: dict[str, pcbnew.FOOTPRINT] = {}
    for lib, fp_name, ref, val, x, y, rot, layer, m_over in parts:
        fp = load_fp(board, lib, fp_name, ref, val, x, y, rot, layer, m_over)
        if ref.startswith("TP") or ref in {"H1", "H2"}:
            fp.Reference().SetVisible(False)
        fps[ref] = fp

    pad_net_map: dict[tuple[str, str], str] = {}
    for net_name, pin_list in NETS.items():
        for ref, pnum in pin_list:
            pad_net_map[(ref, pnum)] = net_name

    for ref, fp in fps.items():
        for pad in fp.Pads():
            pnum = pad.GetNumber()
            if (ref, pnum) in pad_net_map:
                pad.SetNet(net_objs[pad_net_map[(ref, pnum)]])

    tp_labels = [
        ("3V3", 130.6, 141.9), ("VBUS", 131.0, 139.1), ("GND", 130.6, 136.9),
        ("SVCC", 135.5, 150.4), ("RST", 150.9, 130.3), ("CLK", 143.8, 141.3),
        ("DIO", 146.2, 148.0), ("ADC", 149.4, 137.6), ("SDA", 149.4, 139.8),
        ("SCL", 149.4, 135.4), ("CE", 149.5, 149.8), ("VRE", 147.7, 154.9),
        ("BIAS", 150.1, 151.9), ("GND", 149.9, 153.95), ("TIA", 149.9, 156.0),
        ("O2/CO2/LoRa", 140.0, 138.0), ("U585 915MHz RevA", 140.0, 139.7),
    ]
    for txt, lx, ly in tp_labels:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetLayer(pcbnew.B_SilkS)
        t.SetMirrored(True)
        t.SetPosition(pt(lx, ly))
        t.SetTextSize(pcbnew.VECTOR2I(int(0.65 * MM), int(1.0 * MM)))
        t.SetTextThickness(int(0.15 * MM))
        board.Add(t)

    key_ref_pos = {
        "U3": (132.50, 155.30),
        "U4": (130.00, 148.50),
        "D2": (140.00, 154.15),
    }
    for ref, fp in fps.items():
        if ref.startswith("TP") or ref in {"H1", "H2"}:
            continue
        if ref in key_ref_pos:
            fp.Reference().SetVisible(True)
            fp.Reference().SetPosition(pt(*key_ref_pos[ref]))
            fp.Reference().SetTextAngleDegrees(0)
        else:
            fp.Reference().SetVisible(False)

    board.Save(str(OUT))
    print(f"Saved placement to {OUT} ({len(fps)} footprints)")
    return board


# ---------------------------------------------------------------------------
# Fast 0.10 mm Multi-Layer A* Router (0.127 mm signals, 0.25 mm RF, 0.18 mm pwr)
# ---------------------------------------------------------------------------
def route_board(board: pcbnew.BOARD) -> None:
    GRID = 0.10
    X0, Y0 = 127.0, 127.0
    NX = int(round(26.0 / GRID)) + 1
    NY = int(round(30.0 / GRID)) + 1
    LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

    def to_g(x: float, y: float) -> tuple[int, int]:
        return (int(round((x - X0) / GRID)), int(round((y - Y0) / GRID)))

    def from_g(gx: int, gy: int) -> tuple[float, float]:
        return (X0 + gx * GRID, Y0 + gy * GRID)

    def inside_board(x: float, y: float, margin: float) -> bool:
        if not (127.0 + margin <= x <= 153.0 - margin and 127.0 + margin <= y <= 157.0 - margin):
            return False
        if y < 130.5 + margin:
            if x < 128.0 + margin or x > 152.0 - margin:
                return False
        if 135.55 - margin <= x <= 144.45 + margin and y <= 133.36 + margin:
            if not (136.775 + margin <= x <= 143.225 - margin and y >= 132.36 + margin):
                return False
        if 144.0 - margin <= y <= 145.0 + margin:
            if (128.2 - margin <= x <= 135.8 + margin) or (144.2 - margin <= x <= 151.8 + margin):
                return False
        if math.hypot(x - 128.7, y - 146.5) < 1.10 + margin or math.hypot(x - 151.3, y - 146.5) < 1.10 + margin:
            return False
        return True

    valid_track = [[inside_board(X0 + gx * GRID, Y0 + gy * GRID, 0.28) for gy in range(NY)] for gx in range(NX)]
    via_ok = [[inside_board(X0 + gx * GRID, Y0 + gy * GRID, 0.48) for gy in range(NY)] for gx in range(NX)]
    obs = [[[None if valid_track[gx][gy] else "BLOCK" for gy in range(NY)] for gx in range(NX)] for _ in range(3)]

    def mark_rect(grid, x0, y0, x1, y1, val):
        # Strictly inside [x0, x1] x [y0, y1] (using ceil/floor, never over-expanding by up to 0.099 mm!)
        gx0 = max(0, int(math.ceil((x0 - X0) / GRID - 1e-9)))
        gx1 = min(NX - 1, int(math.floor((x1 - X0) / GRID + 1e-9)))
        gy0 = max(0, int(math.ceil((y0 - Y0) / GRID - 1e-9)))
        gy1 = min(NY - 1, int(math.floor((y1 - Y0) / GRID + 1e-9)))
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                grid[gx][gy] = val

    def mark_circle(grid, cx, cy, rad, val):
        gx0 = max(0, int(math.ceil((cx - rad - X0) / GRID - 1e-9)))
        gx1 = min(NX - 1, int(math.floor((cx + rad - X0) / GRID + 1e-9)))
        gy0 = max(0, int(math.ceil((cy - rad - Y0) / GRID - 1e-9)))
        gy1 = min(NY - 1, int(math.floor((cy + rad - Y0) / GRID + 1e-9)))
        r2 = rad * rad + 1e-9
        for gx in range(gx0, gx1 + 1):
            dx = (X0 + gx * GRID) - cx
            for gy in range(gy0, gy1 + 1):
                dy = (Y0 + gy * GRID) - cy
                if dx * dx + dy * dy <= r2:
                    grid[gx][gy] = val

    # Keepouts: U4 SHT40 (all layers), U3 STCC4 (vias), J2 U.FL body (F.Cu & vias), JP1 NetTie bridge (F.Cu & vias)
    for li in range(3):
        mark_rect(obs[li], 129.15, 149.35, 130.85, 151.05, "BLOCK")
    mark_rect(via_ok, 128.90, 149.10, 131.10, 151.30, False)
    mark_rect(via_ok, 128.30, 151.90, 131.70, 156.30, False)
    mark_rect(obs[0], 128.05, 134.75, 130.65, 137.20, "BLOCK")
    mark_rect(via_ok, 127.70, 134.35, 131.00, 137.60, False)
    mark_rect(obs[0], 135.30, 146.15, 136.20, 147.05, "BLOCK")
    mark_rect(via_ok, 135.10, 145.95, 136.40, 147.25, False)

    # NPTH holes (J1 pins + pegs + H1/H2) — via_ok >= hr + 0.58 guarantees > 0.45 mm drill-to-drill!
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                p = pad.GetPosition()
                hx, hy = mm(p.x), mm(p.y)
                hr = mm(pad.GetDrillSize().x) / 2.0
                for li in range(3):
                    mark_circle(obs[li], hx, hy, hr + 0.34, "BLOCK")
                mark_circle(via_ok, hx, hy, hr + 0.58, False)

    pad_copper: list[list[list[str | None]]] = [[[None for _ in range(NY)] for _ in range(NX)] for _ in range(3)]
    pad_halo: list[list[list[set[str]]]] = [[[set() for _ in range(NY)] for _ in range(NX)] for _ in range(3)]
    pad_halo_wide: list[list[list[set[str]]]] = [[[set() for _ in range(NY)] for _ in range(NX)] for _ in range(3)]
    pads_by_net: dict[str, list[tuple[str, str, float, float, int, pcbnew.PAD]]] = {}
    pad_cells: dict[tuple[str, str], list[tuple[int, int, int]]] = {}

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            bb = pad.GetBoundingBox()
            px0, py0, px1, py1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            pc = pad.GetPosition()
            cx, cy = mm(pc.x), mm(pc.y)
            net = pad.GetNetname() or f"__NC_{ref}_{pad.GetNumber()}"
            cu_layers = list(pad.GetLayerSet().CuStack())
            lidxs = ([0] if pcbnew.F_Cu in cu_layers else []) + ([2] if pcbnew.B_Cu in cu_layers else [])
            for li in lidxs:
                mark_rect(pad_copper[li], px0, py0, px1, py1, net)
                # Strictly INSIDE pad copper so any route starting/ending at a pad_cell physically touches the pad!
                cx0 = max(0, int(math.ceil((px0 - X0) / GRID)))
                cx1 = min(NX - 1, int(math.floor((px1 - X0) / GRID)))
                cy0 = max(0, int(math.ceil((py0 - Y0) / GRID)))
                cy1 = min(NY - 1, int(math.floor((py1 - Y0) / GRID)))
                cells = pad_cells.setdefault((ref, pad.GetNumber()), [])
                for gx in range(cx0, cx1 + 1):
                    for gy in range(cy0, cy1 + 1):
                        if valid_track[gx][gy]:
                            cells.append((gx, gy, li))
                if not cells:
                    cells.append((*to_g(cx, cy), li))
            # For 0.127 mm track (half=0.0635), 0.180 mm halo => 0.1165 mm gap > 0.10 mm JLC rule!
            # For 0.15/0.25 mm track (half=0.075/0.125), 0.240 mm halo => >=0.115 mm gap > 0.10 mm!
            for halo_grid, clr in ((pad_halo, 0.180), (pad_halo_wide, 0.240)):
                gx0 = max(0, int(math.ceil((px0 - clr - X0) / GRID - 1e-9)))
                gx1 = min(NX - 1, int(math.floor((px1 + clr - X0) / GRID + 1e-9)))
                gy0 = max(0, int(math.ceil((py0 - clr - Y0) / GRID - 1e-9)))
                gy1 = min(NY - 1, int(math.floor((py1 + clr - Y0) / GRID + 1e-9)))
                for li in lidxs:
                    for gx in range(gx0, gx1 + 1):
                        for gy in range(gy0, gy1 + 1):
                            halo_grid[li][gx][gy].add(net)
            mark_rect(via_ok, px0 - 0.36, py0 - 0.36, px1 + 0.36, py1 + 0.36, False)
            if pad.GetNetname():
                pads_by_net.setdefault(pad.GetNetname(), []).append((ref, pad.GetNumber(), cx, cy, lidxs[0], pad))

    trk_halo: list[list[list[set[str]]]] = [[[set() for _ in range(NY)] for _ in range(NX)] for _ in range(3)]
    trk_halo_wide: list[list[list[set[str]]]] = [[[set() for _ in range(NY)] for _ in range(NX)] for _ in range(3)]

    def cell_free(li, gx, gy, net_name, wide=False):
        if obs[li][gx][gy] is not None and obs[li][gx][gy] != net_name:
            return False
        pc = pad_copper[li][gx][gy]
        if pc is not None and pc != net_name:
            return False
        ph = pad_halo_wide[li][gx][gy] if wide else pad_halo[li][gx][gy]
        if ph and any(n != net_name for n in ph):
            return False
        th = trk_halo_wide[li][gx][gy] if wide else trk_halo[li][gx][gy]
        if th and any(n != net_name for n in th):
            return False
        return True

    def add_seg(x1, y1, x2, y2, li, width, net_name):
        if math.hypot(x2 - x1, y2 - y1) < 1e-4:
            return
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pt(x1, y1))
        t.SetEnd(pt(x2, y2))
        t.SetLayer(LAYERS[li])
        t.SetWidth(int(round(width * MM)))
        t.SetNet(board.FindNet(net_name))
        board.Add(t)

    def mark_track(x1, y1, x2, y2, li, width, net_name):
        steps = max(1, int(math.ceil(math.hypot(x2 - x1, y2 - y1) / (GRID * 0.5))))
        rad_n = width / 2.0 + (0.180 if width <= 0.13 else 0.210)
        rad_w = width / 2.0 + 0.245
        vrad = width / 2.0 + 0.40
        for s in range(steps + 1):
            u = s / steps
            cx = x1 + (x2 - x1) * u
            cy = y1 + (y2 - y1) * u
            for hgrid, rad in ((trk_halo, rad_n), (trk_halo_wide, rad_w)):
                r2 = rad * rad
                gx0 = max(0, int(math.floor((cx - rad - X0) / GRID)))
                gx1 = min(NX - 1, int(math.ceil((cx + rad - X0) / GRID)))
                gy0 = max(0, int(math.floor((cy - rad - Y0) / GRID)))
                gy1 = min(NY - 1, int(math.ceil((cy + rad - Y0) / GRID)))
                for gx in range(gx0, gx1 + 1):
                    dx = (X0 + gx * GRID) - cx
                    for gy in range(gy0, gy1 + 1):
                        dy = (Y0 + gy * GRID) - cy
                        if dx * dx + dy * dy <= r2:
                            hgrid[li][gx][gy].add(net_name)
            mark_circle(via_ok, cx, cy, vrad, False)

    def add_via(x, y, net_name, reserve_only=False):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(x, y))
        v.SetWidth(int(round(0.45 * MM)))
        v.SetDrill(int(round(0.20 * MM)))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetNet(board.FindNet(net_name))
        if not reserve_only:
            board.Add(v)
        # 0.225 via_r + 0.175 = 0.400 -> >=0.1115 mm gap to 0.127 mm track AND allows 0.50 mm pitch neighbor!
        for hgrid, rad in ((trk_halo, 0.225 + 0.175), (trk_halo_wide, 0.225 + 0.250)):
            r2 = rad * rad
            gx0 = max(0, int(math.floor((x - rad - X0) / GRID)))
            gx1 = min(NX - 1, int(math.ceil((x + rad - X0) / GRID)))
            gy0 = max(0, int(math.floor((y - rad - Y0) / GRID)))
            gy1 = min(NY - 1, int(math.ceil((y + rad - Y0) / GRID)))
            for li in range(3):
                for gx in range(gx0, gx1 + 1):
                    dx = (X0 + gx * GRID) - x
                    for gy in range(gy0, gy1 + 1):
                        dy = (Y0 + gy * GRID) - y
                        if dx * dx + dy * dy <= r2:
                            hgrid[li][gx][gy].add(net_name)
        mark_circle(via_ok, x, y, 0.45 + 0.22, False)

    # ---- Place compact 2x2 thermal GND vias under U1 (50 mW MCU) & U6 (+22 dBm PA) + local cap GND vias ----
    # Compact 2x2 under U1 keeps 2.0+ mm wide In2.Cu/B.Cu routing highways open around all 4 sides of U1!
    gnd_thermal = [
        (147.90, 136.85), (149.30, 136.85),
        (147.90, 138.25), (149.30, 138.25),
        (136.40, 144.60),
        (137.20, 139.45), (138.30, 139.45),
        (137.20, 140.55), (138.30, 140.55),
        # Local GND vias for C36, C10/C11, C29, C26, C33.2, U7.2, Y1.2/C35.2, and RF shunts (C39, L6, C40/C37)
        (143.10, 137.90), (147.05, 143.35), (144.45, 147.15), (143.30, 150.55),
        (136.35, 135.25), (129.45, 141.70), (140.95, 141.80),
        (130.65, 140.20), (133.45, 140.53), (133.30, 142.35),
    ]
    for vx, vy in gnd_thermal:
        add_via(vx, vy, "GND")
    # Direct F.Cu GND ties to pre-placed local GND vias (+ U4.4 escape BEFORE routing!)
    for x1, y1, x2, y2 in [
        (143.10, 138.87, 143.10, 137.90),
        (146.48, 143.35, 147.05, 143.35),
        (148.02, 143.35, 147.05, 143.35),
        (145.17, 147.15, 144.45, 147.15),
        (143.97, 150.55, 143.30, 150.55),
        (136.33, 135.95, 136.35, 135.25),
        (130.29, 141.70, 129.45, 141.70),
        (130.70, 149.80, 131.30, 149.80),
        (141.85, 141.80, 140.95, 141.80),
        (140.33, 143.25, 140.95, 141.80),
        (131.47, 140.20, 130.65, 140.20),
        (133.42, 139.80, 133.45, 140.53),
        (132.43, 142.35, 133.30, 142.35),
        (132.07, 143.45, 133.30, 142.35),
    ]:
        add_seg(x1, y1, x2, y2, 0, 0.127, "GND")
        mark_track(x1, y1, x2, y2, 0, 0.127, "GND")
    # Direct F.Cu SENSOR_VCC ties: U4.3 -> C24.1 and R10.1 -> R11.1 (pull-up pair)
    for x1, y1, x2, y2 in [
        (130.70, 150.60, 132.12, 150.60),
        (133.11, 148.05, 133.11, 149.25),
    ]:
        add_seg(x1, y1, x2, y2, 0, 0.15, "SENSOR_VCC")
        mark_track(x1, y1, x2, y2, 0, 0.15, "SENSOR_VCC")
    # Pre-tie U1.7 (nRST) cleanly down X=152.70 right edge to C22.1 (151.88, 143.35) BEFORE other nets!
    for x1, y1, x2, y2 in [
        (152.0375, 137.30, 152.70, 137.30),
        (152.70, 137.30, 152.70, 143.35),
        (152.70, 143.35, 151.88, 143.35),
    ]:
        add_seg(x1, y1, x2, y2, 0, 0.127, "nRST")
        mark_track(x1, y1, x2, y2, 0, 0.127, "nRST")
    # Direct F.Cu +3V3 tie bridging C30.1 -> C32.1 -> C33.1 (all facing each other!)
    for x1, y1, x2, y2 in [
        (134.39, 133.80, 134.38, 135.60),
        (134.38, 135.60, 135.37, 135.95),
    ]:
        add_seg(x1, y1, x2, y2, 0, 0.15, "+3V3")
        mark_track(x1, y1, x2, y2, 0, 0.15, "+3V3")

    # ---- Pre-placed 2-row staggered QFN dogbone fanout vias (zero blocking, instant In2.Cu/B.Cu access!) ----
    # Maps (ref, pnum) -> (via_x, via_y, layer_idx_after_via) so router starts cleanly on In2.Cu / B.Cu!
    fanout_vias: dict[tuple[str, str], tuple[float, float]] = {}

    def add_fanout(ref: str, pnum: str, net_name: str, cx: float, cy: float, vx: float, vy: float):
        add_seg(cx, cy, vx, vy, 0, 0.127, net_name)
        mark_track(cx, cy, vx, vy, 0, 0.127, net_name)
        add_via(vx, vy, net_name)
        fanout_vias[(ref, pnum)] = (vx, vy)

    # U1.1 (+3V3, right-bottom corner) ties straight into U1.48 (+3V3, bottom-right corner) on F.Cu!
    add_seg(152.0375, 140.30, 152.0375, 141.00, 0, 0.15, "+3V3")
    add_seg(152.0375, 141.00, 151.35, 140.9875, 0, 0.15, "+3V3")
    mark_track(152.0375, 140.30, 152.0375, 141.00, 0, 0.15, "+3V3")
    mark_track(152.0375, 141.00, 151.35, 140.9875, 0, 0.15, "+3V3")

    # U6.10 & U6.11 (+3V3) bridge on F.Cu to one shared fanout via
    add_seg(139.6875, 139.25, 140.55, 139.25, 0, 0.127, "+3V3")
    add_seg(139.6875, 139.75, 140.55, 139.75, 0, 0.127, "+3V3")
    add_seg(140.55, 139.25, 140.55, 139.75, 0, 0.127, "+3V3")
    mark_track(139.6875, 139.25, 140.55, 139.25, 0, 0.127, "+3V3")
    mark_track(139.6875, 139.75, 140.55, 139.75, 0, 0.127, "+3V3")
    mark_track(140.55, 139.25, 140.55, 139.75, 0, 0.127, "+3V3")
    add_via(140.55, 139.50, "+3V3")
    fanout_vias[("U6", "10")] = (140.55, 139.50)
    fanout_vias[("U6", "11")] = (140.55, 139.50)

    def snap1(v: float) -> float:
        return math.floor(v * 10.0 + 0.5) / 10.0

    # Reserve space for the RF switch escape, which stays on F.Cu.
    add_via(128.45, 140.50, "LORA_RF_CTRL", reserve_only=True)
    add_fanout("C22", "1", "nRST", 151.88, 143.35, 152.30, 142.60)
    fanout_vias[("U1", "7")] = (152.30, 142.60)

    # Pre-placed +3V3 fanout via for C11.1 + direct F.Cu tie C11.1 -> U1.48 via through NC gap!
    add_fanout("C11", "1", "+3V3", 148.98, 143.35, 149.95, 143.35)
    add_seg(149.95, 143.35, 150.10, 142.30, 0, 0.15, "+3V3")
    add_seg(150.10, 142.30, 151.40, 141.80, 0, 0.15, "+3V3")
    mark_track(149.95, 143.35, 150.10, 142.30, 0, 0.15, "+3V3")
    mark_track(150.10, 142.30, 151.40, 141.80, 0, 0.15, "+3V3")

    # Pre-fanout U1 top (13..20, 22, 24), U1 bottom (37, 39..44, 48), U1 left (34, 36), U6 top (13..18), U6 right (9, 12), U6 left (19)
    u1_top_fan = {"13", "14", "15", "16", "17", "18", "19", "20", "22", "24"}
    u1_bot_fan = {"37", "39", "40", "41", "42", "43", "44", "48"}
    u1_lft_fan = {"34", "36"}
    u6_top_fan = {"14", "15", "16", "17", "18"}
    for net, plist in pads_by_net.items():
        if net == "GND":
            continue
        for ref, pnum, cx, cy, li, pad in plist:
            if ref == "U1" and pnum in u1_top_fan:
                vy = 133.20 if (int(pnum) % 2 == 0) else 132.50
                add_fanout(ref, pnum, net, cx, cy, snap1(cx), vy)
            elif ref == "U1" and pnum in u1_bot_fan:
                vy = 141.80 if (int(pnum) % 2 == 0) else 142.50
                add_fanout(ref, pnum, net, cx, cy, snap1(cx), vy)
            elif ref == "U1" and pnum in u1_lft_fan:
                add_fanout(ref, pnum, net, cx, cy, 144.30, snap1(cy))
            elif ref == "U6" and pnum in u6_top_fan:
                vy = 137.15 if (int(pnum) % 2 == 0) else 136.45
                add_fanout(ref, pnum, net, cx, cy, snap1(cx), vy)
            elif ref == "U6" and pnum == "9":
                add_fanout(ref, pnum, net, cx, cy, 140.55, 140.25)
            elif ref == "U6" and pnum == "12":
                add_fanout(ref, pnum, net, cx, cy, 140.55, 138.75)
            elif ref == "U6" and pnum == "19":
                add_fanout(ref, pnum, net, cx, cy, 135.10, 137.85)

    # DIO1 routes directly on the front to its first bend. Keep its escape clear.
    add_via(139.0, 136.45, "LORA_DIO1", reserve_only=True)

    def entry_point(ref, pnum, cx, cy, li, pad):
        if (ref, pnum) in fanout_vias:
            return fanout_vias[(ref, pnum)]
        fp = board.FindFootprintByReference(ref)
        fc = fp.GetPosition()
        fx, fy = mm(fc.x), mm(fc.y)
        dx, dy = cx - fx, cy - fy
        if ref == "P1":
            if pnum in {"B4", "B9"}:
                return from_g(*to_g(cx, cy + 1.05))
            return (cx, cy + 1.05)
        if ref == "D2":
            return (cx, cy - 0.65)
        if ref == "U4":
            return (128.70 if dx < 0 else 131.30, cy)
        if ref == "J2" and pnum == "1":
            return (cx, cy + 0.75)
        if ref == "JP1":
            return (cx, cy + (0.35 if dy > 0 else -0.35))
        if ref == "U7" and pnum == "4":
            return (128.4, 140.5)
        if ref == "U7" and pnum == "5":
            return (127.70, cy)
        if ref == "U1" and pnum in {"7", "9"}:
            return (152.70, cy)
        if ref == "U1" and pnum == "1":
            return (151.35, 140.99)
        if ref == "U1" and pnum in {"32", "33"}:
            return (cx - 0.75, cy)
        if ref == "U6" and pnum == "13":
            return (139.0, 136.45)
        if ref == "U6" and pnum != "25":
            if abs(dx) > abs(dy):
                return (cx + (0.65 if dx > 0 else -0.65), cy)
            else:
                return (cx, cy + (0.65 if dy > 0 else -0.65))
        return (cx, cy)

    RF_NETS = [
        "RF_ANT_UFL", "RF_ANT_SW", "RF_TX_SW", "RF_TX2", "RF_TX1", "RF_RFO",
        "RF_RX_SW", "RF_RX0", "RF_RFI_P", "RF_RFI_N",
        "LORA_VR_PA", "LORA_XTA", "LORA_TCXO_OUT", "LORA_TCXO_VDD",
        "LORA_VREG", "LORA_DCC_SW",
    ]
    USB_NETS = ["USB_DM_CONN", "USB_DP_CONN", "VBUS", "CC1"]
    O2_SENSITIVE = ["O2_RE", "O2_WE", "O2_WE_CELL", "O2_CE", "O2_TIA_MID", "O2_VBIAS", "O2_VRE", "O2_ADC", "O2_TIA"]
    LORA_DIG = ["LORA_RF_CTRL", "LORA_BUSY", "LORA_NSS", "LORA_SCK", "LORA_MISO", "LORA_MOSI", "LORA_DIO1", "LORA_NRESET"]
    OTHER_SIG = [
        "SHT_SDA", "SHT_SCL", "VCAP", "BOOT0_SW", "BOOT0",
        "RED", "GREEN", "BLUE", "CO2_SCL", "CO2_SDA", "+3V3", "SWDIO", "SWCLK", "nRST",
        "SENSOR_VCC",
        "LED_R", "LED_G", "LED_B",
    ]
    PWR_NETS = ["VBUS", "+3V3", "SENSOR_VCC"]
    route_order = RF_NETS + USB_NETS + O2_SENSITIVE + LORA_DIG + OTHER_SIG

    net_nodes: dict[str, list] = {}
    for net in route_order:
        plist = pads_by_net.get(net, [])
        if len(plist) < 2:
            continue
        width = 0.25 if net in {"RF_ANT_UFL", "RF_ANT_SW"} else (0.15 if net in PWR_NETS else 0.127)
        nodes = []
        for ref, pnum, cx, cy, li, pad in plist:
            ex, ey = entry_point(ref, pnum, cx, cy, li, pad)
            gx, gy = to_g(ex, ey)
            # If pre-fanned out via exists, router starts on all 3 layers (F.Cu, In2.Cu, B.Cu)!
            nodes.append((ref, pnum, cx, cy, ex, ey, gx, gy, li))
            if (ref, pnum) not in fanout_vias and not (ref == "U1" and pnum == "1") and math.hypot(ex - cx, ey - cy) > 1e-3:
                sw = 0.127 if (ref in {"U1", "U6"} and net in PWR_NETS) else width
                add_seg(cx, cy, ex, ey, li, sw, net)
                mark_track(cx, cy, ex, ey, li, sw, net)
        net_nodes[net] = nodes

    DIRS = [
        (1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
        (1, 1, 14), (1, -1, 14), (-1, 1, 14), (-1, -1, 14),
    ]

    # Penalize lateral F.Cu routing inside QFN perimeter bands so pins drop cleanly to In2.Cu/B.Cu instead of trapping neighbors!
    def qfn_fcu_penalty(gx: int, gy: int) -> int:
        x, y = X0 + gx * GRID, Y0 + gy * GRID
        if 143.8 <= x <= 152.9 and 132.4 <= y <= 142.7:
            return 45
        if 134.8 <= x <= 140.7 and 137.0 <= y <= 143.3:
            return 28
        return 0

    def astar(start_nodes, goal_nodes, net_name, allowed_layers=(0, 1, 2), via_cost=12, max_exp=45000, wide=False, use_qfn_pen=True, h_weight=15):
        goal_set = set(goal_nodes)
        gx_avg = sum(g[0] for g in goal_nodes) / len(goal_nodes)
        gy_avg = sum(g[1] for g in goal_nodes) / len(goal_nodes)
        pq = []
        dist = {}
        parent = {}
        for s in start_nodes:
            dist[s] = 0
            h = int(h_weight * math.hypot(s[0] - gx_avg, s[1] - gy_avg))
            heapq.heappush(pq, (h, 0, s))

        exp = 0
        while pq and exp < max_exp:
            _, d, cur = heapq.heappop(pq)
            if d > dist.get(cur, 10**9):
                continue
            exp += 1
            if cur in goal_set:
                path = [cur]
                while cur in parent:
                    cur = parent[cur]
                    path.append(cur)
                path.reverse()
                return path
            cx, cy, cl = cur
            for dx, dy, step_c in DIRS:
                nx, ny = cx + dx, cy + dy
                if not (0 <= nx < NX and 0 <= ny < NY):
                    continue
                if (nx, ny, cl) not in goal_set and not cell_free(cl, nx, ny, net_name, wide=wide):
                    continue
                l_bias = (qfn_fcu_penalty(nx, ny) if (use_qfn_pen and len(allowed_layers) > 1) else 0) if cl == 0 else (1 if cl == 1 else 2)
                nd = d + step_c + l_bias
                nxt = (nx, ny, cl)
                if nd < dist.get(nxt, 10**9):
                    dist[nxt] = nd
                    parent[nxt] = cur
                    h = int(h_weight * math.hypot(nx - gx_avg, ny - gy_avg))
                    heapq.heappush(pq, (nd + h, nd, nxt))
            if len(allowed_layers) > 1 and via_ok[cx][cy]:
                # Prevent two vias in the SAME path within 0.65 mm (avoids hole_to_hole DRC violation!)
                too_close_via = False
                anc = cur
                for _ in range(10):
                    p_anc = parent.get(anc)
                    if p_anc is None:
                        break
                    if p_anc[2] != anc[2]:
                        if math.hypot(cx - anc[0], cy - anc[1]) < 6.5:
                            too_close_via = True
                        break
                    anc = p_anc
                if not too_close_via and all(cell_free(chk, cx, cy, net_name, wide=wide) for chk in range(3)):
                    for nl in allowed_layers:
                        if nl == cl:
                            continue
                        nd = d + via_cost
                        nxt = (cx, cy, nl)
                        if nd < dist.get(nxt, 10**9):
                            dist[nxt] = nd
                            parent[nxt] = cur
                            h = int(h_weight * math.hypot(cx - gx_avg, cy - gy_avg))
                            heapq.heappush(pq, (nd + h, nd, nxt))
        return None

    def node_cells(nd):
        ref, pnum, cx, cy, ex, ey, gx, gy, li = nd
        if (ref, pnum) in fanout_vias:
            return [(gx, gy, 1), (gx, gy, 2), (gx, gy, 0)]
        if math.hypot(ex - cx, ey - cy) > 1e-3:
            return [(gx, gy, li)]
        cells = pad_cells.get((ref, pnum), [])
        return list({(gx, gy, li), *cells})

    def simplify_path(pts):
        if len(pts) <= 2:
            return pts
        out = [pts[0]]
        for i in range(1, len(pts) - 1):
            x0, y0, l0 = out[-1]
            x1, y1, l1 = pts[i]
            x2, y2, l2 = pts[i + 1]
            if l0 == l1 == l2 and (x1 - x0) * (y2 - y1) == (y1 - y0) * (x2 - x1):
                continue
            out.append(pts[i])
        out.append(pts[-1])
        return out

    failed_nets = []
    for net in route_order:
        nodes = net_nodes.get(net)
        if not nodes:
            continue
        is_rf = net.startswith("RF_")
        width = 0.25 if net in {"RF_ANT_UFL", "RF_ANT_SW"} else (0.15 if net in PWR_NETS else 0.127)
        wide = width > 0.16
        allowed = (0,) if is_rf or net in {"O2_RE", "O2_WE", "SHT_SDA", "SHT_SCL", "O2_TIA_MID", "LORA_XTA"} else (0, 1, 2)

        connected_cells = set(node_cells(nodes[0]))
        remaining = list(nodes[1:])

        while remaining:
            best_i = 0
            best_d = 1e9
            for idx, nd in enumerate(remaining):
                for cc in connected_cells:
                    d = math.hypot(nd[6] - cc[0], nd[7] - cc[1])
                    if d < best_d:
                        best_d = d
                        best_i = idx
            nd = remaining.pop(best_i)
            goal = node_cells(nd)
            path = astar(list(connected_cells), goal, net, allowed_layers=allowed, wide=wide)
            if path is None and allowed != (0, 1, 2):
                path = astar(list(connected_cells), goal, net, allowed_layers=(0, 1, 2), wide=wide, max_exp=90000, use_qfn_pen=False, h_weight=11)
            if path is None:
                path = astar(list(connected_cells), goal, net, allowed_layers=(0, 1, 2), via_cost=8, max_exp=240000, wide=False, use_qfn_pen=False, h_weight=10)
            if path is None:
                print(f"  WARN: failed to route {net} -> {nd[0]}.{nd[1]} at ({nd[2]:.2f},{nd[3]:.2f})")
                failed_nets.append((net, f"{nd[0]}.{nd[1]}"))
                connected_cells.update(goal)
                continue

            simp = simplify_path(path)
            s1x, s1y = from_g(simp[-1][0], simp[-1][1])
            if math.hypot(s1x - nd[4], s1y - nd[5]) > 1e-4:
                add_seg(s1x, s1y, nd[4], nd[5], simp[-1][2], width, net)
            for a, b in zip(simp, simp[1:]):
                ax, ay = from_g(a[0], a[1])
                bx, by = from_g(b[0], b[1])
                if a[2] != b[2]:
                    add_via(ax, ay, net)
                else:
                    add_seg(ax, ay, bx, by, a[2], width, net)
                    mark_track(ax, ay, bx, by, a[2], width, net)
            for c in path:
                connected_cells.add(c)
            connected_cells.update(goal)
        n0 = nodes[0]
        g0x, g0y = from_g(n0[6], n0[7])
        if (n0[0], n0[1]) not in fanout_vias and math.hypot(g0x - n0[4], g0y - n0[5]) > 1e-4:
            add_seg(g0x, g0y, n0[4], n0[5], n0[8], width, net)

    # Explicit GND escape for U3.3 / U3.4 (inside Zone 1 copper-pour keepout)
    add_seg(128.975, 155.25, 128.975, 156.45, 0, 0.15, "GND")
    add_seg(130.000, 155.625, 130.000, 156.45, 0, 0.15, "GND")
    add_seg(128.975, 156.45, 130.000, 156.45, 0, 0.15, "GND")
    mark_track(128.975, 155.25, 130.000, 156.45, 0, 0.15, "GND")

    # Local GND vias near every SMD GND pad via direct same-layer BFS to nearest legal via_ok or existing GND!
    from collections import deque
    gnd_via_pts = list(gnd_thermal)
    gnd_connected_by_layer = [{to_g(vx, vy) for vx, vy in gnd_via_pts} for _ in range(3)]
    gnd_untied = []
    for ref, pnum, cx, cy, li, pad in pads_by_net.get("GND", []):
        if (ref == "U1" and pnum == "49") or (ref == "U6" and pnum == "25") or (ref == "U3"):
            continue
        # Use ONLY this single pad's bounding box (never merge multi-pad P1.SH or J2.2!)
        bb = pad.GetBoundingBox()
        px0, py0, px1, py1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
        cx0 = max(0, int(math.ceil((px0 - X0) / GRID - 1e-9)))
        cx1 = min(NX - 1, int(math.floor((px1 - X0) / GRID + 1e-9)))
        cy0 = max(0, int(math.ceil((py0 - Y0) / GRID - 1e-9)))
        cy1 = min(NY - 1, int(math.floor((py1 - Y0) / GRID + 1e-9)))
        if ref == "U4" and pnum == "4":
            starts = [to_g(131.30, 149.80)]
        else:
            starts = [
                (gx, gy)
                for gx in range(cx0, cx1 + 1)
                for gy in range(cy0, cy1 + 1)
                if valid_track[gx][gy] and cell_free(li, gx, gy, "GND")
            ]
            if not starts:
                starts = [to_g(cx, cy)]
        q = deque(starts)
        prev: dict[tuple[int, int], tuple[int, int] | None] = {s: None for s in starts}
        hit = None
        hit_is_new_via = False
        exp = 0
        while q and exp < 8000:
            cur = q.popleft()
            exp += 1
            gx, gy = cur
            if cur in gnd_connected_by_layer[li]:
                hit = cur
                hit_is_new_via = False
                break
            if via_ok[gx][gy] and all(cell_free(chk, gx, gy, "GND") for chk in range(3)):
                hit = cur
                hit_is_new_via = True
                break
            for dx, dy, _ in DIRS:
                nx, ny = gx + dx, gy + dy
                if not (0 <= nx < NX and 0 <= ny < NY) or (nx, ny) in prev:
                    continue
                if cell_free(li, nx, ny, "GND"):
                    prev[(nx, ny)] = cur
                    q.append((nx, ny))
        if hit is not None:
            path2 = []
            c = hit
            while c is not None:
                path2.append((c[0], c[1], li))
                c = prev[c]
            path2.reverse()
            if hit_is_new_via:
                vx, vy = from_g(hit[0], hit[1])
                add_via(vx, vy, "GND")
                gnd_via_pts.append((vx, vy))
                for l_i in range(3):
                    gnd_connected_by_layer[l_i].add(hit)
            simp = simplify_path(path2)
            for a, b in zip(simp, simp[1:]):
                ax, ay = from_g(a[0], a[1])
                bx, by = from_g(b[0], b[1])
                add_seg(ax, ay, bx, by, li, 0.127, "GND")
                mark_track(ax, ay, bx, by, li, 0.127, "GND")
            for c_pt in path2:
                gnd_connected_by_layer[li].add((c_pt[0], c_pt[1]))
            for s_pt in starts:
                gnd_connected_by_layer[li].add(s_pt)
            gx_s, gy_s = from_g(simp[0][0], simp[0][1])
            if not (px0 <= gx_s <= px1 and py0 <= gy_s <= py1):
                add_seg(gx_s, gy_s, cx, cy, li, 0.127, "GND")
        else:
            gnd_untied.append(f"{ref}.{pnum}")
    if gnd_untied:
        print("  WARN: GND pads not explicitly tied:", gnd_untied)

    for sx in [127.9, 129.5, 131.0, 132.8, 134.8, 136.8, 139.0, 142.0, 144.2, 152.0]:
        for sy in [134.8, 137.0, 139.0, 141.0, 143.4, 146.5, 151.0, 156.2]:
            gx, gy = to_g(sx, sy)
            if 0 <= gx < NX and 0 <= gy < NY and via_ok[gx][gy]:
                if all(cell_free(chk, gx, gy, "GND") for chk in range(3)):
                    add_via(sx, sy, "GND")
                    gnd_via_pts.append((sx, sy))

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    board.Save(str(OUT))
    print(f"Routed {len(route_order)} nets, placed {len(gnd_via_pts) + len(gnd_thermal)} GND vias, failed={len(failed_nets)}")
    if failed_nets:
        raise SystemExit(f"Unrouted connections: {failed_nets}")


if __name__ == "__main__":
    b = build_board()
    route_board(b)
