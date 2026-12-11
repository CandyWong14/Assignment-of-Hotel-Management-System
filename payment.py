import os
import tkinter as tk
import tkinter.font as tkfont
from datetime import date
from tkinter import filedialog, messagebox, ttk
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from config import (
    BG_COLOR,
    CARD_COLOR,
    FONT,
    MUTED_COLOR,
    PAYMENT_QR_PATH,
    TEXT_COLOR,
    configure_status_tags,
    status_tags
)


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
        balance_due = max(0, round(total - amount_paid, 2))
        if balance_due == 0:
            payment_status = "Paid"
        else:
            payment_status = "Payment Pending"

        return {
            "total": total,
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

        payment_summary_label = tk.Label(
            payment_window,
            justify="left",
            font=(FONT, 10),
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            padx=12,
            pady=8,
            relief="solid",
            borderwidth=1
        )
        payment_summary_label.pack(
            anchor="w",
            fill="x",
            padx=24,
            pady=(0, 12)
        )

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
            payment_summary_label.configure(
                text=(
                    f"Payment Status: {summary['payment_status']}\n"
                    f"Amount Paid: RM {summary['balance_due']:.2f}"
                )
            )

            if summary["payment_status"] == "Payment Pending":
                payment_button.configure(
                    text="Confirm Payment Received",
                    state="normal"
                )
            else:
                payment_button.configure(
                    text="Payment Complete",
                    state="disabled"
                )

        def confirm_next_payment():

            summary = self.get_payment_summary(booking)
            if summary["payment_status"] == "Payment Pending":
                payment_type = "Room charges"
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
            booking["amount_paid"] = amount_paid
            booking["balance_due"] = balance_due
            booking["payment_status"] = (
                "Paid" if balance_due == 0 else "Payment Pending"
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
            messagebox.showinfo(
                "Payment Successful",
                f"Payment for booking {booking['booking_id']} "
                "was received successfully.",
                parent=payment_window
            )
            self._payment_window = None
            payment_window.destroy()
            self.app.payment_page.open_receipt_for_booking(booking)

        payment_actions = ttk.Frame(payment_window)
        payment_actions.pack(pady=(0, 8))
        payment_button = ttk.Button(
            payment_actions,
            text="Confirm Payment Received",
            style="Accent.TButton",
            command=confirm_next_payment
        )
        payment_button.pack(side="left", padx=(0, 8))

        refresh_payment_summary()

        def cancel_payment_window():
            confirmed = messagebox.askyesno(
                "Confirm Cancel Payment",
                "Are you sure you want to cancel this payment?",
                parent=payment_window
            )
            if confirmed:
                self._payment_window = None
                payment_window.destroy()

        ttk.Button(
            payment_window,
            text="Cancel",
            command=cancel_payment_window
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
        self.receipt_link_font = tkfont.nametofont(
            "TkDefaultFont"
        ).copy()
        self.receipt_link_font.configure(underline=False)
        self.payment_manager = BookingPayment(parent, app, None)

        ttk.Label(
            self.parent,
            text="Payment Management",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Review booking balances and confirm received payments.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        self.payment_notebook = ttk.Notebook(self.parent)
        self.payment_notebook.pack(fill="both", expand=True)
        self.pending_page = ttk.Frame(self.payment_notebook)
        self.paid_page = ttk.Frame(self.payment_notebook)
        self.payment_notebook.add(
            self.pending_page,
            text="Pending Payments"
        )
        self.payment_notebook.add(
            self.paid_page,
            text="Payment History"
        )

        columns = (
            "id",
            "guest",
            "room",
            "amount",
            "payment_status",
            "booking_status"
        )
        headings = (
            "Booking ID",
            "Guest Name",
            "Room Number",
            "Amount Paid (RM)",
            "Payment Status",
            "Booking Status"
        )
        paid_headings = (
            "Booking ID",
            "Guest Name",
            "Room Number",
            "Amount Paid (RM)",
            "Payment Status",
            "Booking Status"
        )
        widths = (90, 150, 100, 125, 140, 115)

        self.payment_tree = self.app.create_tree(
            self.pending_page,
            columns,
            headings,
            widths
        )
        configure_status_tags(self.payment_tree)
        actions = ttk.Frame(self.pending_page)
        actions.pack(fill="x", pady=(8, 0))

        ttk.Button(
            actions,
            text="Pay QR Only",
            style="Accent.TButton",
            command=self.open_selected_payment
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Clear Selection",
            command=self.clear_selection
        ).pack(side="left", padx=(8, 0))

        paid_table = ttk.Frame(self.paid_page)
        paid_table.pack(fill="both", expand=True, pady=5)
        self.paid_tree = ttk.Treeview(
            paid_table,
            columns=columns,
            show="headings",
            selectmode="none",
            style="PaymentData.Treeview"
        )
        self.paid_links_tree = ttk.Treeview(
            paid_table,
            columns=("view_receipt",),
            show="headings",
            selectmode="none",
            style="ReceiptLink.Treeview"
        )
        self.paid_links_tree.configure(cursor="hand2")
        configure_status_tags(self.paid_tree)
        configure_status_tags(
            self.paid_links_tree,
            include_foreground=False
        )
        self.paid_scrollbar = ttk.Scrollbar(
            paid_table,
            orient="vertical",
            command=self._scroll_paid_trees
        )
        self.paid_tree.configure(
            yscrollcommand=self._sync_paid_links_scroll
        )

        for column, heading, width in zip(columns, paid_headings, widths):
            self.paid_tree.heading(column, text=heading)
            self.paid_tree.column(
                column,
                width=width,
                minwidth=60,
                anchor="center"
            )

        self.paid_links_tree.heading("view_receipt", text="View Receipt")
        self.paid_links_tree.column(
            "view_receipt",
            width=120,
            minwidth=120,
            stretch=False,
            anchor="center"
        )
        payment_style = ttk.Style(self.parent)
        payment_style.configure(
            "PaymentData.Treeview",
            borderwidth=0,
            relief="flat"
        )
        payment_style.configure(
            "ReceiptLink.Treeview",
            foreground="#0563C1",
            font=self.receipt_link_font,
            borderwidth=0,
            relief="flat"
        )
        tree_layout = payment_style.layout("Treeview")
        tree_field = tree_layout[0][1]
        if tree_field is not None:
            tree_children = tree_field.get("children")
            if tree_children:
                tree_layout[0] = tree_children[0]
        payment_style.layout("PaymentData.Treeview", tree_layout)
        payment_style.layout("ReceiptLink.Treeview", tree_layout)
        heading_layout = payment_style.layout("Treeview.Heading")
        heading_border = heading_layout[1][1]
        if heading_border is not None:
            heading_children = heading_border.get("children")
            if heading_children:
                heading_layout[1] = heading_children[0]
        payment_style.layout(
            "PaymentData.Treeview.Heading",
            heading_layout
        )
        payment_style.layout(
            "ReceiptLink.Treeview.Heading",
            heading_layout
        )

        self.paid_tree.pack(side="left", fill="both", expand=True)
        self.paid_links_tree.pack(side="left", fill="y")
        self.paid_scrollbar.pack(side="right", fill="y")
        self.paid_links_tree.bind(
            "<Button-1>",
            self._handle_paid_receipt_link
        )
        self.paid_links_tree.bind(
            "<MouseWheel>",
            self._scroll_paid_links
        )

    def clear_selection(self):

        for tree in (
            self.payment_tree,
            self.paid_tree,
            self.paid_links_tree
        ):
            selected = tree.selection()
            if selected:
                tree.selection_remove(*selected)

    def refresh_payment_tree(self):

        for item in self.payment_tree.get_children():
            self.payment_tree.delete(item)
        for item in self.paid_tree.get_children():
            self.paid_tree.delete(item)
        for item in self.paid_links_tree.get_children():
            self.paid_links_tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking.get("scheduled_check_in_date", ""),
            reverse=True
        )

        for booking in bookings:
            summary = self.payment_manager.get_payment_summary(booking)
            if (
                summary["payment_status"] != "Paid"
                and booking.get("status") != "Reserved"
            ):
                continue

            target_tree = (
                self.paid_tree
                if summary["payment_status"] == "Paid"
                else self.payment_tree
            )
            row_tags = (
                status_tags(booking["status"])
                if target_tree is self.paid_tree
                else status_tags(summary["payment_status"])
            )
            target_tree.insert(
                "",
                "end",
                iid=str(booking["booking_id"]),
                values=self._payment_row_values(booking, summary),
                tags=row_tags
            )
            if target_tree is self.paid_tree:
                self.paid_links_tree.insert(
                    "",
                    "end",
                    iid=str(booking["booking_id"]),
                    values=("View Receipt",),
                    tags=row_tags
                )

    def _scroll_paid_trees(self, *args):

        self.paid_tree.yview(*args)
        self.paid_links_tree.yview(*args)

    def _sync_paid_links_scroll(self, first, last):

        self.paid_scrollbar.set(first, last)
        self.paid_links_tree.yview_moveto(first)

    def _scroll_paid_links(self, event):

        self.paid_tree.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )
        return "break"

    def _handle_paid_receipt_link(self, event):

        row_id = self.paid_links_tree.identify_row(event.y)
        column = self.paid_links_tree.identify_column(event.x)
        if not row_id or column != "#1":
            return

        booking = self.app.find_booking(int(row_id))
        if not booking:
            messagebox.showerror(
                "Booking Not Found",
                "The selected booking could not be found."
            )
            self.refresh_payment_tree()
            return "break"

        self.open_receipt_for_booking(booking)
        return "break"

    @staticmethod
    def _payment_row_values(booking, summary):

        amount = (
            summary["amount_paid"]
            if summary["payment_status"] == "Paid"
            else summary["balance_due"]
        )
        return (
            booking["booking_id"],
            booking.get("guest_name", ""),
            booking.get("room_number", ""),
            f'{amount:.2f}',
            summary["payment_status"],
            booking.get("status", "")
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

    @staticmethod
    def _receipt_payment_date(booking):

        payments = booking.get("payments", [])
        if payments:
            return payments[-1].get("date", "Not recorded")
        return "Not recorded"

    def open_receipt_for_booking(self, booking):

        summary = self.payment_manager.get_payment_summary(booking)
        if summary["payment_status"] != "Paid":
            messagebox.showwarning(
                "Payment Incomplete",
                "A receipt is available only after full payment."
            )
            return

        self._show_receipt(booking, summary)

    def _show_receipt(self, booking, summary):

        payments = booking.get("payments", [])
        payment_history = "\n".join(
            (
                f'{payment.get("date", "Not recorded")}  '
                f'{payment.get("type", "Payment")}  '
                f'RM {float(payment.get("amount", 0)):.2f}'
            )
            for payment in payments
        )
        if not payment_history:
            payment_history = "Payment details not recorded"

        receipt_text = (
            "LUXE HOTEL - PAYMENT RECEIPT\n\n"
            f'Receipt / Booking ID: {booking["booking_id"]}\n'
            f'Guest: {booking.get("guest_name", "")}\n'
            f'Room: {booking.get("room_number", "")} '
            f'({booking.get("room_type", "")})\n'
            f'Nights: {booking.get("nights", "")}\n'
            f'Payment Date: {self._receipt_payment_date(booking)}\n'
            f'Payment Method: '
            f'{booking.get("payment_method", "Not recorded")}\n'
            f'Payment Status: {summary["payment_status"]}\n'
            f'Total Cost: RM {summary["total"]:.2f}\n'
            f'Amount Paid: RM {summary["amount_paid"]:.2f}\n\n'
            f'Payment History:\n{payment_history}'
        )

        receipt_window = tk.Toplevel(self.parent)
        receipt_window.title("Payment Receipt")
        receipt_window.geometry("500x540")
        receipt_window.resizable(False, False)
        receipt_window.transient(self.parent)
        receipt_window.configure(bg=BG_COLOR)

        ttk.Label(
            receipt_window,
            text="Payment Receipt",
            style="PageTitle.TLabel"
        ).pack(anchor="w", padx=24, pady=(20, 12))
        ttk.Label(
            receipt_window,
            text=receipt_text,
            justify="left"
        ).pack(anchor="w", padx=24, pady=(0, 18))

        actions = ttk.Frame(receipt_window)
        actions.pack(fill="x", padx=24, pady=(0, 20))
        ttk.Button(
            actions,
            text="Save as PDF",
            style="Accent.TButton",
            command=lambda: self._save_receipt_pdf(booking, summary)
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            actions,
            text="Close",
            command=receipt_window.destroy
        ).pack(side="left")

    def _save_receipt_pdf(self, booking, summary):

        file_path = filedialog.asksaveasfilename(
            parent=self.parent,
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile=f'Receipt_{booking["booking_id"]}.pdf',
            title="Save Receipt as PDF"
        )
        if not file_path:
            return

        try:
            self._create_receipt_pdf(booking, summary, file_path)
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Receipt Error",
                f"Unable to save the receipt PDF:\n{error}",
                parent=self.parent
            )
            return

        messagebox.showinfo(
            "Receipt Saved",
            f"The receipt PDF was saved to:\n{file_path}",
            parent=self.parent
        )

    @staticmethod
    def _create_receipt_pdf(booking, summary, file_path):

        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "PaymentReceiptTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#B49A78"),
            spaceAfter=16
        )
        label_style = styles["BodyText"]
        details = [
            ("Receipt / Booking ID", booking["booking_id"]),
            ("Guest", booking.get("guest_name", "")),
            (
                "Room",
                f'{booking.get("room_number", "")} '
                f'({booking.get("room_type", "")})'
            ),
            ("Nights", booking.get("nights", "")),
            (
                "Payment Date",
                PaymentPage._receipt_payment_date(booking)
            ),
            (
                "Payment Method",
                booking.get("payment_method", "Not recorded")
            ),
            ("Payment Status", summary["payment_status"]),
            ("Total Cost", f'RM {summary["total"]:.2f}'),
            ("Amount Paid", f'RM {summary["amount_paid"]:.2f}')
        ]
        detail_rows = [
            [
                Paragraph(escape(str(label)), label_style),
                Paragraph(escape(str(value)), label_style)
            ]
            for label, value in details
        ]
        story = [
            Paragraph("Luxe Hotel", title_style),
            Paragraph("Payment Receipt", styles["Heading2"]),
            Spacer(1, 0.4 * cm),
            Table(
                detail_rows,
                colWidths=(5 * cm, 11 * cm),
                style=TableStyle([
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.grey),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
                ])
            )
        ]
        payments = booking.get("payments", [])
        if payments:
            history_rows = [[
                Paragraph("Date", styles["BodyText"]),
                Paragraph("Payment Type", styles["BodyText"]),
                Paragraph("Amount", styles["BodyText"]),
                Paragraph("Method", styles["BodyText"])
            ]]
            history_rows.extend(
                [
                    Paragraph(
                        escape(str(payment.get("date", "Not recorded"))),
                        label_style
                    ),
                    Paragraph(
                        escape(str(payment.get("type", "Payment"))),
                        label_style
                    ),
                    Paragraph(
                        f'RM {float(payment.get("amount", 0)):.2f}',
                        label_style
                    ),
                    Paragraph(
                        escape(str(payment.get("method", "Not recorded"))),
                        label_style
                    )
                ]
                for payment in payments
            )
            story.extend([
                Spacer(1, 0.6 * cm),
                Paragraph("Payment History", styles["Heading3"]),
                Table(
                    history_rows,
                    colWidths=(3.5 * cm, 5 * cm, 3.5 * cm, 4 * cm),
                    repeatRows=1,
                    style=TableStyle([
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor("#B49A78")
                        ),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 5),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
                    ])
                )
            ])
        doc.build(story)
