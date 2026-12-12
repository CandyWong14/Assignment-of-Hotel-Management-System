# Luxe Hotel Room Management Assistant App

A Python-based desktop application developed using **Tkinter** to help
hotel staff manage room information and daily hotel operations
efficiently.

The system provides a user-friendly graphical interface for managing
room registration, room availability, guest bookings, payments, check-in
and check-out activities, and hotel reports.

## Features

### 1. Login System

-   Allows authorized hotel staff to log in using a username and
    password.
-   Verifies login details stored in a JSON file.
-   Displays an error message when the login details are invalid.
-   Allows staff to log out of the system.

### 2. Dashboard

-   Displays the total number of rooms.
-   Shows the number of available, reserved, and occupied rooms.
-   Provides a Quick Guide to help staff understand the system.

### 3. Room Registration

-   Register new hotel rooms.
-   Select a room type and automatically display its nightly rate.
-   Update the room type of an existing room.
-   Delete selected room records.
-   Search for registered rooms.

### 4. Room Availability

-   View all registered rooms and their current statuses.
-   Search for rooms.
-   Filter rooms by room type or availability status.
-   Clear filters to display all rooms.
-   Uses different colours to identify room statuses.

### 5. Guest Booking

-   Create and manage guest reservations.
-   Enter guest information, room type, number of nights, and booking
    date.
-   Generate a unique Booking ID.
-   Calculate the estimated accommodation cost.
-   Update and search booking records.

### 6. Payment Management

-   View pending booking payments.
-   Confirm QR code payment receipts.
-   View payment history.
-   Generate and save payment receipts.
-   Manage pending returns for cancelled reservations.

### 7. Check-in and Check-out

-   Process guest check-in and check-out.
-   Update booking and room statuses.
-   Cancel guest reservations when necessary.
-   View booking history.
-   Export booking history as a PDF file.

### 8. Hotel Reports

-   View summaries of room information and booking records.
-   View accommodation revenue from completed bookings.
-   Generate daily, monthly, yearly, or specific-date reports.
-   Export hotel reports as PDF files.

## Technologies Used

-   **Programming Language:** Python
-   **GUI Framework:** Tkinter
-   **Data Storage:** JSON
-   **Development Environment:** Visual Studio Code

## System Requirements

Before running the application, make sure you have:

-   Python 3.x installed.
-   Visual Studio Code or another Python-supported editor.
-   Tkinter available in your Python installation.

The application uses Python's built-in `json` module for data storage.

> If your project uses additional Python packages, install them before
> running the application.

## Installation and Setup

### 1. Download or Clone the Repository

Clone this repository using Git:

``` bash
git clone <your-github-repository-url>
```

Alternatively, download the repository as a ZIP file and extract it.

### 2. Open the Project in Visual Studio Code

1.  Open Visual Studio Code.
2.  Select **File → Open Folder**.
3.  Select the extracted project folder.
4.  Open the VS Code terminal.

### 3. Install Required Package

Install `tkcalendar` using pip:

```bash
pip install tkcalendar
```

If `pip` does not work on Windows, try:

```bash
py -m pip install tkcalendar
```

### 4. Check Python Installation

Run the following command in the terminal:

``` bash
python --version
```

If your computer uses the Python launcher, you can also try:

``` bash
py --version
```

Make sure Python 3.x is installed.

## How to Run the Application

Open the project folder in Visual Studio Code.

In the terminal, navigate to the project directory and run the main
Python file.

For example, if your main file is named `hotel_management.py`:

``` bash
python hotel_management.py
```

On Windows, you can also use:

``` bash
py hotel_management.py
```

> **Note:** If your main Python file has a different filename, replace
> `hotel_management.py` with the actual filename of your application.

## Login Information

The following login details are used in the test cases in the project
report:

  Field      Example
  ---------- ----------
  Username   `STF001`
  Password   `123456`

These are example credentials for testing. Use the valid account details
configured in your project's JSON data.

## Room and Booking Status

### Room Status

  Status      Description
  ----------- -----------------------------------------------------
  Available   The room is free to book.
  Reserved    A booking exists, but the guest has not checked in.
  Occupied    The guest has checked in.

### Booking Status

-   Reserved → Checked In → Completed
-   Reserved → Cancelled

## Data Storage

The application uses JSON files to store system information, including
user account information and hotel management records.

Keep the JSON data files in the locations expected by the application.
Do not delete or rename these files while using the system, as this may
affect the stored data.

## Notes

-   This application is designed to assist hotel staff with daily hotel
    room management.
-   Payment management supports QR code payment confirmation.
-   Hotel revenue reports calculate revenue from completed bookings.
-   PDF export functions are available for booking history and hotel
    reports.

## Project File Structure

The project is organised into the following Python modules and data files:

```text
Assignment-of-Hotel-Management-System/
│
├── main.py                  # Main file used to start the application
├── config.py                # Shared application configuration
├── login.py                 # Staff login interface
├── dashboard.py             # Main dashboard
├── room_registration.py     # Room registration functions
├── room_availability.py     # Room availability checking
├── guest_booking.py         # Guest booking functions
├── payment.py               # Payment management
├── check_in_out.py          # Guest check-in and check-out
├── hotel_reports.py         # Hotel reports
├── json_store.py            # JSON data handling
├── search_placeholder.py    # Search field helper
├── convert_icon.py          # Icon conversion utility
│
├── RoomsManagement.json     # Room and booking data
├── users.json               # Staff account data
├── payment_qr.png           # Payment QR image (if included)
├── image.png                # Application image asset (if included)
├── download(1).ico           # Application icon
├── download(1).jpeg          # Image asset
├── .gitignore
└── README.md
```

The files shown above are based on the project folder structure in Visual Studio Code. Keep the filenames and spelling consistent with your actual project.

## Important Notes for GitHub

- Keep `main.py`, all required Python modules, JSON data files, and image assets in the correct locations.
- Do not upload the `__pycache__` folder. Python can recreate it when the application runs.
- Check `users.json` before publishing the repository. Do not publish real staff passwords or private information. Use sample or demonstration account data instead.
- Make sure image filenames in the code match the actual filenames in the project folder.

## Project Information

**Course:** AMCS1034 Software Development Fundamentals  
**Project Title:** Hotel Room Management Assistant App  
**Application Name:** Luxe Hotel Room Management Assistant App  
**Development Environment:** Visual Studio Code

---

Developed as a group assignment for AMCS1034 Software Development Fundamentals.
