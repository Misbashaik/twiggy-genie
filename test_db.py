
import sqlite3

conn = sqlite3.connect("data/genie.db")
cursor = conn.cursor()

# Test restaurant ID
cursor.execute(
    "SELECT id, name FROM restaurants WHERE id = ?",
    ("R001",)
)
print("Restaurant:", cursor.fetchall())

# Test dish ID
cursor.execute(
    "SELECT id, name, restaurant_id FROM dishes WHERE id = ?",
    ("D0001",)
)
print("Dish:", cursor.fetchall())

conn.close()
