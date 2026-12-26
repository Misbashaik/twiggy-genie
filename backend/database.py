
import sqlite3
from pathlib import Path

# Locate database from project root
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "genie.db"


def get_db():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_restaurant_by_id(restaurant_id):
    conn = get_db()
    try:
        return conn.execute(
            "SELECT * FROM restaurants WHERE id = ?",
            (restaurant_id,)
        ).fetchone()
    finally:
        conn.close()


def search_restaurants(city=None, cuisine=None):
    conn = get_db()
    try:
        query = "SELECT * FROM restaurants WHERE 1=1"
        params = []

        if city:
            query += " AND LOWER(city) = LOWER(?)"
            params.append(city)

        if cuisine:
            query += " AND LOWER(cuisine) LIKE LOWER(?)"
            params.append(f"%{cuisine}%")

        query += " ORDER BY rating DESC"

        return conn.execute(query, params).fetchall()
    finally:
        conn.close()


def get_restaurant_menu(restaurant_id):
    conn = get_db()
    try:
        return conn.execute(
            """
            SELECT * FROM dishes
            WHERE restaurant_id = ?
            ORDER BY rating DESC
            """,
            (restaurant_id,)
        ).fetchall()
    finally:
        conn.close()

def initialize_commerce_tables():
    conn = get_db()
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS carts (
            user_id TEXT NOT NULL,
            dish_id TEXT NOT NULL,
            restaurant_id TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            PRIMARY KEY (user_id, dish_id),
            FOREIGN KEY (dish_id) REFERENCES dishes(id),
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            restaurant_id TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            dish_id TEXT NOT NULL,
            dish_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
        """)
        conn.commit()
    finally:
        conn.close()
