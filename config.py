import os

# -------------------- COLOUR THEME --------------------

BG_COLOR = "#F7F5EF"
SIDEBAR_COLOR = "#1C1C1C"
CARD_COLOR = "#FFFFFF"
GOLD_COLOR = "#D4AF37"
LIGHT_GOLD = "#F2D77A"
TEXT_COLOR = "#333333"
MUTED_COLOR = "#858078"
BORDER_COLOR = "#E8E1D3"
ENTRY_COLOR = "#FFFFFF"
SELECT_COLOR = "#F8EECF"

FONT = "Georgia"


# -------------------- FILE SETUP --------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

JSON_NAME = os.path.join(
    BASE_DIR,
    "RoomsManagement.json"
)

PAYMENT_QR_PATH = os.path.join(
    BASE_DIR,
    "payment_qr.png"
)