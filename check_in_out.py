import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from config import (
    FONT,
    configure_status_tags,
    status_tags
)
from payment import BookingPayment
from search_placeholder import SearchPlaceholder


class CheckInOut:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.build_check_in_out_tab()

    # -------------------- BUILD PAGE --------------------

    def build_check_in_out_tab(self):

        ttk.Label(
            self.parent,
            text="Check-in & Check-out",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Manage guest arrivals, departures and reservations.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # Current Date and Time
        clock_frame = ttk.Frame(self.parent)
        clock_frame.pack(fill="x", pady=(0, 12))

        self.current_date_var = tk.StringVar()
        self.current_time_var = tk.StringVar()

        ttk.Label(
            clock_frame,
            textvariable=self.current_date_var,
            font=(FONT, 12, "bold")
        ).pack(side="left")

        ttk.Label(
            clock_frame,
            textvariable=self.current_time_var,
            font=(FONT, 12, "bold")
        ).pack(side="right")

        self.update_current_time()

        self.booking_notebook = ttk.Notebook(self.parent)
        self.booking_notebook.pack(fill="both", expand=True)

        self.records_page = ttk.Frame(self.booking_notebook)
        self.history_page = ttk.Frame(self.booking_notebook)

        self.booking_notebook.add(
            self.records_page,
            text="Booking Records"
        )
        self.booking_notebook.add(
            self.history_page,
            text="Booking History"
        )

        booking_columns = (
            "booking_date",
            "id",
            "guest",
            "room",
            "room_type",
            "nights",
            "cost",
            "payment_status",
            "check_in",
            "check_out",
            "status"
        )
        booking_headings = (
            "Booking Date",
            "Booking ID",
            "Guest Name",
            "Room Number",
            "Room Type",
            "Nights",
            "Total Cost (RM)",
            "Payment Status",
            "Check-in",
            "Check-out",
            "Status"
        )
        booking_widths = (
            100, 75, 140, 65, 100, 60, 110, 125, 145, 145, 85
        )

        self.check_search_var = tk.StringVar()
        self.history_search_var = tk.StringVar()

        (
            self.check_search_button,
            self.check_search_entry,
            self.check_search_placeholder
        ) = (
            self.create_search_controls(
                self.records_page,
                self.check_search_var,
                "Try: Ali, B001, 101, Reserved, Payment Pending"
            )
        )
        (
            self.history_search_button,
            self.history_search_entry,
            self.history_search_placeholder
        ) = (
            self.create_search_controls(
                self.history_page,
                self.history_search_var,
                "Try: Ali, B001, 101, Completed, Paid"
            )
        )

        self.check_tree = self.app.create_tree(
            self.records_page,
            booking_columns,
            booking_headings,
            booking_widths
        )

        self.history_tree = self.app.create_tree(
            self.history_page,
            booking_columns,
            booking_headings,
            booking_widths
        )
        configure_status_tags(self.check_tree)
        configure_status_tags(self.history_tree)

        history_button_frame = ttk.Frame(self.history_page)
        history_button_frame.pack(fill="x", pady=15)

        ttk.Button(
            history_button_frame,
            text="Export PDF",
            style="Accent.TButton",
            command=self.export_booking_history_pdf
        ).pack(side="right")

        # Action Buttons

        button_frame = ttk.Frame(self.records_page)

        button_frame.pack(
            fill="x",
            pady=15
        )

        ttk.Button(
            button_frame,
            text="Check-in",
            style="Accent.TButton",
            command=self.check_in
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Check-out",
            style="Accent.TButton",
            command=self.check_out
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Cancel Reservation",
            command=self.cancel_reservation
        ).pack(side="left")

        # Date Information

    def create_search_controls(self, parent, search_var, hint_text):

        search_frame = ttk.Frame(parent)
        search_frame.pack(fill="x", pady=(5, 0))

        search_button = ttk.Button(
            search_frame,
            text="🔍 Search",
            style="SearchIcon.TButton"
        )
        search_button.pack(side="right", padx=(8, 0))

        search_entry = ttk.Entry(
            search_frame,
            textvariable=search_var,
            width=18
        )
        placeholder = SearchPlaceholder(
            search_entry,
            search_var,
            hint_text
        )

        search_button.configure(
            command=lambda: self.toggle_table_search(
                search_var,
                search_entry,
                search_button,
                placeholder
            )
        )
        search_var.trace_add(
            "write",
            lambda *_: self.refresh_check_tree()
        )

        return search_button, search_entry, placeholder

    def toggle_table_search(
        self,
        search_var,
        search_entry,
        search_button,
        placeholder
    ):

        if search_entry.winfo_manager():
            placeholder.clear()
            search_var.set("")
            search_entry.pack_forget()
            search_button.configure(text="🔍 Search")
            return

        search_entry.pack(
            side="right",
            padx=(0, 8)
        )
        search_button.configure(text="×")
        placeholder.show()
        search_entry.focus_set()

    def update_current_time(self):

        now = datetime.now()
        self.current_date_var.set(
            now.strftime("Current Date: %d/%m/%Y")
        )
        self.current_time_var.set(
            now.strftime("Time: %H:%M:%S")
        )
        self.parent.after(1000, self.update_current_time)

    # -------------------- GET SELECTED BOOKING --------------------

    def get_selected_booking(self):

        selected = self.check_tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking record first."
            )
            return None

        booking_id = int(self.check_tree.set(selected[0], "id"))

        return self.app.find_booking(booking_id)

    # -------------------- CHECK-IN --------------------

    def check_in(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Booking",
                "Only reserved bookings can check in."
            )
            return

        payment_summary = BookingPayment.get_payment_summary(booking)
        if payment_summary["payment_status"] != "Paid":
            messagebox.showwarning(
                "Payment Required",
                "Full payment must be received before check-in."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        if room["status"] != "Reserved":
            messagebox.showerror(
                "Room Unavailable",
                "This room is not available for check-in."
            )
            return

        now = datetime.now()
        today = now.strftime("%d/%m/%Y")
        current_time = now.strftime("%H:%M:%S")

        booking["status"] = "Checked In"
        booking["check_in_date"] = today
        booking["check_in_time"] = current_time

        room["status"] = "Occupied"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-in Successful",
            f'{booking["guest_name"]} has checked in successfully.\n'
            f"Check-in Date: {today} {current_time}"
        )

        self.app.refresh_all()

    # -------------------- CHECK-OUT --------------------

    def check_out(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Checked In":
            messagebox.showwarning(
                "Invalid Booking",
                "Only checked-in guests can check out."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        now = datetime.now()
        today = now.strftime("%d/%m/%Y")
        current_time = now.strftime("%H:%M:%S")

        booking["status"] = "Completed"
        booking["check_out_date"] = today
        booking["check_out_time"] = current_time

        room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-out Successful",
            f'{booking["guest_name"]} has checked out successfully.\n'
            f"Check-out Date: {today} {current_time}"
        )

        self.app.refresh_all()

    # -------------------- CANCEL RESERVATION --------------------

    def cancel_reservation(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Action",
                "Only reserved bookings can be cancelled."
            )
            return

        confirm = messagebox.askyesno(
            "Cancel Reservation",
            "Are you sure you want to cancel this reservation?"
        )

        if not confirm:
            return

        final_confirm = messagebox.askyesno(
            "Final Confirmation",
            f"Cancel reservation {booking['booking_id']} for "
            f"{booking['guest_name']} in room {booking['room_number']}?"
        )

        if not final_confirm:
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        payment_summary = BookingPayment.get_payment_summary(booking)
        booking["status"] = "Cancelled"

        if payment_summary["payment_status"] == "Paid":
            booking["return_status"] = "Pending"
            booking["return_amount"] = payment_summary["amount_paid"]
            booking["return_requested_date"] = (
                datetime.now().date().isoformat()
            )

        if room and room["status"] == "Reserved":
            room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Reservation Cancelled",
            (
                "The reservation has been cancelled successfully. "
                "The payment return is pending staff confirmation."
                if payment_summary["payment_status"] == "Paid"
                else "The reservation has been cancelled successfully."
            )
        )

        self.app.refresh_all()

    # -------------------- REFRESH TABLE --------------------

    def refresh_check_tree(self):

        for tree in (self.check_tree, self.history_tree):
            for item in tree.get_children():
                tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: (
                booking.get("scheduled_check_in_date", ""),
                booking["booking_id"]
            ),
            reverse=True
        )

        for booking in bookings:

            status = booking["status"]

            if status in ("Reserved", "Checked In"):
                target_tree = self.check_tree
            elif status in ("Cancelled", "Completed"):
                target_tree = self.history_tree
            else:
                continue

            check_in_datetime = "-"
            if booking.get("check_in_date") and booking.get("check_in_time"):
                check_in_datetime = (
                    f'{booking["check_in_date"]} {booking["check_in_time"]}'
                )

            check_out_datetime = "-"
            if booking.get("check_out_date") and booking.get("check_out_time"):
                check_out_datetime = (
                    f'{booking["check_out_date"]} {booking["check_out_time"]}'
                )

            room = self.app.find_room(booking["room_number"])
            room_type = booking.get("room_type")
            if room_type is None and room:
                room_type = room["room_type"]

            payment_status = BookingPayment.get_payment_summary(
                booking
            )["payment_status"]
            values = (
                booking.get("scheduled_check_in_date", ""),
                booking["booking_id"],
                booking["guest_name"],
                booking["room_number"],
                room_type or "",
                booking["nights"],
                f'{booking["total_cost"]:.2f}',
                payment_status,
                check_in_datetime,
                check_out_datetime,
                booking["status"]
            )

            search_placeholder = (
                self.check_search_placeholder
                if target_tree is self.check_tree
                else self.history_search_placeholder
            )
            search_text = search_placeholder.filter_value()

            if search_text and not any(
                search_text in str(value).casefold()
                for value in values
            ):
                continue

            target_tree.insert(
                "",
                "end",
                values=values,
                tags=status_tags(booking["status"])
            )

    def export_booking_history_pdf(self):

        rows = [
            self.history_tree.item(item, "values")
            for item in self.history_tree.get_children()
        ]

        if not rows:
            messagebox.showwarning(
                "No Booking History",
                "There are no booking history records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile="Luxe_Hotel_Booking_History.pdf",
            title="Save Booking History"
        )

        if not file_path:
            return

        try:
            doc = SimpleDocTemplate(
                file_path,
                pagesize=landscape(A4),
                rightMargin=1.4 * cm,
                leftMargin=1.4 * cm,
                topMargin=1.2 * cm,
                bottomMargin=1.2 * cm
            )

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "BookingHistoryTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=18,
                textColor=colors.HexColor("#B49A78"),
                alignment=TA_CENTER,
                spaceAfter=8
            )
            subtitle_style = ParagraphStyle(
                "BookingHistorySubtitle",
                parent=styles["Normal"],
                alignment=TA_CENTER,
                fontSize=11,
                textColor=colors.grey,
                spaceAfter=8
            )
            cell_style = ParagraphStyle(
                "BookingHistoryCell",
                parent=styles["BodyText"],
                fontName="Helvetica",
                fontSize=6.5,
                leading=8
            )
            header_style = ParagraphStyle(
                "BookingHistoryHeader",
                parent=cell_style,
                fontName="Helvetica-Bold",
                textColor=colors.white
            )

            columns = self.history_tree["columns"]
            headers = [
                self.history_tree.heading(column, "text")
                for column in columns
            ]
            table_data = [[
                Paragraph(escape(str(value)), header_style)
                for value in headers
            ]]
            table_data.extend([
                [
                    Paragraph(escape(str(value)), cell_style)
                    for value in row
                ]
                for row in rows
            ])

            table = Table(
                table_data,
                colWidths=[
                    2.2 * cm,
                    1.4 * cm,
                    3.1 * cm,
                    1.6 * cm,
                    2.2 * cm,
                    1.1 * cm,
                    2.1 * cm,
                    3.8 * cm,
                    3.8 * cm,
                    1.5 * cm
                ],
                repeatRows=1
            )
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#252525")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D8D1C5")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F5EF")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
            ]))

            generated_at = datetime.now().strftime("%d %B %Y, %I:%M %p")
            story = [
                Paragraph("LUXE HOTEL", title_style),
                Paragraph("BOOKING HISTORY REPORT", subtitle_style),
                Paragraph(
                    f"Generated on: {escape(generated_at)}",
                    styles["Normal"]
                ),
                Spacer(1, 12),
                table
            ]
            doc.build(story)

            messagebox.showinfo(
                "Export Successful",
                "Booking history has been exported successfully."
            )
        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Unable to export booking history PDF:\n{error}"
            )