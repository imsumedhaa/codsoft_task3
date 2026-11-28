# BusGo – CodSoft Task 3

A simple bus ticket reservation website made with Python Flask, SQLite, HTML, CSS and JavaScript (CSS and HTML templates). Designed as a small assignment/demo project.

## Features
- Search buses by source, destination and travel date.
- View bus timings, ticket price and remaining seats.
- Select a seat and book a ticket.
- Store passenger and booking information in SQLite.
- View bookings using the passenger email.
- Cancel a booking.

## Run locally

1. Install Python 3.9 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   Windows: `.venv\Scripts\activate`

4. Install Flask:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   python app.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

The SQLite database file `bus_booking.db` is created automatically on first run and sample buses are inserted.

## Demo search

Use:
- From: Kolkata
- To: Durgapur
- Date: 2026-12-01

Other sample routes are also available in the database.

## GitHub upload

```bash
git init
git add .
git commit -m "Add bus ticket reservation system"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/CODSOFT_TASK3.git
git push -u origin main
```

Do not upload the generated `bus_booking.db` file; it is excluded by `.gitignore`. It will be created automatically when the app starts.

## Note about cloud hosting

SQLite is ideal for a small local assignment demo. It is a file-based database and is not suitable for a multi-instance, high-traffic production booking service. This project demonstrates the booking workflow locally; deploying it to a cloud platform with persistent storage would be a separate step.
