# Railway Reservation System

A full-stack web application built with **Python (Flask)**, **MySQL**, **HTML**, and **CSS** that simulates an online railway ticket booking platform with real-time seat management and PNR tracking.

## Features
* **User Authentication:** Secure account registration (`signup.html`), session-based login (`login.html`), and logout functionality.
* **Ticket Booking & Dynamic Seat Allocation:** Search trains by source, destination, and date (`book_ticket.html`), check real-time availability across **1AC, 2AC, 3AC, and Sleeper** classes, calculate fares, and automatically deduct booked seats.
* **Unique PNR Generation:** Generates a random 10-character alphanumeric PNR upon successful reservation (`success.html`).
* **PNR Status Lookup:** Check booked ticket details and passenger information using a PNR number (`ticket_status.html`).
* **Ticket Cancellation & Seat Restoration:** Cancel existing reservations (`cancel_ticket.html`) and automatically restore cancelled seats back to the train's available inventory.

## Project Structure
* **`app.py`** — Main Flask backend containing application routes, session handling, PNR generation, and MySQL database queries.
* **`templates/`** — HTML frontend views (`base.html`, `login.html`, `signup.html`, `dashboard.html`, `book_ticket.html`, `success.html`, `ticket_status.html`, `cancel_ticket.html`).
* **`static/`** — Custom stylesheet (`style.css`) for frontend layout and design.
* **`requirements.txt`** — Python dependencies (`Flask`, `Flask-MySQLdb`, etc.).

## Database Setup (MySQL)
1. Create a MySQL database named **`railwayreservation`**.
2. Create the three required tables:
   * **`user_accounts`** (`name`, `age`, `gender`, `phone`, `username`, `password`)
   * **`available_trains`** (`train_no`, `train_name`, `source`, `destination`, `date`, `ac1`, `ac2`, `ac3`, `sleeper`)
   * **`tickets`** (`pnr`, `username`, `train_no`, `source`, `destination`, `date`, `class`, `passengers`, `total_fare`)
3. Update the MySQL credentials (`MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`) in `app.py` to match your local setup.

## How to Run Locally
1. Clone or download this repository.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure your local MySQL server is running, then start the Flask app:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0` in your web browser.
5.
