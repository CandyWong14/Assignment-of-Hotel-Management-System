
import random
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from tkcalendar import DateEntry

from config import FONT


class GuestBooking:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.build_booking_tab()

    # ==================================================
    # BUILD BOOKING PAGE
    # ==================================================

    def build_booking_tab(self):

        ttk.Label(
            self.parent,
            text="Guest Booking",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Create and manage guest reservations.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        form = ttk.LabelFrame(
            self.parent,
            text="Create Reservation",
            padding=15
        )

        form.pack(fill="x")

        self.guest_name_var = tk.StringVar()
        self.booking_room_type_var = tk.StringVar()
        self.available_room_by_type = {}
        self.nights_var = tk.StringVar(value="1")

        self.booking_cost_var = tk.StringVar(
            value="Estimated Cost: RM 0.00"
        )

        # -------------------- GUEST NAME --------------------

        ttk.Label(
            form,
            text="Guest Name"
        ).grid(
            row=0, column=0,
            sticky="w", padx=5, pady=5
        )

        ttk.Entry(
            form,
            textvariable=self.guest_name_var,
            width=22
        ).grid(
            row=1, column=0,
            sticky="ew", padx=5
        )

        # -------------------- AVAILABLE ROOM --------------------

        ttk.Label(
            form,
            text="Available Room Type"
        ).grid(
            row=0, column=1,
            sticky="w", padx=5, pady=5
        )

        self.booking_room_box = ttk.Combobox(
            form,
            textvariable=self.booking_room_type_var,
            state="readonly",
            width=18
        )

        self.booking_room_box.grid(
            row=1, column=1,
            sticky="ew", padx=5
        )

        self.booking_room_box.bind(
            "<<ComboboxSelected>>",
            self.calculate_booking_cost
        )

        # -------------------- NUMBER OF NIGHTS --------------------

        ttk.Label(
            form,
            text="Number of Nights"
        ).grid(
            row=0, column=2,
            sticky="w", padx=5, pady=5
        )

        nights_entry = ttk.Entry(
            form,
            textvariable=self.nights_var,
            width=12
        )

        nights_entry.grid(
            row=1, column=2,
            sticky="ew", padx=5
        )

        nights_entry.bind(
            "<KeyRelease>",
            self.calculate_booking_cost
        )

        # -------------------- BOOKING DATE --------------------

        ttk.Label(
            form,
            text="Booking Date"
        ).grid(
            row=0, column=3,
            sticky="w", padx=5, pady=5
        )

        self.booking_date = DateEntry(
            form,
            width=14,
            date_pattern="yyyy-mm-dd",
            background="#252525",
            foreground="white",
            borderwidth=2,
            mindate=date.today(),
            firstweekday="sunday",
            showweeknumbers=False
        )
        self.booking_date._calendar.bind(
            "<FocusOut>",
            self.handle_booking_calendar_focus_out
        )

        self.booking_date.grid(
            row=1, column=3,
            sticky="ew", padx=5
        )
        # -------------------- ESTIMATED COST --------------------

        ttk.Label(
            form,
            textvariable=self.booking_cost_var,
            font=(FONT, 11, "bold"),
            foreground="#A18432",
            background="#FFFFFF"
        ).grid(
            row=2,
            column=0,
            columnspan=4,
            sticky="w",
            padx=5,
            pady=12
        )

        for col in range(4):
            form.columnconfigure(col, weight=1)

        # -------------------- CREATE BOOKING BUTTON --------------------

        ttk.Button(
            form,
            text="Create Booking",
            style="Accent.TButton",
            command=self.create_booking
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        # -------------------- BOOKING RECORDS --------------------

        ttk.Label(
            self.parent,
            text="Booking Records",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(20, 10))

        self.booking_tree = self.app.create_tree(
            self.parent,
            (
                "booking_date",
                "id",
                "guest",
                "room",
                "room_type",
                "nights",
                "cost",
                "status"
            ),
            (
                "Booking Date",
                "Booking ID",
                "Guest Name",
                "Room Number",
                "Room Type",
                "Nights",
                "Total Cost (RM)",
                "Status"
            ),
            (110, 90, 150, 80, 100, 70, 130, 100)
        )

    def handle_booking_calendar_focus_out(self, _event=None):

        self.parent.after_idle(self.update_booking_calendar_focus)

    def update_booking_calendar_focus(self):

        popup = self.booking_date._top_cal
        if not popup.winfo_viewable():
            return

        pointer_x, pointer_y = self.parent.winfo_pointerxy()
        pointer_widget = self.parent.winfo_containing(pointer_x, pointer_y)

        if (
            pointer_widget is not None
            and pointer_widget.winfo_toplevel() == popup
        ):
            self.restore_booking_calendar_focus()
        else:
            popup.withdraw()
            self.booking_date.state(["!pressed"])

    def restore_booking_calendar_focus(self):

        if self.booking_date._top_cal.winfo_viewable():
            self.booking_date._calendar.focus_force()

    # ==================================================
    # CALCULATE BOOKING COST
    # ==================================================

    def calculate_booking_cost(self, _event=None):

        room_type = self.booking_room_type_var.get()
        room_number = self.available_room_by_type.get(room_type)

        try:
            nights = int(self.nights_var.get())

            if nights < 1:
                raise ValueError

        except ValueError:

            self.booking_cost_var.set(
                "Estimated Cost: Please enter valid nights"
            )
            return

        if room_number is None:

            self.booking_cost_var.set(
                "Estimated Cost: RM 0.00"
            )
            return

        room = self.app.find_room(room_number)

        if room and room["status"] == "Available":

            total = room["nightly_rate"] * nights

            self.booking_cost_var.set(
                f"Estimated Cost: RM {total:.2f}"
            )
        else:
            self.booking_cost_var.set(
                "Estimated Cost: RM 0.00"
            )

    # ==================================================
    # CREATE BOOKING
    # ==================================================

    def create_booking(self):

        guest = self.guest_name_var.get().strip()
        room_type = self.booking_room_type_var.get()
        room_number = self.available_room_by_type.get(room_type)

        if not guest or room_number is None:

            messagebox.showwarning(
                "Missing Information",
                "Enter guest name and select a room type."
            )
            return

        # Validate number of nights
        try:
            nights = int(self.nights_var.get())

            if nights < 1:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Nights",
                "Number of nights must be a whole number above 0."
            )
            return

        # Validate selected check-in date
        selected_date = self.booking_date.get_date()
        if selected_date < date.today():
            messagebox.showwarning(
                "Invalid Booking Date",
                "Booking date must be today or a future date."
            )
            return

        check_in_date = selected_date.strftime("%Y-%m-%d")

        # Check room availability
        room = self.app.find_room(room_number)

        if not room or room["status"] != "Available":

            messagebox.showerror(
                "Room Unavailable",
                "Please select another available room."
            )

            self.app.refresh_all()
            return

        # Calculate total cost
        total = room["nightly_rate"] * nights

        # Generate a unique six-digit Booking ID
        existing_booking_ids = {
            str(booking["booking_id"])
            for booking in self.app.conn.data["bookings"]
        }

        while True:
            booking_id = random.randint(100000, 999999)
            if str(booking_id) not in existing_booking_ids:
                break

        new_booking = {
            "booking_id": booking_id,
            "guest_name": guest,
            "room_number": room_number,
            "room_type": room["room_type"],
            "nights": nights,
            "total_cost": total,
            "status": "Reserved",
            "scheduled_check_in_date": check_in_date
        }

        self.app.conn.data["bookings"].append(new_booking)

        room["status"] = "Reserved"

        self.app.conn.commit()

        messagebox.showinfo(
            "Booking Successful",
            f"Booking created successfully!\n"
            f"Booking ID: {booking_id}\n"
            f"Check-in Date: {check_in_date}\n"
            f"Estimated Cost: RM {total:.2f}"
        )

        # Clear form
        self.guest_name_var.set("")
        self.booking_room_type_var.set("")
        self.nights_var.set("1")

        self.app.refresh_all()

    # ==================================================
    # REFRESH BOOKING ROOM OPTIONS
    # ==================================================

    def refresh_booking_room_options(self):

        available_rooms = sorted(
            (
                room for room in self.app.conn.data["rooms"]
                if room["status"] == "Available"
            ),
            key=lambda room: str(room["room_number"])
        )

        self.available_room_by_type = {}

        for room in available_rooms:
            self.available_room_by_type.setdefault(
                room["room_type"],
                room["room_number"]
            )

        available_room_types = list(self.available_room_by_type)
        self.booking_room_box["values"] = available_room_types

        if self.booking_room_type_var.get() not in available_room_types:

            self.booking_room_type_var.set("")

        self.calculate_booking_cost()

    # ==================================================
    # REFRESH BOOKING TABLE
    # ==================================================

    def refresh_booking_tree(self):

        for item in self.booking_tree.get_children():

            self.booking_tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking.get("scheduled_check_in_date", ""),
            reverse=True
        )

        for booking in bookings:
            room = self.app.find_room(booking["room_number"])
            room_type = booking.get("room_type")

            if room_type is None and room:
                room_type = room["room_type"]

            self.booking_tree.insert(
                "",
                "end",
                values=(
                    booking.get("scheduled_check_in_date", ""),
                    booking["booking_id"],
                    booking["guest_name"],
                    booking["room_number"],
                    room_type or "",
                    booking["nights"],
                    f'{float(booking["total_cost"]):.2f}',
                    booking["status"]
                )
            )
