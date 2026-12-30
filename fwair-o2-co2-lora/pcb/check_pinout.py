"""Compare the saved board against package pinouts independently of the generator."""

import re
from check_one_side import BOARD, block_end

# Semtech SX1261/2 datasheet table 2-1. KiCad numbers the exposed pad 25.
radio = """
+3V3 GND LORA_XTA NC GND LORA_TCXO_VDD
LORA_VREG GND LORA_DCC_SW +3V3 +3V3 LORA_RF_CTRL
LORA_DIO1 LORA_BUSY LORA_NRESET LORA_MISO LORA_MOSI LORA_SCK
LORA_NSS GND RF_RFI_P RF_RFI_N RF_RFO LORA_VR_PA GND
"""
# U585 UFQFPN48, pins 13 through 20 correspond to PA3..PA7 and PB0..PB2.
interface = "O2_ADC LORA_NSS LORA_SCK LORA_MISO LORA_MOSI LORA_BUSY LORA_DIO1 LORA_NRESET"
expected = {
    "U1": dict(enumerate(interface.split(), 13)),
    "U6": dict(enumerate(radio.split(), 1)),
    "U7": dict(enumerate("RF_TX_SW GND RF_RX_SW LORA_RF_CTRL RF_ANT_SW +3V3".split(), 1)),
}

text = BOARD.read_text()
for ref, pins in expected.items():
    pos = text.index(f'(property "Reference" "{ref}"')
    start = text.rindex("(footprint ", 0, pos)
    fp = text[start:block_end(text, start) + 1]
    for pin, net in pins.items():
        pos = fp.index(f'(pad "{pin}" ')
        pad = fp[pos:block_end(fp, pos) + 1]
        match = re.search(r'\(net "([^"]+)"\)', pad)
        actual = match[1] if match else "NC"
        if actual != net:
            raise SystemExit(f"{ref}.{pin} expected {net}, found {actual}")
print("MCU sensor and radio interface, SX1262 and PE4259 pin checks passed")
