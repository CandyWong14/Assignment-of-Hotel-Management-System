import calendar
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

from tkcalendar import DateEntry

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
    TEXT_COLOR,
    MUTED_COLOR,
    BORDER_COLOR,
    FONT,
)


# ==================================================
# HOTEL REPORTS
# ==================================================

class HotelReports:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.build_reports_tab()

    # ==================================================
    # BUILD REPORT PAGE
    # ==================================================

    def build_reports_tab(self):

        ttk.Label(
            self.parent,
            text="Hotel Reports",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="View hotel room information, booking statistics and revenue.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        report_filters = ttk.Frame(self.parent)
        report_filters.pack(fill="x", pady=(0, 12))

        ttk.Label(
            report_filters,
            text="Report Period:"
        ).pack(side="left", padx=(0, 6))

        self.report_period_var = tk.StringVar(value="Daily")
        self.report_period_box = ttk.Combobox(
            report_filters,
            textvariable=self.report_period_var,
            values=("Daily", "Monthly", "Yearly"),
            state="readonly",
            width=10
        )
        self.report_period_box.pack(side="left", padx=(0, 12))
        self.report_period_box.bind(
            "<<ComboboxSelected>>",
            self.on_report_period_changed
        )

        today = datetime.now()
        self.period_controls = ttk.Frame(report_filters)
        self.period_controls.pack(side="left", padx=(0, 10))

        self.daily_date_group = ttk.Frame(self.period_controls)
        self.daily_date_label_var = tk.StringVar(
            value=f"Today: {today.strftime('%d %B %Y')}"
        )
        ttk.Label(
            self.daily_date_group,
            textvariable=self.daily_date_label_var
        ).pack(side="left")

        self.monthly_group = ttk.Frame(self.period_controls)
        self.monthly_mode_var = tk.StringVar(value="Whole Month")
        self.monthly_mode_box = ttk.Combobox(
            self.monthly_group,
            textvariable=self.monthly_mode_var,
            values=("Whole Month", "Specific Date"),
            state="readonly",
            width=14
        )
        self.monthly_mode_box.pack(side="left", padx=(0, 10))
        self.monthly_mode_box.bind(
            "<<ComboboxSelected>>",
            self.on_monthly_mode_changed
        )

        self.monthly_period_group = ttk.Frame(self.monthly_group)
        self.report_month_var = tk.StringVar(
            value=calendar.month_name[today.month]
        )
        ttk.Label(self.monthly_period_group, text="Month:").pack(
            side="left",
            padx=(0, 4)
        )
        self.report_month_box = ttk.Combobox(
            self.monthly_period_group,
            textvariable=self.report_month_var,
            values=tuple(
                calendar.month_name[month]
                for month in range(1, 13)
            ),
            state="readonly",
            width=12
        )
        self.report_month_box.pack(side="left", padx=(0, 10))

        self.report_year_var = tk.StringVar(value=str(today.year))
        ttk.Label(self.monthly_period_group, text="Year:").pack(
            side="left",
            padx=(0, 4)
        )
        self.report_month_year_box = ttk.Combobox(
            self.monthly_period_group,
            textvariable=self.report_year_var,
            values=self.get_report_years(),
            state="readonly",
            width=6
        )
        self.report_month_year_box.pack(side="left")

        self.monthly_date_group = ttk.Frame(self.monthly_group)
        ttk.Label(self.monthly_date_group, text="Date:").pack(
            side="left",
            padx=(0, 4)
        )
        self.monthly_date_picker = DateEntry(
            self.monthly_date_group,
            width=12,
            date_pattern="yyyy-mm-dd",
            firstweekday="sunday",
            showweeknumbers=False,
            mindate=today.date(),
            state="readonly"
        )
        self.monthly_date_picker.set_date(today.date())
        self.monthly_date_picker.pack(side="left")
        self.monthly_period_group.pack(side="left")

        self.yearly_group = ttk.Frame(self.period_controls)
        self.report_yearly_var = tk.StringVar(value=str(today.year))
        ttk.Label(self.yearly_group, text="Year:").pack(
            side="left",
            padx=(0, 4)
        )
        self.report_yearly_box = ttk.Combobox(
            self.yearly_group,
            textvariable=self.report_yearly_var,
            values=self.get_report_years(),
            state="readonly",
            width=6
        )
        self.report_yearly_box.pack(side="left")

        self.daily_date_group.pack(side="left")

        ttk.Button(
            report_filters,
            text="View Report",
            style="Accent.TButton",
            command=self.refresh_report
        ).pack(side="left")
        ttk.Button(
            report_filters,
            text="Clear",
            command=self.clear_filters
        ).pack(side="left", padx=(8, 0))

        self.report_text = tk.Text(
            self.parent,
            height=16,
            wrap="word",
            font=(FONT, 11),
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="solid",
            borderwidth=1,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=18,
            pady=18,
            tabs=("2.8i", "3.1i")
        )

        self.report_text.tag_configure(
            "report_title",
            font=(FONT, 16, "bold"),
            justify="center",
            spacing3=12
        )
        self.report_text.tag_configure(
            "section_heading",
            font=(FONT, 11, "bold"),
            foreground=TEXT_COLOR,
            spacing1=12,
            spacing3=5
        )
        self.report_text.tag_configure(
            "metric",
            spacing1=3
        )
        self.report_text.tag_configure(
            "note",
            font=(FONT, 9),
            foreground=MUTED_COLOR,
            spacing1=15
        )
        self.report_text.tag_configure(
            "no_data",
            font=(FONT, 12, "bold"),
            foreground=MUTED_COLOR,
            justify="center"
        )
        self.report_text.pack(
            fill="both",
            expand=True
        )

        self.report_text.configure(state="disabled")

        # Export PDF Button
        ttk.Button(
            self.parent,
            text="Export PDF",
            style="Accent.TButton",
            command=self.export_pdf
        ).pack(anchor="e", pady=12)

        self.refresh_report()

    # ==================================================
    # GET REPORT DATA
    # ==================================================

    def get_report_years(self):

        current_year = datetime.now().year
        years = set(range(current_year - 10, current_year + 11))

        for booking in self.app.conn.data["bookings"]:
            for key in (
                "scheduled_check_in_date",
                "check_in_date",
                "check_out_date"
            ):
                booking_date = self.parse_booking_date(booking.get(key))
                if booking_date:
                    years.add(booking_date.year)

        return tuple(str(year) for year in sorted(years, reverse=True))

    def on_report_period_changed(self, _event=None):

        period = self.report_period_var.get()
        self.daily_date_group.pack_forget()
        self.monthly_group.pack_forget()
        self.yearly_group.pack_forget()

        if period == "Daily":
            self.daily_date_group.pack(side="left")
        elif period == "Monthly":
            self.monthly_group.pack(side="left")
        else:
            self.yearly_group.pack(side="left")

        if period == "Daily":
            self.daily_date_label_var.set(
                f"Today: {datetime.now().strftime('%d %B %Y')}"
            )

    def on_monthly_mode_changed(self, _event=None):

        self.monthly_period_group.pack_forget()
        self.monthly_date_group.pack_forget()

        if self.monthly_mode_var.get() == "Specific Date":
            self.monthly_date_group.pack(side="left")
        else:
            self.monthly_period_group.pack(side="left")

    def get_selected_month_number(self):

        return next(
            month
            for month in range(1, 13)
            if calendar.month_name[month] == self.report_month_var.get()
        )

    def get_selected_period_value(self):

        period = self.report_period_var.get()

        if period == "Daily":
            return datetime.now().date().isoformat()

        if period == "Yearly":
            return self.report_yearly_var.get()

        if self.monthly_mode_var.get() == "Specific Date":
            return self.monthly_date_picker.get_date().isoformat()

        year = self.report_year_var.get()
        month = str(self.get_selected_month_number()).zfill(2)
        if period == "Monthly":
            return f"{year}-{month}"

        raise ValueError(f"Unknown report period: {period}")

    def get_report_data(self):

        rooms = self.app.conn.data["rooms"]
        bookings = self.app.conn.data["bookings"]

        formats = {
            "Daily": ("%Y-%m-%d", "%d %B %Y"),
            "Monthly": (
                ("%Y-%m-%d", "%d %B %Y")
                if self.monthly_mode_var.get() == "Specific Date"
                else ("%Y-%m", "%B %Y")
            ),
            "Yearly": ("%Y", "%Y")
        }
        period = self.report_period_var.get()
        date_format, display_format = formats[period]
        period_value = self.get_selected_period_value()

        try:
            selected_date = datetime.strptime(period_value, date_format)
            if selected_date.strftime(date_format) != period_value:
                raise ValueError
        except ValueError:
            formats_for_hint = {
                "Daily": "YYYY-MM-DD",
                "Monthly": (
                    "YYYY-MM-DD"
                    if self.monthly_mode_var.get() == "Specific Date"
                    else "YYYY-MM"
                ),
                "Yearly": "YYYY"
            }
            raise ValueError(
                f"Enter a valid {period.lower()} using "
                f"{formats_for_hint[period]} format."
            )

        period_label = selected_date.strftime(display_format)
        period_bookings = [
            booking
            for booking in bookings
            if any(
                self.date_matches_period(
                    self.parse_booking_date(booking.get(date_key)),
                    period_value,
                    date_format
                )
                for date_key in (
                    "scheduled_check_in_date",
                    "check_in_date",
                    "check_out_date"
                )
            )
        ]

        total_bookings = len(period_bookings)

        room_status_counts = {
            "Available": 0,
            "Reserved": 0,
            "Occupied": 0
        }
        for room in rooms:
            status = room.get("status")
            if status in room_status_counts:
                room_status_counts[status] += 1

        booking_status_counts = {
            "Reserved": 0,
            "Checked In": 0,
            "Completed": 0,
            "Cancelled": 0
        }
        revenue = 0

        for booking in period_bookings:

            status = booking.get("status")
            if status in booking_status_counts:
                booking_status_counts[status] += 1

            if status == "Completed":
                revenue_date = self.parse_booking_date(
                    booking.get("check_out_date")
                ) or self.parse_booking_date(
                    booking.get("scheduled_check_in_date")
                )
                if self.date_matches_period(
                    revenue_date,
                    period_value,
                    date_format
                ):
                    revenue += float(booking["total_cost"])

        return {
            "room_status_counts": room_status_counts,
            "total_bookings": total_bookings,
            "booking_status_counts": booking_status_counts,
            "revenue": revenue,
            "has_bookings": bool(period_bookings),
            "period_label": period_label
        }

    @staticmethod
    def parse_booking_date(value):

        if not value:
            return None

        for date_format in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(str(value), date_format).date()
            except ValueError:
                continue

        return None

    @staticmethod
    def date_matches_period(booking_date, period_value, period_format):

        return bool(
            booking_date
            and booking_date.strftime(period_format) == period_value
        )

    # ==================================================
    # REFRESH REPORT DATA
    # ==================================================

    def refresh_report(self):

        self.daily_date_label_var.set(
            f"Today: {datetime.now().strftime('%d %B %Y')}"
        )
        try:
            data = self.get_report_data()
        except ValueError as error:
            messagebox.showerror("Invalid Report Period", str(error))
            return

        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")

        if not data["has_bookings"]:
            self.report_text.update_idletasks()
            line_height = tkfont.Font(
                font=self.report_text.cget("font")
            ).metrics("linespace")
            visible_lines = max(
                1,
                self.report_text.winfo_height() // line_height
            )
            self.report_text.insert(
                "end",
                "\n" * (visible_lines // 2)
            )
            self.report_text.insert(
                "end",
                "No records found for this period.",
                "no_data"
            )
            self.report_text.configure(state="disabled")
            return

        self.report_text.insert(
            "end",
            f"HOTEL OPERATIONS SUMMARY - {data['period_label']}\n",
            "report_title"
        )

        self.report_text.insert(
            "end",
            "CURRENT ROOM STATUS\n",
            "section_heading"
        )
        for status, label in (
            ("Available", "Available Rooms"),
            ("Reserved", "Reserved Rooms"),
            ("Occupied", "Occupied Rooms")
        ):
            self.report_text.insert(
                "end",
                f"{label}\t:\t{data['room_status_counts'][status]}\n",
                "metric"
            )

        self.report_text.insert("end", "BOOKING INFORMATION\n", "section_heading")
        for status, label in (
            ("Reserved", "Reserved Bookings"),
            ("Checked In", "Checked-in Bookings"),
            ("Completed", "Completed Stays"),
            ("Cancelled", "Cancelled Bookings")
        ):
            self.report_text.insert(
                "end",
                f"{label}\t:\t{data['booking_status_counts'][status]}\n",
                "metric"
            )
        self.report_text.insert(
            "end",
            f"Total Bookings\t:\t{data['total_bookings']}\n",
            "metric"
        )

        self.report_text.insert("end", "ACCOMMODATION REVENUE\n", "section_heading")
        self.report_text.insert(
            "end",
            f"Completed Stay Revenue\t:\tRM {data['revenue']:.2f}\n",
            "metric"
        )
        self.report_text.insert(
            "end",
            "Note: Booking statistics and completed stay revenue use "
            "scheduled check-in, actual check-in, or actual check-out dates. "
            "Completed stay revenue is grouped by actual check-out date when "
            "available. Room status is the current snapshot.\n",
            "note"
        )

        self.report_text.configure(state="disabled")

    def clear_filters(self):

        today = datetime.now()
        self.report_period_var.set("Daily")
        self.daily_date_label_var.set(
            f"Today: {today.strftime('%d %B %Y')}"
        )
        self.monthly_mode_var.set("Whole Month")
        self.report_month_var.set(calendar.month_name[today.month])
        self.report_year_var.set(str(today.year))
        self.report_yearly_var.set(str(today.year))
        self.monthly_date_picker.set_date(today.date())

        self.on_report_period_changed()
        self.on_monthly_mode_changed()
        self.refresh_report()

    # ==================================================
    # EXPORT PDF
    # ==================================================

    def export_pdf(self):

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile="Hotel_Operations_Report.pdf",
            title="Save Hotel Report"
        )

        if not file_path:
            return

        try:

            data = self.get_report_data()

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
                "HotelTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=20,
                textColor=colors.HexColor("#B49A78"),
                alignment=TA_CENTER,
                spaceAfter=10
            )

            heading_style = ParagraphStyle(
                "SectionHeading",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                textColor=colors.HexColor("#252525"),
                spaceBefore=15,
                spaceAfter=8
            )

            normal_style = styles["Normal"]

            story = []

            # Report Title
            story.append(
                Paragraph(
                    "LUXE HOTEL",
                    title_style
                )
            )

            story.append(
                Paragraph(
                    "HOTEL OPERATIONS REPORT",
                    ParagraphStyle(
                        "Subtitle",
                        parent=normal_style,
                        alignment=TA_CENTER,
                        fontSize=11,
                        textColor=colors.grey
                    )
                )
            )

            story.append(Spacer(1, 15))

            # Date and Time
            current_time = datetime.now().strftime(
                "%d %B %Y, %I:%M %p"
            )

            story.append(
                Paragraph(
                    f"Generated on: {current_time}",
                    normal_style
                )
            )
            story.append(
                Paragraph(
                    f"Reporting period: {data['period_label']}",
                    normal_style
                )
            )

            if not data["has_bookings"]:
                no_data_style = ParagraphStyle(
                    "NoReportData",
                    parent=normal_style,
                    alignment=TA_CENTER,
                    fontSize=14,
                    textColor=colors.grey
                )
                story.extend([
                    Spacer(1, 150),
                    Paragraph(
                        "No records found for this period.",
                        no_data_style
                    ),
                    Spacer(1, 150)
                ])
                doc.build(story)
                messagebox.showinfo(
                    "Export Successful",
                    "Hotel report has been exported successfully!"
                )
                return

            # Current room status
            story.append(
                Paragraph(
                    "1. CURRENT ROOM STATUS",
                    heading_style
                )
            )

            room_data = [
                ["Description", "Total"],
                ["Available Rooms", str(data["room_status_counts"]["Available"])],
                ["Reserved Rooms", str(data["room_status_counts"]["Reserved"])],
                ["Occupied Rooms", str(data["room_status_counts"]["Occupied"])]
            ]

            room_table = Table(
                room_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(room_table)

            # Booking Information
            story.append(
                Paragraph(
                    "2. BOOKING INFORMATION",
                    heading_style
                )
            )

            booking_data = [
                ["Description", "Total"],
                ["Total Bookings", str(data["total_bookings"])],
                [
                    "Reserved Bookings",
                    str(data["booking_status_counts"]["Reserved"])
                ],
                [
                    "Checked-in Bookings",
                    str(data["booking_status_counts"]["Checked In"])
                ],
                [
                    "Completed Stays",
                    str(data["booking_status_counts"]["Completed"])
                ],
                [
                    "Cancelled Bookings",
                    str(data["booking_status_counts"]["Cancelled"])
                ]
            ]

            booking_table = Table(
                booking_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(booking_table)

            # Accommodation Revenue
            story.append(
                Paragraph(
                    "3. ACCOMMODATION REVENUE",
                    heading_style
                )
            )

            revenue_data = [
                ["Description", "Amount"],
                [
                    "Completed Stay Revenue",
                    f"RM {data['revenue']:.2f}"
                ]
            ]

            revenue_table = Table(
                revenue_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(revenue_table)

            # Table Styling
            for table in [
                room_table,
                booking_table,
                revenue_table
            ]:

                table.setStyle(
                    TableStyle([
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor("#252525")
                        ),
                        (
                            "TEXTCOLOR",
                            (0, 0),
                            (-1, 0),
                            colors.white
                        ),
                        (
                            "FONTNAME",
                            (0, 0),
                            (-1, 0),
                            "Helvetica-Bold"
                        ),
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.HexColor("#D8D1C5")
                        ),
                        (
                            "BACKGROUND",
                            (0, 1),
                            (-1, -1),
                            colors.HexColor("#F7F5EF")
                        ),
                        (
                            "PADDING",
                            (0, 0),
                            (-1, -1),
                            9
                        ),
                        (
                            "ALIGN",
                            (1, 0),
                            (1, -1),
                            "CENTER"
                        )
                    ])
                )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "Booking statistics include bookings whose scheduled "
                    "check-in, actual check-in, or actual check-out date falls "
                    "within the selected period. Completed stay revenue uses "
                    "the actual check-out date when available. Room status is "
                    "the current snapshot.",
                    normal_style
                )
            )

            # Generate PDF
            doc.build(story)

            messagebox.showinfo(
                "Export Successful",
                "Hotel report has been exported successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Failed",
                f"Unable to export PDF:\n{error}"
            )