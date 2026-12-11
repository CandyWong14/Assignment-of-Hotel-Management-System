import tkinter as tk

from config import (
    BG_COLOR,
    SIDEBAR_COLOR,
    CARD_COLOR,
    GOLD_COLOR,
    MUTED_COLOR,
    BORDER_COLOR,
    TEXT_COLOR,
    FONT,
    STATUS_COLORS
)

class Dashboard:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.dashboard_values = {}

        self.build_dashboard()

    def build_dashboard(self):

        tk.Label(
            self.parent,
            text="Dashboard Overview",
            font=(FONT, 20, "bold"),
            bg=BG_COLOR,
            fg=SIDEBAR_COLOR
        ).pack(anchor="w")

        tk.Label(
            self.parent,
            text="Welcome to your hotel management dashboard.",
            font=(FONT, 10),
            bg=BG_COLOR,
            fg=MUTED_COLOR
        ).pack(anchor="w", pady=(5, 20))

        cards = tk.Frame(
            self.parent,
            bg=BG_COLOR
        )
        cards.pack(fill="x")

        card_info = [
            ("Total Rooms", "total", None),
            ("Available", "available", "Available"),
            ("Reserved", "reserved", "Reserved"),
            ("Occupied", "occupied", "Occupied")
        ]

        for title, key, status in card_info:

            if status is None:
                card_background = "#DDD7CC"
                status_foreground = "#5F5A52"
            else:
                card_background, status_foreground = STATUS_COLORS[status]

            card = tk.Frame(
                cards,
                bg=card_background,
                padx=17,
                pady=18,
                highlightbackground=BORDER_COLOR,
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 10)
            )

            tk.Label(
                card,
                text=title,
                font=(FONT, 9),
                bg=card_background,
                fg=status_foreground
            ).pack(anchor="w")

            value = tk.Label(
                card,
                text="0",
                font=(FONT, 25, "bold"),
                bg=card_background,
                fg=status_foreground
            )

            value.pack(anchor="w", pady=(9, 0))

            self.dashboard_values[key] = value

        # Quick Guide

        tk.Label(
            self.parent,
            text="Quick Guide",
            font=(FONT, 15, "bold"),
            bg=BG_COLOR,
            fg=SIDEBAR_COLOR
        ).pack(anchor="w", pady=(30, 12))

        guide = (
            "1. Register hotel rooms in Room Registration.\n"
            "2. Check room status and filter rooms in Room Availability.\n"
            "3. Create a reservation in Guest Booking.\n"
            "4. Use the Booking ID to process check-in and check-out.\n"
            "5. View room occupancy and accommodation revenue in Hotel Reports."
        )

        guide_box = tk.Frame(
            self.parent,
            bg=CARD_COLOR,
            padx=18,
            pady=18,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        guide_box.pack(fill="x")

        tk.Label(
            guide_box,
            text=guide,
            justify="left",
            font=(FONT, 10),
            bg=CARD_COLOR,
            fg=TEXT_COLOR
        ).pack(anchor="w")

    def refresh_dashboard(self):

        rooms = self.app.conn.data["rooms"]

        total = len(rooms)
        available = 0
        reserved = 0
        occupied = 0

        for room in rooms:

            if room["status"] == "Available":
                available += 1

            elif room["status"] == "Reserved":
                reserved += 1

            elif room["status"] == "Occupied":
                occupied += 1

        self.dashboard_values["total"].configure(
            text=str(total)
        )

        self.dashboard_values["available"].configure(
            text=str(available)
        )

        self.dashboard_values["reserved"].configure(
            text=str(reserved)
        )

        self.dashboard_values["occupied"].configure(
            text=str(occupied)
        )