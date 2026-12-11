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

STATUS_COLORS = {
    "Available": ("#E8F5EC", "#237A3B"),
    "Reserved": ("#FFF3D6", "#9A6700"),
    "Occupied": ("#FCE8E8", "#B42318")
}

STATUS_TAGS = {
    "Available": "Available",
    "Reserved": "Reserved",
    "Occupied": "Occupied",
    "Checked In": "Occupied",
    "Completed": "Available",
    "Cancelled": "Occupied",
    "Paid": "Available",
    "Payment Pending": "Reserved",
    "Pending Return": "Reserved",
    "Returned": "Available"
}


def configure_status_tags(widget, include_foreground=True):
    for tag, (background, foreground) in STATUS_COLORS.items():
        options = {"background": background}
        if include_foreground:
            options["foreground"] = foreground
        widget.tag_configure(tag, **options)


def status_tags(status):
    tag = STATUS_TAGS.get(status)
    return (tag,) if tag else ()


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