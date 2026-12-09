
import tkinter as tk
from tkinter import messagebox
import json
import os


# ==============================
# USER CLASS
# ==============================

class User:

    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role

    def check_password(self, password):
        return self.password == password


# ==============================
# LOGIN PAGE CLASS
# ==============================

class LoginPage:

    def __init__(self, window):

        self.window = window
        self.window.title("Luxe Staff Portal | Login")
        icon_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
         "download(1).ico"
        )

        self.window.iconbitmap(icon_path)
        self.window.geometry("950x600")
        self.window.resizable(True, True)
        self.window.configure(bg="#242321")

        # Load user accounts from JSON
        self.users = self.load_users()

        self.show_password = tk.BooleanVar(value=False)

        self.username_placeholder = "e.g. STF001"
        self.password_placeholder = "Enter your password"

        self.login_successful = False
    
        
        self.create_widgets()

        self.window.bind("<Return>", self.check_login)
        

    # ==============================
    # LOAD USERS FROM JSON
    # ==============================

    def load_users(self):

        users = []

        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "users.json"
        )

        try:

            with open(file_path, "r", encoding="utf-8") as file:

                data = json.load(file)

            for account in data["users"]:

                user = User(
                    account["username"],
                    account["password"],
                    account.get("role", "Staff")
                )

                users.append(user)

        except FileNotFoundError:

            messagebox.showerror(
                "File Error",
                "users.json file not found!"
            )

        except (json.JSONDecodeError, KeyError, TypeError):

            messagebox.showerror(
                "File Error",
                "Invalid users.json file!"
            )

        return users

    # ==============================
    # CREATE GUI
    # ==============================

    def create_widgets(self):

        # MAIN FRAME
        main_frame = tk.Frame(
            self.window,
            bg="#242321"
        )
        main_frame.pack(fill="both", expand=True)

        # ==========================
        # LEFT BRANDING PANEL
        # ==========================

        left_frame = tk.Frame(
            main_frame,
            bg="#242321",
            width=430
        )
        left_frame.pack(side="left", fill="both")
        left_frame.pack_propagate(False)

        tk.Label(
            left_frame,
            text="L u x e",
            font=("Georgia", 36, "bold"),
            fg="#E8C98F",
            bg="#242321"
        ).pack(anchor="w", padx=55, pady=(120, 8))

        tk.Frame(
            left_frame,
            bg="#D9B978",
            height=3,
            width=100
        ).pack(anchor="w", padx=58, pady=12)

        tk.Label(
            left_frame,
            text="HOTEL MANAGEMENT SYSTEM",
            font=("Arial", 10, "bold"),
            fg="#E8C98F",
            bg="#242321",
            justify="left"
        ).pack(anchor="w", padx=58, pady=10)

        tk.Label(
            left_frame,
            text="Your space.\nYour comfort.\nYour experience.",
            font=("Georgia", 24),
            fg="#FFF9ED",
            bg="#242321",
            justify="left"
        ).pack(anchor="w", padx=55, pady=(50, 20))

        tk.Label(
            left_frame,
            text="A smarter way to manage your stay.",
            font=("Arial", 10),
            fg="#C5BBAA",
            bg="#242321"
        ).pack(anchor="w", padx=58)

        # ==========================
        # RIGHT LOGIN PANEL
        # ==========================

        right_frame = tk.Frame(
            main_frame,
            bg="#302D28",
            width=520
        )
        right_frame.pack(side="right", fill="both", expand=True)
        right_frame.pack_propagate(False)

        # LOGIN CARD
        card = tk.Frame(
            right_frame,
            bg="#35322D",
            padx=45,
            pady=40
        )
        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        # LOGIN TITLE
        tk.Label(
            card,
            text="WELCOME BACK",
            font=("Georgia", 25, "bold"),
            fg="#E8C98F",
            bg="#35322D"
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            card,
            text="Sign in to continue to Luxe",
            font=("Arial", 10),
            fg="#C5BBAA",
            bg="#35322D"
        ).pack(anchor="w", pady=(0, 35))

    
      # USERNAME
        tk.Label(
            card,
            text="USERNAME",
            font=("Arial", 9, "bold"),
            fg="#E8C98F",
            bg="#35322D"
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
             card,
            font=("Arial", 12),
            width=32,
            bg="#49443B",
            fg="#B9B1A4",
            insertbackground="white",
            relief="flat"
        )

        self.username_entry.pack(
            pady=(8, 22),
            ipady=10
        )

        self.username_entry.insert(0, self.username_placeholder)

        self.username_entry.bind("<FocusIn>", self.clear_username)
        self.username_entry.bind("<FocusOut>", self.restore_username)

        # PASSWORD
        tk.Label(
            card,
            text="PASSWORD",
            font=("Arial", 9, "bold"),
            fg="#E8C98F",
            bg="#35322D"
        ).pack(anchor="w")

        self.password_entry = tk.Entry(
            card,
            font=("Arial", 12),
            width=32,
            bg="#49443B",
            fg="#B9B1A4",
            insertbackground="white",
            relief="flat",
            
        )
        self.password_entry.pack(
            pady=(8, 10),
            ipady=10
        )

        self.password_entry.insert(0, self.password_placeholder)

        self.password_entry.bind("<FocusIn>", self.clear_password)
        self.password_entry.bind("<FocusOut>", self.restore_password)

        # SHOW PASSWORD
        tk.Checkbutton(
            card,
            text="Show password",
            variable=self.show_password,
            command=self.toggle_password,
            font=("Arial", 9),
            fg="#C5BBAA",
            bg="#35322D",
            activebackground="#35322D",
            activeforeground="#E8C98F",
            selectcolor="#49443B"
        ).pack(anchor="w", pady=(0, 20))

        # SIGN IN BUTTON
        self.login_button = tk.Button(
            card,
            text="SIGN IN",
            font=("Arial", 11, "bold"),
            bg="#D9B978",
            fg="#242321",
            activebackground="#E8C98F",
            activeforeground="#242321",
            relief="flat",
            cursor="hand2",
            command=self.check_login
        )
        self.login_button.pack(
            fill="x",
            ipady=10
        )

        # MESSAGE LABEL
        self.message_label = tk.Label(
            card,
            text="",
            font=("Arial", 9, "bold"),
            fg="#FF9999",
            bg="#35322D",
            justify="left",
            wraplength=300
        )
        self.message_label.pack(
            anchor="w",
            pady=(15, 0)
        )

        # FOOTER
        tk.Label(
            right_frame,
            text="© 2026 Luxe. All rights reserved.",
            font=("Arial", 8),
            fg="#C5BBAA",
            bg="#302D28"
        ).pack(side="bottom", pady=20)

    # ==============================
    # SHOW / HIDE PASSWORD
    # ==============================

    def toggle_password(self):

        if self.password_entry.get() == self.password_placeholder:
            self.password_entry.config(show="")
            return

        if self.show_password.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    # ==============================
    # FIND USER
    # ==============================

    def find_user(self, username):

        for user in self.users:

            if user.username == username:
                return user

        return None
    # ==============================
    # USERNAME PLACEHOLDER
    # ==============================

    def clear_username(self, event):

        if self.username_entry.get() == self.username_placeholder:

            self.username_entry.delete(0, tk.END)
            self.username_entry.config(fg="#FFF9ED")


    def restore_username(self, event):

        if self.username_entry.get() == "":

            self.username_entry.insert(0, self.username_placeholder)
            self.username_entry.config(fg="#B9B1A4")


    # ==============================
    # PASSWORD PLACEHOLDER
    # ==============================

    def clear_password(self, event):

        if self.password_entry.get() == self.password_placeholder:

            self.password_entry.delete(0, tk.END)
            self.password_entry.config(fg="#FFF9ED", show="*")


    def restore_password(self, event):

        if self.password_entry.get() == "":

            self.password_entry.config(show="")
            self.password_entry.insert(0, self.password_placeholder)
            self.password_entry.config(fg="#B9B1A4")

    # ==============================
    # CHECK LOGIN
    # ==============================

    def check_login(self, event=None):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if username == self.username_placeholder:
            username = ""

        if password == self.password_placeholder:
            password = ""

        # Check empty input
        if username == "" or password == "":

            self.message_label.config(
                text="Please enter both username and password.",
                fg="#FF9999"
            )
            return

        # Find user
        user = self.find_user(username)

        # Check username and password
        if user is not None and user.check_password(password):

            messagebox.showinfo(
                "Login Successful",
                "Welcome to Luxe, " + username + "!",
                parent=self.window
            )

            self.login_successful = True
            self.window.destroy()

        else:

            self.password_entry.delete(0, tk.END)

            self.message_label.config(
                text="Invalid username or password.",
                fg="#FF9999"
            )


# ==============================
# MAIN PROGRAM
# ==============================

if __name__ == "__main__":
    window = tk.Tk()

    app = LoginPage(window)

    window.mainloop()
