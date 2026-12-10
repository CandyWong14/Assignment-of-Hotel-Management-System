import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    BG_COLOR,
    CARD_COLOR,
    MUTED_COLOR,
    BORDER_COLOR,
    FONT
)


class RoomAvailability:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.build_availability_tab()

    def build_availability_tab(self):

        # ==============================
        # PAGE TITLE
        # ==============================

        ttk.Label(
            self.parent,
            text="Room Availability",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="View and filter rooms by their current status and type.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # ==============================
        # SUMMARY CARDS
        # ==============================

        summary_frame = tk.Frame(
            self.parent,
            bg=BG_COLOR
        )
        summary_frame.pack(fill="x", pady=(0, 20))

        self.summary_values = {}

        cards = [
            ("Total Rooms", "total"),
            ("Available", "available"),
            ("Reserved", "reserved"),
            ("Occupied", "occupied")
        ]

        for title, key in cards:

            card = tk.Frame(
                summary_frame,
                bg=CARD_COLOR,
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
                bg=CARD_COLOR,
                fg=MUTED_COLOR
            ).pack(anchor="w")

            value = tk.Label(
                card,
                text="0",
                font=(FONT, 25, "bold"),
                bg=CARD_COLOR,
                fg="#B28D25"
            )

            value.pack(anchor="w", pady=(9, 0))
            self.summary_values[key] = value

        self.search_var = tk.StringVar()

        # ==============================
        # FILTERS
        # ==============================

        filters = ttk.Frame(self.parent)
        filters.pack(fill="x", pady=(0, 15))

        self.availability_status_var = tk.StringVar(value="All")
        self.availability_type_var = tk.StringVar(value="All")

        self.search_button = ttk.Button(
            filters,
            text="🔍",
            width=2,
            style="SearchIcon.TButton",
            command=self.toggle_search
        )
        self.search_button.pack(side="right", padx=(8, 0))

        self.search_entry = ttk.Entry(
            filters,
            textvariable=self.search_var,
            width=16
        )

        self.status_label = ttk.Label(
            filters,
            text="Filter by Status:"
        )
        self.status_label.pack(side="left", padx=(0, 5))

        status_box = ttk.Combobox(
            filters,
            textvariable=self.availability_status_var,
            values=[
                "All",
                "Available",
                "Reserved",
                "Occupied"
            ],
            state="readonly",
            width=15
        )

        status_box.pack(side="left", padx=(0, 18))

        ttk.Label(
            filters,
            text="Filter by Room Type:"
        ).pack(side="left", padx=(0, 5))

        type_box = ttk.Combobox(
            filters,
            textvariable=self.availability_type_var,
            values=[
                "All",
                "Single",
                "Double",
                "Deluxe",
                "Suite"
            ],
            state="readonly",
            width=15
        )

        type_box.pack(side="left", padx=(0, 10))

        ttk.Button(
            filters,
            text="Apply Filter",
            style="Accent.TButton",
            command=self.apply_filters
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            filters,
            text="Clear Filter",
            command=self.clear_filters
        ).pack(side="left")

        # ==============================
        # ROOM TABLE
        # ==============================

        self.availability_tree = self.app.create_tree(
            self.parent,
            ("room", "type", "rate", "status"),
            (
                "Room Number",
                "Room Type",
                "Nightly Rate (RM)",
                "Status"
            ),
            (160, 200, 200, 180)
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_availability()
        )

        # Load rooms when page opens
        self.refresh_availability()

    def toggle_search(self):

        if self.search_entry.winfo_manager():
            self.search_var.set("")
            self.search_entry.pack_forget()
            self.search_button.configure(text="🔍")
            return

        self.search_entry.pack(
            side="right",
            padx=(0, 8)
        )
        self.search_button.configure(text="×")
        self.search_entry.focus_set()

    # ==============================
    # APPLY FILTERS
    # ==============================

    def apply_filters(self):
        self.refresh_availability()

        if not self.availability_tree.get_children():
            messagebox.showerror(
                "No Rooms Found",
                "No rooms match the selected filters."
            )

    # ==============================
    # UPDATE SUMMARY CARDS
    # ==============================

    def update_summary(self):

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

        self.summary_values["total"].configure(text=str(total))
        self.summary_values["available"].configure(text=str(available))
        self.summary_values["reserved"].configure(text=str(reserved))
        self.summary_values["occupied"].configure(text=str(occupied))

    # ==============================
    # REFRESH AVAILABILITY
    # ==============================

    def refresh_availability(self):

        # Clear existing table
        for item in self.availability_tree.get_children():
            self.availability_tree.delete(item)

        rooms = self.app.conn.data["rooms"]

        selected_status = self.availability_status_var.get()
        selected_type = self.availability_type_var.get()
        search_text = self.search_var.get().strip().casefold()

        matched_rooms = []

        for room in rooms:

            searchable_values = (
                str(room["room_number"]),
                str(room["room_type"]),
                f'{room["nightly_rate"]:.2f}',
                str(room["status"])
            )

            if search_text and not any(
                search_text in value.casefold()
                for value in searchable_values
            ):
                continue

            # Filter by Status
            if (
                selected_status != "All"
                and room["status"] != selected_status
            ):
                continue

            # Filter by Room Type
            if (
                selected_type != "All"
                and room["room_type"] != selected_type
            ):
                continue

            matched_rooms.append(room)

        matched_rooms.sort(
            key=lambda room: str(room["room_number"])
        )

        # Display matching rooms
        for room in matched_rooms:

            self.availability_tree.insert(
                "",
                "end",
                values=(
                    room["room_number"],
                    room["room_type"],
                    f'{room["nightly_rate"]:.2f}',
                    room["status"]
                )
            )

        # Update Summary Cards
        self.update_summary()

    # ==============================
    # CLEAR FILTERS
    # ==============================

    def clear_filters(self):

        self.availability_status_var.set("All")
        self.availability_type_var.set("All")

        self.refresh_availability()