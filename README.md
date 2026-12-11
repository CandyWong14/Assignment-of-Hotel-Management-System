# Luxe Hotel Management System

A desktop hotel management application built with Python and Tkinter. It provides staff with a single place to manage rooms, guest bookings, check-ins and check-outs, payments, and hotel reports.

## Features

- **Dashboard** - View an overview of hotel operations.
- **Room Registration** - Add and manage room information.
- **Room Availability** - Review room availability and status.
- **Guest Booking** - Create and update reservations.
- **Payment Management** - Review booking balances, see the amount due before confirming payment, record the full room charge based on the booked nights (no deposit), and save receipts as PDF for paid bookings in Payment History.
- **Check-in & Check-out** - Process arrivals, departures, and reservation cancellations.
- **Booking History PDF** - Export the visible booking history, including active search results, to a PDF.
- **Hotel Reports** - View daily, monthly, or yearly operational summaries and export reports to PDF.
- **Staff login** - Load staff accounts from `users.json`.

## Requirements

- Python 3
- Tkinter (included with most standard Python installations)
- `tkcalendar`
- `reportlab`

Install the third-party packages from a terminal:

```powershell
py -m pip install tkcalendar reportlab
```

`Pillow` is only required if you want to run the optional `convert_icon.py` utility:

```powershell
py -m pip install Pillow
```

## Run the application

Open a terminal in the project folder and run:

```powershell
py main.py
```

Sign in using an account configured in `users.json`. The application opens the hotel management dashboard after a successful login.

## Data and payment QR

- Booking and room data are stored in `RoomsManagement.json` in the project folder. If the file does not exist, the application creates it with empty room and booking lists.
- Staff accounts are read from `users.json`. Keep this file private and do not use real or reused passwords; this project stores passwords as plain text.
- To display a payment QR code, place the hotel's PNG image in the project folder and name it `payment_qr.png`. Staff can then open a booking's payment details and manually record received payments.

## Project files

- `main.py` - Application entry point and main window.
- `login.py` - Staff login.
- `dashboard.py` - Dashboard.
- `room_registration.py` and `room_availability.py` - Room management.
- `guest_booking.py` - Reservation creation and updates.
- `payment.py` - Booking payments and QR display.
- `check_in_out.py` - Check-in, check-out, booking history, and booking history PDF export.
- `hotel_reports.py` - Operational reports and PDF export.
- `json_store.py` - JSON data persistence.
- `config.py` - Shared paths and UI configuration.
