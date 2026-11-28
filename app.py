from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "codsoft-task3-demo-key"
DB_PATH = Path(__file__).with_name("bus_booking.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def setup_database():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS buses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bus_name TEXT NOT NULL,
                source TEXT NOT NULL,
                destination TEXT NOT NULL,
                travel_date TEXT NOT NULL,
                departure TEXT NOT NULL,
                arrival TEXT NOT NULL,
                price INTEGER NOT NULL,
                total_seats INTEGER NOT NULL DEFAULT 30
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                passenger_name TEXT NOT NULL,
                email TEXT NOT NULL,
                bus_id INTEGER NOT NULL,
                seat_number INTEGER NOT NULL,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (bus_id) REFERENCES buses(id),
                UNIQUE(bus_id, seat_number)
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM buses").fetchone()[0]
        if count == 0:
            sample_buses = [
                ("GreenLine Travels", "Kolkata", "Durgapur", "2026-12-01", "07:00 AM", "10:30 AM", 450, 30),
                ("Royal Express", "Kolkata", "Durgapur", "2026-12-01", "09:00 AM", "12:15 PM", 550, 30),
                ("CityRide Bus", "Kolkata", "Asansol", "2026-12-01", "08:30 AM", "12:00 PM", 500, 30),
                ("GreenLine Travels", "Durgapur", "Kolkata", "2026-12-01", "05:00 PM", "08:30 PM", 450, 30),
            ]
            db.executemany("""
                INSERT INTO buses
                (bus_name, source, destination, travel_date, departure, arrival, price, total_seats)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, sample_buses)

@app.route("/")
def index():
    source = request.args.get("source", "").strip()
    destination = request.args.get("destination", "").strip()
    travel_date = request.args.get("travel_date", "").strip()
    buses = []
    if source and destination and travel_date:
        with get_db() as db:
            buses = db.execute("""
                SELECT b.*,
                b.total_seats - (SELECT COUNT(*) FROM bookings bk WHERE bk.bus_id = b.id) AS available_seats
                FROM buses b
                WHERE LOWER(b.source) = LOWER(?)
                  AND LOWER(b.destination) = LOWER(?)
                  AND b.travel_date = ?
                ORDER BY b.departure
            """, (source, destination, travel_date)).fetchall()
    return render_template("index.html", buses=buses, source=source,
                           destination=destination, travel_date=travel_date)

@app.route("/book/<int:bus_id>", methods=["GET", "POST"])
def book(bus_id):
    with get_db() as db:
        bus = db.execute("""
            SELECT b.*,
            b.total_seats - (SELECT COUNT(*) FROM bookings bk WHERE bk.bus_id = b.id) AS available_seats
            FROM buses b WHERE b.id = ?
        """, (bus_id,)).fetchone()
        if bus is None:
            flash("Bus not found.")
            return redirect(url_for("index"))

        booked = db.execute("SELECT seat_number FROM bookings WHERE bus_id = ?", (bus_id,)).fetchall()
        booked_seats = [row["seat_number"] for row in booked]

        if request.method == "POST":
            name = request.form.get("passenger_name", "").strip()
            email = request.form.get("email", "").strip()
            seat = request.form.get("seat_number", "").strip()
            if not name or not email or not seat:
                flash("Please fill in all fields.")
            else:
                try:
                    seat_number = int(seat)
                    if seat_number < 1 or seat_number > bus["total_seats"]:
                        raise ValueError
                    db.execute("""
                        INSERT INTO bookings (passenger_name, email, bus_id, seat_number)
                        VALUES (?, ?, ?, ?)
                    """, (name, email, bus_id, seat_number))
                    db.commit()
                    flash("Ticket booked successfully!")
                    return redirect(url_for("my_bookings", email=email))
                except ValueError:
                    flash("Please select a valid seat.")
                except sqlite3.IntegrityError:
                    flash("That seat has already been booked. Please choose another seat.")
        return render_template("book.html", bus=bus, booked_seats=booked_seats)

@app.route("/my-bookings", methods=["GET", "POST"])
def my_bookings():
    email = request.values.get("email", "").strip()
    bookings = []
    if email:
        with get_db() as db:
            bookings = db.execute("""
                SELECT bk.*, b.bus_name, b.source, b.destination, b.travel_date,
                       b.departure, b.arrival, b.price
                FROM bookings bk JOIN buses b ON b.id = bk.bus_id
                WHERE LOWER(bk.email) = LOWER(?)
                ORDER BY bk.booking_date DESC
            """, (email,)).fetchall()
    return render_template("my_bookings.html", bookings=bookings, email=email)

@app.post("/cancel/<int:booking_id>")
def cancel_booking(booking_id):
    email = request.form.get("email", "")
    with get_db() as db:
        db.execute("DELETE FROM bookings WHERE id = ? AND LOWER(email) = LOWER(?)",
                   (booking_id, email))
        db.commit()
    flash("Booking cancelled (if the booking belonged to that email).")
    return redirect(url_for("my_bookings", email=email))

if __name__ == "__main__":
    setup_database()
    app.run(debug=True)
