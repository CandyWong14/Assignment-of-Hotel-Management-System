import os
import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    BG_COLOR,
    SIDEBAR_COLOR,
    CARD_COLOR,
    GOLD_COLOR,
    LIGHT_GOLD,
    TEXT_COLOR,
    MUTED_COLOR,
    BORDER_COLOR,
    FONT,
    JSON_NAME
)

from json_store import JsonStore

from login import LoginPage
from dashboard import Dashboard
from room_registration import RoomRegistration
from room_availability import RoomAvailability
from guest_booking import GuestBooking
from check_in_out import CheckInOut
from hotel_reports import HotelReports
from payment import PaymentPage

# ==================================================
# HOTEL MANAGEMENT APPLICATION
# ==================================================

class HotelManagementApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Hotel Room Management Assistant")
        self.icon_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
             "download(1).ico"
            )
        self.set_window_icon(self.root)
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BG_COLOR)

        # Connect JSON Database
        self.conn = JsonStore(JSON_NAME)

        # Store page references
        self.pages = {}
        self.nav_buttons = {}

        # Setup GUI
        self.setup_style()
        self.build_main_layout()
        self.create_pages()

        # Show Dashboard first
        self.show_page("Dashboard")

        # Refresh all information
        self.refresh_all()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    def set_window_icon(self, window):
        window.iconbitmap(self.icon_path)

    # ==================================================
    # STYLE SETTINGS
    # ==================================================

    def setup_style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "TFrame",
            background=BG_COLOR
        )

        style.configure(
            "Card.TFrame",
            background=CARD_COLOR
        )

        style.configure(
            "TLabel",
            background=BG_COLOR,
            foreground=TEXT_COLOR,
            font=(FONT, 10)
        )

        style.configure(
            "PageTitle.TLabel",
            background=BG_COLOR,
            foreground=TEXT_COLOR,
            font=(FONT, 20, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            background=BG_COLOR,
            foreground=MUTED_COLOR,
            font=(FONT, 10)
        )

        style.configure(
            "TButton",
            font=(FONT, 10),
            padding=(12, 7)
        )

        style.configure(
            "Accent.TButton",
            background=GOLD_COLOR,
            foreground="#FFFFFF",
            font=(FONT, 10, "bold"),
            padding=(12, 8)
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", LIGHT_GOLD),
                ("pressed", GOLD_COLOR)
            ],
            foreground=[
                ("active", TEXT_COLOR)
            ]
        )

        style.configure(
            "SearchIcon.TButton",
            background=GOLD_COLOR,
            foreground="#FFFFFF",
            font=(FONT, 10),
            padding=(12, 7)
        )

        style.map(
            "SearchIcon.TButton",
            background=[
                ("active", LIGHT_GOLD),
                ("pressed", GOLD_COLOR)
            ],
            foreground=[
                ("active", TEXT_COLOR)
            ]
        )

        style.configure(
            "TEntry",
            padding=7
        )

        style.configure(
            "TCombobox",
            padding=6
        )

        style.configure(
            "RoomType.TCombobox",
            fieldbackground=CARD_COLOR,
            background=CARD_COLOR,
            foreground=TEXT_COLOR,
            padding=6
        )

        style.map(
            "RoomType.TCombobox",
            fieldbackground=[("readonly", CARD_COLOR)],
            background=[("readonly", CARD_COLOR)]
        )

        style.configure(
            "NightlyRate.TEntry",
            fieldbackground="#C0BDB9",
            background="#C0BDB9",
            foreground=TEXT_COLOR,
            padding=7
        )

        style.map(
            "NightlyRate.TEntry",
            fieldbackground=[("readonly", "#C0BDB9")],
            background=[("readonly", "#C0BDB9")]
        )

        style.configure(
            "Treeview",
            background=CARD_COLOR,
            foreground=TEXT_COLOR,
            fieldbackground=CARD_COLOR,
            rowheight=32,
            font=(FONT, 9)
        )

        style.configure(
            "Treeview.Heading",
            background=SIDEBAR_COLOR,
            foreground="#FFFFFF",
            font=(FONT, 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#E8D9A8")],
            foreground=[("selected", TEXT_COLOR)]
        )

        style.configure(
            "TLabelframe",
            background=CARD_COLOR,
            bordercolor=BORDER_COLOR
        )

        style.configure(
            "TLabelframe.Label",
            background=CARD_COLOR,
            foreground=TEXT_COLOR,
            font=(FONT, 10, "bold")
        )

    # ==================================================
    # MAIN LAYOUT
    # ==================================================

    def build_main_layout(self):

        # Main container
        self.main_container = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        self.main_container.pack(
            fill="both",
            expand=True
        )

        # ---------------- SIDEBAR ----------------

        self.sidebar = tk.Frame(
            self.main_container,
            bg=SIDEBAR_COLOR,
            width=235
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # Application Name

        tk.Label(
            self.sidebar,
            text="Luxe",
            bg=SIDEBAR_COLOR,
            fg=GOLD_COLOR,
            font=(FONT, 22, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(35, 2)
        )

        tk.Label(
            self.sidebar,
            text="HOTEL MANAGEMENT",
            bg=SIDEBAR_COLOR,
            fg="#BDB8AE",
            font=(FONT, 8)
        ).pack(
            anchor="w",
            padx=27,
            pady=(0, 35)
        )

        # Navigation Menu

        menu_items = [
            "Dashboard",
            "Room Registration",
            "Room Availability",
            "Guest Booking",
            "Payment",
            "Check-in & Check-out",
            "Hotel Reports"
        ]

        for item in menu_items:

            button = tk.Button(
                self.sidebar,
                text="   " + item,
                bg=SIDEBAR_COLOR,
                fg="#E8E3DA",
                activebackground="#3A3730",
                activeforeground=GOLD_COLOR,
                font=(FONT, 10),
                relief="flat",
                bd=0,
                anchor="w",
                padx=15,
                pady=13,
                cursor="hand2",
                command=lambda name=item: self.show_page(name)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=3
            )

            self.nav_buttons[item] = button

        # Sidebar Bottom

        tk.Frame(
            self.sidebar,
            bg="#514B40",
            height=1
        ).pack(
            fill="x",
            padx=20,
            pady=(25, 15)
        )

        tk.Button(
            self.sidebar,
            text="   Logout",
            bg=SIDEBAR_COLOR,
            fg="#D9B978",
            activebackground="#3A3730",
            activeforeground="#FFFFFF",
            font=(FONT, 10),
            relief="flat",
            bd=0,
            anchor="w",
            padx=15,
            pady=12,
            cursor="hand2",
            command=self.logout
        ).pack(
            fill="x",
            padx=12
        )

        # ---------------- RIGHT CONTENT ----------------

        self.content_area = tk.Frame(
            self.main_container,
            bg=BG_COLOR
        )

        self.content_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Top Header

        self.header = tk.Frame(
            self.content_area,
            bg=CARD_COLOR,
            height=65
        )

        self.header.pack(
            fill="x"
        )

        self.header.pack_propagate(False)

        self.header_title = tk.Label(
            self.header,
            text="HOTEL MANAGEMENT SYSTEM",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=(FONT, 15, "bold")
        )

        self.header_title.pack(
            side="left",
            padx=30
        )

        tk.Label(
            self.header,
            text="STAFF PORTAL",
            bg=CARD_COLOR,
            fg=MUTED_COLOR,
            font=(FONT, 8)
        ).pack(
            side="right",
            padx=30
        )

        # Page Container

        self.page_container = tk.Frame(
            self.content_area,
            bg=BG_COLOR
        )

        self.page_container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

    # ==================================================
    # CREATE ALL PAGES
    # ==================================================

    def create_pages(self):

        page_names = [
            "Dashboard",
            "Room Registration",
            "Room Availability",
            "Guest Booking",
            "Payment",
            "Check-in & Check-out",
            "Hotel Reports"
        ]

        for name in page_names:

            frame = tk.Frame(
                self.page_container,
                bg=BG_COLOR
            )

            self.pages[name] = frame

        # Dashboard
        self.dashboard = Dashboard(
            self.pages["Dashboard"],
            self
        )

        # Room Registration
        self.rooms_page = RoomRegistration(
            self.pages["Room Registration"],
            self
        )

        # Room Availability
        self.availability_page = RoomAvailability(
            self.pages["Room Availability"],
            self
        )

        # Guest Booking
        self.booking_page = GuestBooking(
            self.pages["Guest Booking"],
            self
        )

        # Payment
        self.payment_page = PaymentPage(
            self.pages["Payment"],
            self
        )

        # Check-in and Check-out
        self.check_page = CheckInOut(
            self.pages["Check-in & Check-out"],
            self
        )

        # Hotel Reports
        self.reports_page = HotelReports(
            self.pages["Hotel Reports"],
            self
        )

    # ==================================================
    # PAGE NAVIGATION
    # ==================================================

    def show_page(self, page_name):

        for page in self.pages.values():
            page.pack_forget()

        self.pages[page_name].pack(
            fill="both",
            expand=True
        )

        # Update sidebar button appearance

        for name, button in self.nav_buttons.items():

            if name == page_name:

                button.config(
                    bg="#3A3730",
                    fg=GOLD_COLOR
                )

            else:

                button.config(
                    bg=SIDEBAR_COLOR,
                    fg="#E8E3DA"
                )

        self.refresh_all()

    # ==================================================
    # CREATE TREEVIEW
    # ==================================================

    def create_tree(
        self,
        parent,
        columns,
        headings,
        widths
    ):

        table_frame = ttk.Frame(parent)

        table_frame.pack(
            fill="both",
            expand=True,
            pady=5
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        for column, heading, width in zip(
            columns,
            headings,
            widths
        ):

            tree.heading(
                column,
                text=heading
            )

            tree.column(
                column,
                width=width,
                minwidth=60,
                anchor="center"
            )

        tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        return tree

    # ==================================================
    # FIND ROOM
    # ==================================================

    def find_room(self, room_number):

        for room in self.conn.data["rooms"]:

            if room["room_number"] == room_number:
                return room

        return None

    # ==================================================
    # FIND BOOKING
    # ==================================================

    def find_booking(self, booking_id):

        for booking in self.conn.data["bookings"]:

            if booking["booking_id"] == booking_id:
                return booking

        return None

    # ==================================================
    # REFRESH ALL MODULES
    # ==================================================

    def refresh_all(self):

        self.rooms_page.refresh_room_tree()

        self.availability_page.refresh_availability()

        self.booking_page.refresh_booking_room_options()

        self.booking_page.refresh_booking_tree()

        self.payment_page.refresh_payment_tree()

        self.check_page.refresh_check_tree()

        self.dashboard.refresh_dashboard()

        self.reports_page.refresh_report()

    # ==================================================
    # LOGOUT
    # ==================================================

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if not confirm:
            return

        self.conn.commit()

        self.root.destroy()

        start_application()

    # ==================================================
    # CLOSE APPLICATION
    # ==================================================

    def close_application(self):

        confirm = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit the system?"
        )

        if confirm:

            self.conn.close()
            self.root.destroy()


# ==================================================
# LOGIN AND APPLICATION STARTUP
# ==================================================



def start_application():

    # Create the main Tk window but hide it immediately.
    # This prevents the default small Tkinter window from flashing.
    root = tk.Tk()
    root.withdraw()

    icon_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "download(1).ico"
    )

    # Set the main window icon only if the icon file exists.
    if os.path.isfile(icon_path):
        root.iconbitmap(default=icon_path)

    # Create the login window and keep it hidden while it is being built.
    login_window = tk.Toplevel(root)
    login_window.withdraw()
    login_window.title("Luxe | Hotel Management Login")
    login_window.geometry("1200x750")
    login_window.minsize(1000, 650)

    if os.path.isfile(icon_path):
        login_window.iconbitmap(icon_path)

    # Build the login interface.
    login_app = LoginPage(login_window)

    # Display the completed login window.
    login_window.deiconify()
    login_window.lift()
    login_window.focus_force()

    # Wait until the login window is closed.
    root.wait_window(login_window)

    # Open the main application only after successful login.
    # Build the main interface while the root window is still hidden.
    # This prevents the small default Tkinter window from appearing.
    if login_app.login_successful:
        HotelManagementApp(root)
        root.deiconify()
        root.mainloop()
    else:
        root.destroy()

if __name__ == "__main__":
    start_application()