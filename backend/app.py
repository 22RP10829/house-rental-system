import os
import sqlite3
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_PATH = os.getenv("DB_PATH", "/data/houses.db")

def db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS houses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                location TEXT NOT NULL,
                rent REAL NOT NULL,
                bedrooms INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Available',
                description TEXT DEFAULT ''
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM houses").fetchone()[0]
        if count == 0:
            conn.executemany(
                """INSERT INTO houses (title, location, rent, bedrooms, status, description)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    ("Modern 2-bedroom apartment", "Kigali, Kicukiro", 350000, 2, "Available", "Bright apartment near public transport."),
                    ("Family house with garden", "Kigali, Kacyiru", 650000, 3, "Available", "Spacious home with parking and a small garden."),
                    ("Studio apartment", "Kigali, Kimironko", 180000, 1, "Rented", "Compact studio suitable for one person.")
                ]
            )

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "house-rental-backend"})

@app.get("/api/houses")
def get_houses():
    with db() as conn:
        rows = conn.execute("SELECT * FROM houses ORDER BY id DESC").fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/houses")
def add_house():
    data = request.get_json(silent=True) or {}
    required = ["title", "location", "rent", "bedrooms"]
    if any(data.get(key) in (None, "") for key in required):
        return jsonify({"error": "title, location, rent and bedrooms are required"}), 400
    try:
        rent = float(data["rent"])
        bedrooms = int(data["bedrooms"])
        if rent < 0 or bedrooms < 0:
            raise ValueError()
    except (TypeError, ValueError):
        return jsonify({"error": "rent and bedrooms must be valid non-negative numbers"}), 400

    status = data.get("status", "Available")
    if status not in ("Available", "Rented"):
        return jsonify({"error": "status must be Available or Rented"}), 400

    with db() as conn:
        cur = conn.execute(
            """INSERT INTO houses (title, location, rent, bedrooms, status, description)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (data["title"].strip(), data["location"].strip(), rent, bedrooms,
             status, data.get("description", "").strip())
        )
        row = conn.execute("SELECT * FROM houses WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201

@app.put("/api/houses/<int:house_id>")
def update_house(house_id):
    data = request.get_json(silent=True) or {}
    fields = ["title", "location", "rent", "bedrooms", "status", "description"]
    with db() as conn:
        existing = conn.execute("SELECT * FROM houses WHERE id = ?", (house_id,)).fetchone()
        if not existing:
            return jsonify({"error": "House not found"}), 404
        values = {field: data.get(field, existing[field]) for field in fields}
        if not values["title"] or not values["location"] or values["status"] not in ("Available", "Rented"):
            return jsonify({"error": "Invalid house details"}), 400
        try:
            values["rent"] = float(values["rent"])
            values["bedrooms"] = int(values["bedrooms"])
            if values["rent"] < 0 or values["bedrooms"] < 0:
                raise ValueError()
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid rent or bedroom count"}), 400
        conn.execute(
            """UPDATE houses SET title=?, location=?, rent=?, bedrooms=?, status=?, description=?
               WHERE id=?""",
            (*[values[f] for f in fields], house_id)
        )
        row = conn.execute("SELECT * FROM houses WHERE id = ?", (house_id,)).fetchone()
    return jsonify(dict(row))

@app.delete("/api/houses/<int:house_id>")
def delete_house(house_id):
    with db() as conn:
        cur = conn.execute("DELETE FROM houses WHERE id = ?", (house_id,))
        if cur.rowcount == 0:
            return jsonify({"error": "House not found"}), 404
    return jsonify({"message": "House deleted successfully"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
