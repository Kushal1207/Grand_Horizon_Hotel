import os
import sqlite3
import pandas as pd
from flask import Flask, render_template, request, redirect, send_from_directory

app = Flask(__name__)
app.secret_key = 'grand_horizon'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'Dataset'))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'Usecases', 'Hotel.db'))
GRAPH_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'Graphs'))

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'uploads'), exist_ok=True)

def connect_db():
    return sqlite3.connect(DB_PATH)
def create_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS SlotBookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guest_name TEXT, phone TEXT, email TEXT,
                property_code TEXT, checkin_date TEXT, checkout_date TEXT,
                room_type_code TEXT, adults INTEGER, children INTEGER,
                rooms INTEGER, special_requests TEXT)""")

def load_data():
    files = {'Property': 'hotel_property_info.csv',
        'Rooms': 'room_type_codes.csv',
        'Channel': 'booking_channel_info.csv',
        'Market': 'city_market_info.csv',
        'Loyalty': 'loyalty_tier_info.csv'}

    with connect_db() as conn:
        for table, filename in files.items():
            pd.read_csv(os.path.join(DATA_DIR, filename)).to_sql(
                table, conn, if_exists='replace', index=False)

@app.route('/')
def dashboard():
    with connect_db() as conn:
        total, revenue, cancelled, rating = conn.execute("""
            SELECT COUNT(*), SUM(total_amount),AVG(cancelled) * 100,
            AVG(rating) FROM Bookings""").fetchone()

        properties = pd.read_sql("""
            SELECT p.PROPERTY_NAME AS name, p.CITY AS branch,
                   SUM(b.total_amount) AS revenue, COUNT(*) AS bookings
            FROM Bookings b
            JOIN Property p ON b.property_code = p.PROPERTY_CODE
            GROUP BY p.PROPERTY_CODE
            ORDER BY revenue DESC LIMIT 10""", conn)

        rooms = pd.read_sql("""
            SELECT r.ROOM_CATEGORY AS name, SUM(b.total_amount) AS revenue
            FROM Bookings b
            JOIN Rooms r ON b.room_type_code = r.ROOM_TYPE_CODE
            GROUP BY r.ROOM_CATEGORY
            ORDER BY revenue DESC LIMIT 5""", conn)

        recent = pd.read_sql("""
            SELECT b.booking_id, p.PROPERTY_NAME AS property,
                   r.ROOM_CATEGORY AS room_type, b.checkin_date,
                   b.checkout_date, b.total_amount
            FROM Bookings b
            JOIN Property p ON b.property_code = p.PROPERTY_CODE
            JOIN Rooms r ON b.room_type_code = r.ROOM_TYPE_CODE
            ORDER BY b.booking_date DESC LIMIT 10 """, conn)

    return render_template('index.html', total=total, revenue=revenue,
        cancelled=cancelled, rating=rating,
        properties=properties, rooms=rooms, recent=recent)

@app.route('/reports')
def reports():
    graphs = os.listdir(GRAPH_DIR) if os.path.exists(GRAPH_DIR) else []
    return render_template('reports.html', graphs=graphs)

@app.route('/graph/<path:filename>')
def graph_image(filename):
    return send_from_directory(GRAPH_DIR, filename)

@app.route('/bookings', methods=['GET', 'POST'])
def bookings():
    with connect_db() as conn:
        conn.row_factory = sqlite3.Row
        columns = {
            row['name'] for row in
            conn.execute("PRAGMA table_info(SlotBookings)")
        }
        request_col = ('special_requests_desc'
            if 'special_requests_desc' in columns
            else 'special_requests')

        if request.method == 'POST':
            data = (request.form.get('guest_name', ''),
                request.form.get('phone', ''),request.form.get('email', ''),
                request.form.get('property_code', ''),request.form.get('checkin_date', ''),
                request.form.get('checkout_date', ''),request.form.get('room_type_code', ''),
                request.form.get('adults', 1),request.form.get('children', 0),
                request.form.get('rooms', 1),request.form.get('special_requests_desc', '')
            )

            bid = request.form.get('booking_id')
            if bid:
                conn.execute(f"""
                    UPDATE SlotBookings SET
                    guest_name=?, phone=?, email=?, property_code=?,
                    checkin_date=?, checkout_date=?, room_type_code=?,
                    adults=?, children=?, rooms=?, "{request_col}"=?
                    WHERE id=? """, data + (bid,))
            else:
                conn.execute(f"""INSERT INTO SlotBookings
                    (guest_name, phone, email, property_code,
                     checkin_date, checkout_date, room_type_code,
                     adults, children, rooms, "{request_col}")
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", data)
            return redirect('/bookings')

        records = [dict(row) for row in conn.execute("SELECT * FROM SlotBookings ORDER BY id DESC")]
        properties = [dict(row) for row in conn.execute("SELECT * FROM Property")]
        rooms = [dict(row) for row in conn.execute("SELECT * FROM Rooms")]

    return render_template('bookings.html', bookings=records,
        properties=properties, rooms=rooms)

@app.route('/booking/delete/<int:bid>')
def delete_booking(bid):
    with connect_db() as conn:
        conn.execute("DELETE FROM SlotBookings WHERE id=?", (bid,))
    return redirect('/bookings')

if __name__ == '__main__':
    create_table()
    load_data()
    app.run(debug=True)
