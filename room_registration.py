import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    BG_COLOR,
    SIDEBAR_COLOR,
    MUTED_COLOR,
    FONT
)

class RoomRegistration:

    # -------------------- ROOM SETTINGS --------------------

    ROOM_RATES = {
        "Single": 120,
        "Double": 180,
        "Deluxe": 250,
        "Suite": 350
    }

    # -------------------- INITIALIZE --------------------

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.build_rooms_tab()

    # -------------------- ROOM REGISTRATION --------------------

    def build_rooms_tab(self):

        ttk.Label(
            self.parent,
            text="Room Registration",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Register and manage hotel rooms.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # -------------------- ROOM FORM --------------------

        form = ttk.LabelFrame(
            self.parent,
            text="Room Information",
            padding=15
        )

        form.pack(fill="x", pady=(0, 15))

        self.room_number_var = tk.StringVar()
        self.room_type_var = tk.StringVar(value="Single")
        self.rate_var = tk.StringVar(value="120.00")

        # Room Number

        ttk.Label(
            form,
            text="Room Number"
        ).grid(
            row=0, column=0,
            sticky="w", padx=5, pady=5
        )

        self.room_number_entry = ttk.Entry(
            form,
            textvariable=self.room_number_var,
            width=20
        )

        self.room_number_entry.grid(
            row=1, column=0,
            sticky="w", padx=5, pady=5
        )

        # Room Type

        ttk.Label(
            form,
            text="Room Type"
        ).grid(
            row=0, column=1,
            sticky="w", padx=5, pady=5
        )

        self.room_type_box = ttk.Combobox(
            form,
            textvariable=self.room_type_var,
            values=list(self.ROOM_RATES.keys()),
            state="readonly",
            style="RoomType.TCombobox",
            width=18
        )

        self.room_type_box.grid(
            row=1, column=1,
            sticky="w", padx=5, pady=5
        )

        self.room_type_box.bind(
            "<<ComboboxSelected>>",
            self.update_rate
        )

        # Nightly Rate

        ttk.Label(
            form,
            text="Nightly Rate (RM)"
        ).grid(
            row=0, column=2,
            sticky="w", padx=5, pady=5
        )

        self.rate_entry = ttk.Entry(
            form,
            textvariable=self.rate_var,
            width=20,
            style="NightlyRate.TEntry",
            state="readonly"
        )

        self.rate_entry.grid(
            row=1, column=2,
            sticky="w", padx=5, pady=5
        )

        # -------------------- FORM BUTTONS --------------------

        self.room_search_var = tk.StringVar()
        button_frame = ttk.Frame(form, style="Card.TFrame")

        button_frame.grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=5,
            pady=(12, 0)
        )
        form.columnconfigure(2, weight=1)

        ttk.Button(
            button_frame,
            text="Add Room",
            style="Accent.TButton",
            command=self.add_room
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="Update Room",
            command=self.update_room
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Delete Selected",
            command=self.delete_selected_rooms
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_room_form
        ).pack(side="left", padx=5)

        self.room_search_button = ttk.Button(
            button_frame,
            text="🔍 Search",
            width=10,
            style="SearchIcon.TButton",
            command=self.toggle_room_search
        )
        self.room_search_button.pack(side="right", padx=(8, 0))

        self.room_search_hint = ttk.Label(
            button_frame,
            text="Try: 101, Double, 180.00",
            foreground=MUTED_COLOR
        )

        self.room_search_entry = ttk.Entry(
            button_frame,
            textvariable=self.room_search_var,
            width=18
        )

        # -------------------- ROOM LIST --------------------

        list_frame = ttk.LabelFrame(
            self.parent,
            text="Registered Rooms",
            padding=12
        )

        list_frame.pack(
            fill="both",
            expand=True
        )

        # -------------------- TREEVIEW --------------------

        columns = (
            "room",
            "type",
            "rate"
        )

        self.room_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=12,
            selectmode="browse"
        )

        self.room_tree.heading(
            "room",
            text="Room Number"
        )

        self.room_tree.heading(
            "type",
            text="Room Type"
        )

        self.room_tree.heading(
            "rate",
            text="Nightly Rate (RM)"
        )

        self.room_tree.column(
            "room",
            width=130,
            anchor="center"
        )

        self.room_tree.column(
            "type",
            width=150,
            anchor="center"
        )

        self.room_tree.column(
            "rate",
            width=130,
            anchor="center"
        )

        self.room_tree.pack(
            fill="both",
            expand=True
        )

        self.room_tree.bind(
            "<<TreeviewSelect>>",
            self.on_room_select
        )

        self.room_search_var.trace_add(
            "write",
            lambda *_: self.refresh_room_tree()
        )

        self.refresh_room_tree()

    def toggle_room_search(self):

        if self.room_search_entry.winfo_manager():
            self.room_search_var.set("")
            self.room_search_entry.pack_forget()
            self.room_search_hint.pack_forget()
            self.room_search_button.configure(text="🔍 Search")
            return

        self.room_search_hint.pack(
            side="right",
            padx=(0, 8)
        )
        self.room_search_entry.pack(
            side="right",
            padx=(0, 8)
        )
        self.room_search_button.configure(text="×")
        self.room_search_entry.focus_set()

    # -------------------- UPDATE NIGHTLY RATE --------------------

    def update_rate(self, event=None):

        room_type = self.room_type_var.get()

        rate = self.ROOM_RATES.get(room_type, 0)

        self.rate_var.set(f"{rate:.2f}")

    # -------------------- ADD ROOM --------------------

    def add_room(self):

        room = self.room_number_var.get().strip()

        # Validate Room Number

        if len(room) != 3 or not room.isdigit():

            messagebox.showwarning(
                "Invalid Room Number",
                "Room Number must contain exactly 3 digits."
            )
            return

        room_type = self.room_type_var.get()

        if room_type not in self.ROOM_RATES:

            messagebox.showwarning(
                "Missing Information",
                "Please select a room type."
            )
            return

        # Check Duplicate Room Number

        if self.app.find_room(room):

            messagebox.showerror(
                "Duplicate Room",
                "This Room Number already exists."
            )
            return

        rate = self.ROOM_RATES[room_type]

        new_room = {
            "room_number": room,
            "room_type": room_type,
            "nightly_rate": rate,
            "status": "Available"
        }

        self.app.conn.data["rooms"].append(new_room)

        self.app.conn.commit()

        self.clear_room_form()
        self.refresh_room_tree()
        self.app.refresh_all()

        messagebox.showinfo(
            "Success",
            f"Room {room} added successfully."
        )

    # -------------------- UPDATE ROOM --------------------

    def update_room(self):

        existing_window = getattr(self, "_update_window", None)
        if existing_window is not None and existing_window.winfo_exists():
            existing_window.deiconify()
            existing_window.lift()
            existing_window.focus_force()
            return

        room_number = self.room_number_var.get().strip()

        room = self.app.find_room(room_number)

        if not room:

            messagebox.showwarning(
                "Room Not Found",
                "Please select a room from the Registered Rooms table."
            )
            return

        # -------------------- POPUP WINDOW --------------------

        update_window = tk.Toplevel(self.parent)
        self._update_window = update_window
        update_window.withdraw()
        update_window.configure(bg=BG_COLOR)
        self.app.set_window_icon(update_window)

        update_window.title("Update Room")
        update_window.geometry("450x370")
        update_window.resizable(False, False)

        # -------------------- TITLE --------------------

        ttk.Label(
            update_window,
            text="Update Room Information",
            style="PageTitle.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        ttk.Label(
            update_window,
            text="Modify room type and update the nightly rate.",
            style="Subtitle.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 20)
        )

        # -------------------- FORM --------------------

        form = ttk.Frame(update_window)

        form.pack(
            fill="x",
            padx=25
        )

        # Room Number

        ttk.Label(
            form,
            text="Room Number"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=10
        )

        self.update_room_id_var = tk.StringVar(
            master=update_window,
            value=str(room["room_number"])
        )

        ttk.Entry(
            form,
            textvariable=self.update_room_id_var,
            state="readonly",
            style="NightlyRate.TEntry",
            width=28
        ).grid(
            row=0,
            column=1,
            padx=10,
            sticky="w"
        )

        # Room Type

        ttk.Label(
            form,
            text="Room Type"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=10
        )

        room_type_var = tk.StringVar(
            value=room["room_type"]
        )

        room_type_box = ttk.Combobox(
            form,
            textvariable=room_type_var,
            values=list(self.ROOM_RATES.keys()),
            state="readonly",
            style="RoomType.TCombobox",
            width=25
        )

        room_type_box.grid(
            row=1,
            column=1,
            padx=10,
            sticky="w"
        )

        # Nightly Rate

        ttk.Label(
            form,
            text="Nightly Rate (RM)"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=10
        )

        rate_var = tk.StringVar(
            value=f'{room["nightly_rate"]:.2f}'
        )

        ttk.Entry(
            form,
            textvariable=rate_var,
            state="readonly",
            style="NightlyRate.TEntry",
            width=28
        ).grid(
            row=2,
            column=1,
            padx=10,
            sticky="w"
        )

        # -------------------- AUTOMATIC PRICE UPDATE --------------------

        def update_popup_rate(event=None):

            selected_type = room_type_var.get()

            rate = self.ROOM_RATES.get(selected_type, 0)

            rate_var.set(f"{rate:.2f}")

        room_type_box.bind(
            "<<ComboboxSelected>>",
            update_popup_rate
        )

        # -------------------- SAVE CHANGES --------------------

        def save_changes():

            new_type = room_type_var.get()

            if new_type not in self.ROOM_RATES:

                messagebox.showwarning(
                    "Invalid Room Type",
                    "Please select a valid room type.",
                    parent=update_window
                )
                return

            new_rate = self.ROOM_RATES[new_type]

            # Update Room Information

            room["room_type"] = new_type
            room["nightly_rate"] = new_rate

            # Save Changes

            self.app.conn.commit()

            # Refresh Room List

            self.refresh_room_tree()
            self.app.refresh_all()

            update_window.destroy()

            messagebox.showinfo(
                "Success",
                f"Room {room_number} updated successfully."
            )

        # -------------------- BUTTONS --------------------

        button_frame = ttk.Frame(update_window)

        button_frame.pack(
            fill="x",
            padx=25,
            pady=30
        )

        ttk.Button(
            button_frame,
            text="Save Changes",
            style="Accent.TButton",
            command=save_changes
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ttk.Button(
            button_frame,
            text="Cancel",
            command=update_window.destroy
        ).pack(
            side="left"
        )

        update_window.transient(self.parent)
        update_window.update_idletasks()
        update_window.deiconify()
        update_window.lift()
        update_window.grab_set()

    # -------------------- SELECT ROOM --------------------

    def on_room_select(self, event=None):

        selected = self.room_tree.selection()

        if not selected:
            return

        values = self.room_tree.item(
            selected[0],
            "values"
        )

        if not values:
            return

        self.room_number_var.set(values[0])
        self.room_type_var.set(values[1])

        self.update_rate()

    # -------------------- DELETE SELECTED ROOM --------------------

    def delete_selected_rooms(self):

        selected = self.room_tree.selection()

        if not selected:

            messagebox.showwarning(
                "No Selection",
                "Please select a room to delete."
            )
            return

        room_number = self.room_tree.item(
            selected[0],
            "values"
        )[0]

        active_statuses = [
            "Reserved",
            "Checked In",
            "Checked-in"
        ]

        bookings = self.app.conn.data["bookings"]

        has_active_booking = any(
            str(booking["room_number"]) == room_number
            and booking["status"] in active_statuses
            for booking in bookings
        )

        if has_active_booking:

            messagebox.showwarning(
                "Cannot Delete",
                "This room has an active booking."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete room {room_number}?"
        )

        if not confirm:
            return

        self.app.conn.data["rooms"] = [
            room for room in self.app.conn.data["rooms"]
            if str(room["room_number"]) != room_number
        ]

        self.app.conn.commit()

        self.clear_room_form()
        self.refresh_room_tree()
        self.app.refresh_all()

        messagebox.showinfo(
            "Success",
            f"Room {room_number} deleted successfully."
        )

    # -------------------- CLEAR FORM --------------------

    def clear_room_form(self):

        self.room_number_var.set("")
        self.room_type_var.set("Single")

        self.update_rate()

        for item in self.room_tree.selection():

            self.room_tree.selection_remove(item)

    # -------------------- REFRESH ROOM LIST --------------------

    def refresh_room_tree(self):

        for item in self.room_tree.get_children():

            self.room_tree.delete(item)

        rooms = self.app.conn.data["rooms"]

        rooms = sorted(
            rooms,
            key=lambda room: str(room["room_number"])
        )
        search_text = self.room_search_var.get().strip().casefold()

        for room in rooms:

            room_number = str(room["room_number"])
            values = (
                room_number,
                room["room_type"],
                f"{float(room['nightly_rate']):.2f}"
            )

            if search_text and not any(
                search_text in str(value).casefold()
                for value in values
            ):
                continue

            self.room_tree.insert(
                "",
                "end",
                values=values
            )