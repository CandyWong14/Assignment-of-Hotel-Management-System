import random
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from tkcalendar import DateEntry

from config import (
    BG_COLOR,
    FONT,
    configure_status_tags,
    status_tags
)
from payment import BookingPayment
from search_placeholder import SearchPlaceholder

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
            text="Available Room Type (per night)"
        ).grid(
            row=0, column=1,
            sticky="w", padx=5, pady=5
        )

        self.booking_room_box = ttk.Combobox(
            form,
            textvariable=self.booking_room_type_var,
            state="readonly",
            width=24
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

        booking_buttons = ttk.Frame(form)
        booking_buttons.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
            padx=5,
            pady=5
        )

        ttk.Button(
            booking_buttons,
            text="Create Booking",
            style="Accent.TButton",
            command=self.create_booking
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            booking_buttons,
            text="Update Selected Booking",
            command=self.update_booking
        ).pack(side="left")

        # -------------------- BOOKING RECORDS --------------------

        records_header = ttk.Frame(self.parent)
        records_header.pack(fill="x", pady=(20, 10))

        ttk.Label(
            records_header,
            text="Booking Records",
            style="PageTitle.TLabel"
        ).pack(side="left")

        self.booking_search_var = tk.StringVar()

        self.booking_search_button = ttk.Button(
            records_header,
            text="🔍 Search",
            style="SearchIcon.TButton",
            command=self.toggle_booking_search
        )
        self.booking_search_button.pack(side="right", padx=(8, 0))

        self.booking_search_entry = ttk.Entry(
            records_header,
            textvariable=self.booking_search_var,
            width=18
        )
        self.booking_search_placeholder = SearchPlaceholder(
            self.booking_search_entry,
            self.booking_search_var,
            "Try: Ali, B001, 101, Suite"
        )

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
                "payment",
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
                "Payment",
                "Status"
            ),
            (110, 90, 150, 80, 100, 70, 115, 110, 100)
        )
        configure_status_tags(self.booking_tree)

        self.booking_search_var.trace_add(
            "write",
            lambda *_: self.refresh_booking_tree()
        )

    def toggle_booking_search(self):

        if self.booking_search_entry.winfo_manager():
            self.booking_search_placeholder.clear()
            self.booking_search_var.set("")
            self.booking_search_entry.pack_forget()
            self.booking_search_button.configure(text="🔍 Search")
            return

        self.booking_search_entry.pack(
            side="right",
            padx=(0, 8)
        )
        self.booking_search_button.configure(text="×")
        self.booking_search_placeholder.show()
        self.booking_search_entry.focus_set()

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
            "scheduled_check_in_date": check_in_date,
            "payment_status": "Payment Pending",
            "amount_paid": 0.0,
            "balance_due": round(total, 2),
            "payment_method": "QR Code",
            "payments": []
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
    # UPDATE BOOKING
    # ==================================================

    def update_booking(self):

        existing_window = getattr(self, "_update_window", None)
        if existing_window is not None and existing_window.winfo_exists():
            existing_window.deiconify()
            existing_window.lift()
            existing_window.focus_force()
            return

        selected = self.booking_tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking to update."
            )
            return

        booking_id = int(self.booking_tree.set(selected[0], "id"))
        booking = self.app.find_booking(booking_id)

        if not booking:
            messagebox.showerror(
                "Booking Not Found",
                "The selected booking could not be found."
            )
            self.app.refresh_all()
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Booking Cannot Be Updated",
                "Only reserved bookings can be updated."
            )
            return

        current_room = self.app.find_room(booking["room_number"])
        if not current_room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        scheduled_date = booking.get(
            "scheduled_check_in_date",
            date.today().isoformat()
        )
        try:
            current_date = date.fromisoformat(scheduled_date)
        except (TypeError, ValueError):
            messagebox.showerror(
                "Invalid Booking Date",
                "This booking has an invalid check-in date and cannot be updated."
            )
            return

        available_rooms = [
            room for room in self.app.conn.data["rooms"]
            if room["status"] == "Available"
            or room["room_number"] == booking["room_number"]
        ]
        available_rooms.sort(key=lambda room: str(room["room_number"]))

        room_by_label = {
            f'{room["room_number"]} ({room["room_type"]})': room
            for room in available_rooms
        }
        room_labels = list(room_by_label)
        current_room_label = next(
            (
                label for label, room in room_by_label.items()
                if room is current_room
            ),
            ""
        )

        update_window = tk.Toplevel(self.parent)
        self._update_window = update_window
        update_window.withdraw()
        update_window.configure(bg=BG_COLOR)
        self.app.set_window_icon(update_window)
        update_window.title("Update Booking")
        update_window.geometry("460x390")
        update_window.resizable(False, False)

        ttk.Label(
            update_window,
            text="Update Booking Information",
            style="PageTitle.TLabel"
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ttk.Label(
            update_window,
            text="Modify the guest, room and reservation details.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", padx=25, pady=(0, 20))

        form = ttk.Frame(update_window)
        form.pack(fill="x", padx=25)

        booking_id_var = tk.StringVar(
            master=update_window,
            value=str(booking["booking_id"])
        )
        ttk.Label(form, text="Booking ID").grid(
            row=0, column=0, sticky="w", pady=8
        )
        ttk.Entry(
            form,
            state="readonly",
            width=30,
            textvariable=booking_id_var,
            style="NightlyRate.TEntry"
        ).grid(row=0, column=1, padx=10, sticky="w")

        ttk.Label(form, text="Guest Name").grid(
            row=1, column=0, sticky="w", pady=8
        )
        guest_var = tk.StringVar(
            master=update_window,
            value=booking["guest_name"]
        )
        ttk.Entry(
            form,
            textvariable=guest_var,
            width=30
        ).grid(row=1, column=1, padx=10, sticky="w")

        ttk.Label(form, text="Room").grid(
            row=2, column=0, sticky="w", pady=8
        )
        room_var = tk.StringVar(
            master=update_window,
            value=current_room_label
        )
        room_box = ttk.Combobox(
            form,
            textvariable=room_var,
            values=room_labels,
            state="readonly",
            style="RoomType.TCombobox",
            width=28
        )
        room_box.grid(row=2, column=1, padx=10, sticky="w")

        ttk.Label(form, text="Number of Nights").grid(
            row=3, column=0, sticky="w", pady=8
        )
        nights_var = tk.StringVar(
            master=update_window,
            value=str(booking["nights"])
        )
        ttk.Entry(
            form,
            textvariable=nights_var,
            width=30
        ).grid(row=3, column=1, padx=10, sticky="w")

        ttk.Label(form, text="Booking Date").grid(
            row=4, column=0, sticky="w", pady=8
        )
        booking_date = DateEntry(
            form,
            width=28,
            date_pattern="yyyy-mm-dd",
            background="#252525",
            foreground="white",
            borderwidth=2,
            mindate=date.today(),
            firstweekday="sunday",
            showweeknumbers=False
        )
        booking_date.set_date(current_date)
        booking_date.grid(row=4, column=1, padx=10, sticky="w")

        def save_changes():

            guest = guest_var.get().strip()
            selected_room = room_by_label.get(room_var.get())

            if not guest or selected_room is None:
                messagebox.showwarning(
                    "Missing Information",
                    "Enter a guest name and select an available room.",
                    parent=update_window
                )
                return

            try:
                nights = int(nights_var.get())
                if nights < 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid Nights",
                    "Number of nights must be a whole number above 0.",
                    parent=update_window
                )
                return

            selected_date = booking_date.get_date()
            if selected_date < date.today():
                messagebox.showwarning(
                    "Invalid Booking Date",
                    "Booking date must be today or a future date.",
                    parent=update_window
                )
                return

            room_number = selected_room["room_number"]
            if room_number == booking["room_number"]:
                if selected_room["status"] != "Reserved":
                    messagebox.showerror(
                        "Room Unavailable",
                        "The room associated with this booking is no longer reserved.",
                        parent=update_window
                    )
                    return
            elif selected_room["status"] != "Available":
                messagebox.showerror(
                    "Room Unavailable",
                    "Please select another available room.",
                    parent=update_window
                )
                return

            updated_total = selected_room["nightly_rate"] * nights
            if (
                BookingPayment.get_payment_summary(booking)["payment_status"]
                == "Paid"
                and round(float(updated_total), 2)
                != round(float(booking["total_cost"]), 2)
            ):
                messagebox.showwarning(
                    "Price Change Not Allowed",
                    (
                        "A paid booking can only be updated if its total "
                        f"remains RM {float(booking['total_cost']):.2f}."
                    ),
                    parent=update_window
                )
                return

            if room_number != booking["room_number"]:
                if current_room["status"] == "Reserved":
                    current_room["status"] = "Available"
                selected_room["status"] = "Reserved"

            booking["guest_name"] = guest
            booking["room_number"] = room_number
            booking["room_type"] = selected_room["room_type"]
            booking["nights"] = nights
            booking["total_cost"] = updated_total
            amount_paid = round(float(booking.get("amount_paid", 0)), 2)
            balance_due = max(0, round(updated_total - amount_paid, 2))
            booking["balance_due"] = balance_due
            booking["payment_status"] = (
                "Paid"
                if balance_due == 0
                else "Payment Pending"
            )
            booking["scheduled_check_in_date"] = selected_date.isoformat()

            self.app.conn.commit()
            update_window.destroy()
            self.app.refresh_all()

            messagebox.showinfo(
                "Success",
                f"Booking {booking_id_var.get()} updated successfully."
            )

        button_frame = ttk.Frame(update_window)
        button_frame.pack(fill="x", padx=25, pady=25)

        ttk.Button(
            button_frame,
            text="Save Changes",
            style="Accent.TButton",
            command=save_changes
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Cancel",
            command=update_window.destroy
        ).pack(side="left")

        update_window.transient(self.parent)
        update_window.update_idletasks()
        update_window.deiconify()
        update_window.lift()
        update_window.grab_set()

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
            room_type_label = (
                f'{room["room_type"]} - '
                f'RM {float(room["nightly_rate"]):.2f}'
            )
            self.available_room_by_type.setdefault(
                room_type_label,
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
        search_text = self.booking_search_placeholder.filter_value()

        for booking in bookings:
            room = self.app.find_room(booking["room_number"])
            room_type = booking.get("room_type")

            if room_type is None and room:
                room_type = room["room_type"]

            values = (
                booking.get("scheduled_check_in_date", ""),
                booking["booking_id"],
                booking["guest_name"],
                booking["room_number"],
                room_type or "",
                booking["nights"],
                f'{float(booking["total_cost"]):.2f}',
                BookingPayment.get_payment_summary(booking)["payment_status"],
                booking["status"]
            )

            if search_text and not any(
                search_text in str(value).casefold()
                for value in values
            ):
                continue

            self.booking_tree.insert(
                "",
                "end",
                values=values,
                tags=status_tags(booking["status"])
            )