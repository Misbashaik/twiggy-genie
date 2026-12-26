
import sqlite3
import json
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DB_PATH = DATA_DIR / "genie.db"
RESTAURANTS_PATH = DATA_DIR / "restaurants.json"
DISHES_PATH = DATA_DIR / "dishes.json"


def create_database():

    # Load datasets
    with open(RESTAURANTS_PATH, "r", encoding="utf-8") as file:
        restaurants = json.load(file)

    with open(DISHES_PATH, "r", encoding="utf-8") as file:
        dishes = json.load(file)

    print("Restaurants loaded:", len(restaurants))
    print("Dishes loaded:", len(dishes))

    # Connect to SQLite
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    cursor = conn.cursor()

    try:
        cursor.executescript("""
        CREATE TABLE IF NOT EXISTS restaurants (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            cuisine TEXT,
            description TEXT,
            lat REAL,
            lng REAL,
            rating REAL,
            open_hours TEXT,
            is_open INTEGER NOT NULL,
            price_band INTEGER
        );

        CREATE TABLE IF NOT EXISTS dishes (
            id TEXT PRIMARY KEY,
            restaurant_id TEXT NOT NULL,
            name TEXT NOT NULL,
            veg_type TEXT,
            jain_friendly INTEGER,
            spice_level INTEGER,
            allergens TEXT,
            price REAL NOT NULL,
            prep_minutes INTEGER,
            rating REAL,
            FOREIGN KEY (restaurant_id)
                REFERENCES restaurants(id)
        );

        CREATE INDEX IF NOT EXISTS idx_restaurant_city
        ON restaurants(city);

        CREATE INDEX IF NOT EXISTS idx_restaurant_cuisine
        ON restaurants(cuisine);

        CREATE INDEX IF NOT EXISTS idx_dish_restaurant
        ON dishes(restaurant_id);
        """)

        # Clear old seed data
        cursor.execute("DELETE FROM dishes")
        cursor.execute("DELETE FROM restaurants")

        # Insert restaurants
        for r in restaurants:
            cursor.execute("""
                INSERT INTO restaurants VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                r["id"],
                r["name"],
                r["city"],
                r.get("cuisine"),
                r.get("description"),
                r.get("lat"),
                r.get("lng"),
                r.get("rating"),
                r.get("open_hours"),
                int(r.get("is_open", False)),
                r.get("price_band")
            ))

        # Insert dishes
        for d in dishes:
            cursor.execute("""
                INSERT INTO dishes VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                d["id"],
                d["restaurant_id"],
                d["name"],
                d.get("veg_type"),
                int(d.get("jain_friendly", False)),
                d.get("spice_level"),
                json.dumps(d.get("allergens", [])),
                d["price"],
                d.get("prep_minutes"),
                d.get("rating")
            ))

        conn.commit()

        print("\nDATABASE CREATED SUCCESSFULLY!")

        # Verify counts
        print("\nDATABASE VERIFICATION")

        cursor.execute("SELECT COUNT(*) FROM restaurants")
        print("Restaurants:", cursor.fetchone()[0])

        cursor.execute("SELECT COUNT(*) FROM dishes")
        print("Dishes:", cursor.fetchone()[0])

        cursor.execute("""
            SELECT r.name, d.id, d.name, d.price
            FROM restaurants r
            JOIN dishes d ON r.id = d.restaurant_id
            WHERE r.id = 'R001'
            LIMIT 5
        """)

        print("\nSample restaurant and dishes:")
        for row in cursor.fetchall():
            print(row)

        # Check foreign key integrity
        cursor.execute("PRAGMA foreign_key_check")
        errors = cursor.fetchall()

        if errors:
            print("\nFOREIGN KEY ERRORS:", errors)
        else:
            print("\nForeign key integrity: PASSED")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
