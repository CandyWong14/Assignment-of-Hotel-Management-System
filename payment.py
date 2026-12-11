import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from config import BG_COLOR, FONT, MUTED_COLOR, PAYMENT_QR_PATH


class BookingPayment:

    def __init__(self, parent, app, booking_page):
        self.parent = parent
        self.app = app
        self.booking_page = booking_page
        self._payment_window = None

    @staticmethod
    def get_payment_summary(booking):

        total = round(float(booking.get("total_cost", 0)), 2)
        amount_paid = round(float(booking.get("amount_paid", 0)), 2)
        deposit_due = round(
            float(booking.get("deposit_due", round(total * 0.20, 2))),
            2
        )
        balance_due = max(0, round(total - amount_paid, 2))
        payment_status = booking.get("payment_status")

        if not payment_status:
            if balance_due == 0:
                payment_status = "Paid"
            elif amount_paid > 0:
                payment_status = "Partially Paid"
            else:
                payment_status = "Deposit Pending"

        return {
            "total": total,
            "deposit_due": deposit_due,
            "amount_paid": amount_paid,
            "balance_due": balance_due,
            "payment_status": payment_status
        }

    def open_payment_dialog(self):

        selected = self.booking_page.booking_tree.selection()
        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking to view its payment."
            )
            return

        booking_id = int(
            self.booking_page.booking_tree.set(selected[0], "id")
        )
        booking = self.app.find_booking(booking_id)
        if not booking:
            messagebox.showerror(
                "Booking Not Found",
                "The selected booking could not be found."
            )
            self.app.refresh_all()
            return

        self.show_payment_dialog(booking)

    def show_payment_dialog(self, booking):

        if (
            self._payment_window is not None
            and self._payment_window.winfo_exists()
        ):
            self._payment_window.deiconify()
            self._payment_window.lift()
            self._payment_window.focus_force()
            return

        if booking.get("status") == "Cancelled":
            messagebox.showwarning(
                "Cancelled Booking",
                "Payment cannot be collected for a cancelled booking."
            )
            return

        payment_window = tk.Toplevel(self.parent)
        self._payment_window = payment_window
        payment_window.withdraw()
        payment_window.configure(bg=BG_COLOR)
        self.app.set_window_icon(payment_window)
        payment_window.title("Booking Payment")
        payment_window.geometry("500x760")
        payment_window.resizable(False, False)

        ttk.Label(
            payment_window,
            text="Booking Payment",
            style="PageTitle.TLabel"
        ).pack(anchor="w", padx=24, pady=(20, 4))

        ttk.Label(
            payment_window,
            text=(
                f"Booking ID: {booking['booking_id']}    "
                f"Guest: {booking['guest_name']}"
            ),
            style="Subtitle.TLabel"
        ).pack(anchor="w", padx=24, pady=(0, 12))

        payment_summary_var = tk.StringVar(master=payment_window)
        ttk.Label(
            payment_window,
            textvariable=payment_summary_var,
            justify="left"
        ).pack(anchor="w", padx=24, pady=(0, 12))

        ttk.Label(
            payment_window,
            text="Scan this QR code to pay:",
            font=(FONT, 10, "bold")
        ).pack(pady=(0, 6))

        qr_display = tk.Label(
            payment_window,
            text=(
                "QR code image will appear here.\n"
                "Add your PNG as payment_qr.png"
            ),
            width=34,
            height=12,
            bg="#FFFFFF",
            fg=MUTED_COLOR,
            relief="solid",
            borderwidth=1,
            justify="center"
        )
        qr_display.pack(padx=24, pady=(0, 12))

        if os.path.isfile(PAYMENT_QR_PATH):
            try:
                qr_image = tk.PhotoImage(file=PAYMENT_QR_PATH)
            except tk.TclError as error:
                messagebox.showerror(
                    "QR Image Error",
                    f"Unable to load payment QR image:\n{error}",
                    parent=payment_window
                )
            else:
                scale = max(
                    1,
                    (max(qr_image.width(), qr_image.height()) + 399) // 400
                )
                if scale > 1:
                    qr_image = qr_image.subsample(scale, scale)
                qr_display.configure(
                    image=qr_image,
                    text="",
                    width=0,
                    height=0
                )
                payment_window.qr_image = qr_image

        ttk.Label(
            payment_window,
            text="Payments are recorded after staff confirmation.",
            foreground=MUTED_COLOR
        ).pack(pady=(0, 10))

        def refresh_payment_summary():

            summary = self.get_payment_summary(booking)
            payment_summary_var.set(
                f"Payment Status: {summary['payment_status']}\n"
                f"Total Cost: RM {summary['total']:.2f}\n"
                f"Deposit Required (20%): RM {summary['deposit_due']:.2f}\n"
                f"Amount Paid: RM {summary['amount_paid']:.2f}\n"
                f"Balance Due: RM {summary['balance_due']:.2f}"
            )

            if summary["payment_status"] == "Deposit Pending":
                payment_button.configure(
                    text="Confirm Deposit Received",
                    state="normal"
                )
            elif summary["payment_status"] == "Partially Paid":
                payment_button.configure(
                    text="Confirm Balance Received",
                    state="normal"
                )
            else:
                payment_button.configure(
                    text="Fully Paid",
                    state="disabled"
                )

        def confirm_next_payment():

            summary = self.get_payment_summary(booking)
            if summary["payment_status"] == "Deposit Pending":
                payment_type = "Deposit"
                payment_amount = min(
                    summary["deposit_due"],
                    summary["balance_due"]
                )
            elif summary["payment_status"] == "Partially Paid":
                payment_type = "Remaining balance"
                payment_amount = summary["balance_due"]
            else:
                return

            confirmed = messagebox.askyesno(
                "Confirm Payment",
                f"Confirm receipt of {payment_type.lower()} "
                f"RM {payment_amount:.2f}?",
                parent=payment_window
            )
            if not confirmed:
                return

            amount_paid = min(
                summary["total"],
                round(summary["amount_paid"] + payment_amount, 2)
            )
            balance_due = round(summary["total"] - amount_paid, 2)
            booking["deposit_due"] = summary["deposit_due"]
            booking["amount_paid"] = amount_paid
            booking["balance_due"] = balance_due
            booking["payment_status"] = (
                "Paid" if balance_due == 0 else "Partially Paid"
            )
            booking["payment_method"] = "QR Code"
            booking.setdefault("payments", []).append({
                "type": payment_type,
                "amount": payment_amount,
                "date": date.today().isoformat(),
                "method": "QR Code"
            })

            self.app.conn.commit()
            self.app.refresh_all()
            refresh_payment_summary()

        payment_button = ttk.Button(
            payment_window,
            text="Confirm Deposit Received",
            style="Accent.TButton",
            command=confirm_next_payment
        )
        payment_button.pack(pady=(0, 8))
        refresh_payment_summary()

        ttk.Button(
            payment_window,
            text="Close",
            command=payment_window.destroy
        ).pack()

        payment_window.transient(self.parent)
        payment_window.update_idletasks()
        payment_window.deiconify()
        payment_window.lift()
        payment_window.grab_set()


class PaymentPage:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.payment_manager = BookingPayment(parent, app, None)

        ttk.Label(
            self.parent,
            text="Payment Management",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Review booking payments and confirm deposits or balances.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        self.payment_tree = self.app.create_tree(
            self.parent,
            (
                "id",
                "guest",
                "room",
                "total",
                "paid",
                "balance",
                "payment_status",
                "booking_status"
            ),
            (
                "Booking ID",
                "Guest Name",
                "Room Number",
                "Total Cost (RM)",
                "Amount Paid (RM)",
                "Balance Due (RM)",
                "Payment Status",
                "Booking Status"
            ),
            (90, 150, 100, 125, 125, 125, 140, 115)
        )
        actions = ttk.Frame(self.parent)
        actions.pack(fill="x", pady=(8, 0))

        ttk.Button(
            actions,
            text="Open Payment / QR",
            style="Accent.TButton",
            command=self.open_selected_payment
        ).pack(side="left")

    def refresh_payment_tree(self):

        for item in self.payment_tree.get_children():
            self.payment_tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking.get("scheduled_check_in_date", ""),
            reverse=True
        )

        for booking in bookings:
            summary = self.payment_manager.get_payment_summary(booking)
            self.payment_tree.insert(
                "",
                "end",
                iid=str(booking["booking_id"]),
                values=(
                    booking["booking_id"],
                    booking.get("guest_name", ""),
                    booking.get("room_number", ""),
                    f'{summary["total"]:.2f}',
                    f'{summary["amount_paid"]:.2f}',
                    f'{summary["balance_due"]:.2f}',
                    summary["payment_status"],
                    booking.get("status", "")
                )
            )

    def open_selected_payment(self):

        selected = self.payment_tree.selection()
        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking to view its payment."
            )
            return

        booking_id = int(selected[0])
        booking = self.app.find_booking(booking_id)
        if not booking:
            messagebox.showerror(
                "Booking Not Found",
                "The selected booking could not be found."
            )
            self.refresh_payment_tree()
            return

        self.payment_manager.show_payment_dialog(booking)
