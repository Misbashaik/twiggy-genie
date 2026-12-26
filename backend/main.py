import uuid
from backend.database import initialize_commerce_tables
from backend.auth import create_access_token, get_current_user
from fastapi import Depends
from backend.models import AddCartItem, ConfirmOrder
from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from math import radians, sin, cos, sqrt, atan2
import json

try:
    from backend.database import (
        get_db,
        get_restaurant_by_id,
        search_restaurants,
        get_restaurant_menu
    )
except ModuleNotFoundError:
    from database import (
        get_db,
        get_restaurant_by_id,
        search_restaurants,
        get_restaurant_menu
    )


app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "API is running successfully"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# 1. Search restaurants
@app.get("/restaurants")
def get_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None
):
    restaurants = search_restaurants(city, cuisine)

    return {
        "total": len(restaurants),
        "restaurants": [dict(r) for r in restaurants]
    }


# 2. Get restaurant details
@app.get("/restaurants/{restaurant_id}")
def restaurant_details(restaurant_id: str):

    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return dict(restaurant)


# 3. Get restaurant menu
@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str):

    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    dishes = get_restaurant_menu(restaurant_id)

    menu = []

    for dish in dishes:
        item = dict(dish)
        item["allergens"] = json.loads(item["allergens"] or "[]")
        item["jain_friendly"] = bool(item["jain_friendly"])
        menu.append(item)

    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant["name"],
        "total_dishes": len(menu),
        "menu": menu
    }


# Calculate distance using Haversine formula
def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = radians(lat1)
    lat2 = radians(lat2)

    dlat = lat2 - lat1
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c


# 4. Calculate delivery ETA
@app.get("/restaurants/{restaurant_id}/eta")
def get_eta(
    restaurant_id: str,
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
    dish_id: Optional[str] = None
):

    restaurant = get_restaurant_by_id(restaurant_id)

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if not restaurant["is_open"]:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )

    if restaurant["lat"] is None or restaurant["lng"] is None:
        raise HTTPException(
            status_code=400,
            detail="Restaurant location unavailable"
        )

    prep_time = 20

    if dish_id:
        conn = get_db()
        try:
            dish = conn.execute(
                """
                SELECT prep_minutes FROM dishes
                WHERE id = ? AND restaurant_id = ?
                """,
                (dish_id, restaurant_id)
            ).fetchone()
        finally:
            conn.close()

        if not dish:
            raise HTTPException(
                status_code=404,
                detail="Dish not found in this restaurant"
            )

        prep_time = dish["prep_minutes"] or 20

    distance = calculate_distance(
        restaurant["lat"],
        restaurant["lng"],
        lat,
        lng
    )

    # Assumed average delivery speed: 20 km/hour
    travel_time = (distance / 20) * 60

    total_eta = round(prep_time + travel_time)

    return {
        "restaurant_id": restaurant_id,
        "distance_km": round(distance, 2),
        "preparation_minutes": prep_time,
        "travel_minutes": round(travel_time),
        "estimated_delivery_minutes": total_eta
    }

# Initialize cart and order tables
initialize_commerce_tables()


# DEMO LOGIN: For hackathon testing only.
# Replace with real registration/login before deployment.
@app.post("/auth/demo-token")
def demo_login(user_id: str = Query(..., min_length=1)):
    return {
        "access_token": create_access_token(user_id),
        "token_type": "bearer"
    }


# Helper: Get authenticated user's cart
def fetch_cart(user_id):
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT c.dish_id, c.restaurant_id, c.quantity,
                   d.name, d.price, d.allergens, d.veg_type,
                   r.name AS restaurant_name
            FROM carts c
            JOIN dishes d ON c.dish_id = d.id
            JOIN restaurants r ON c.restaurant_id = r.id
            WHERE c.user_id = ?
        """, (user_id,)).fetchall()

        items = []
        total = 0

        for row in rows:
            item = dict(row)
            item["allergens"] = json.loads(item["allergens"] or "[]")
            item["subtotal"] = item["price"] * item["quantity"]
            total += item["subtotal"]
            items.append(item)

        return {
            "user_id": user_id,
            "items": items,
            "total": round(total, 2)
        }
    finally:
        conn.close()


# Add dish to cart
@app.post("/cart/items")
def add_to_cart(
    request: AddCartItem,
    user_id: str = Depends(get_current_user)
):
    conn = get_db()

    try:
        dish = conn.execute("""
            SELECT d.id, d.restaurant_id, d.price, r.is_open
            FROM dishes d
            JOIN restaurants r ON d.restaurant_id = r.id
            WHERE d.id = ?
        """, (request.dish_id,)).fetchone()

        if not dish:
            raise HTTPException(404, "Dish not found")

        if not dish["is_open"]:
            raise HTTPException(400, "Restaurant is closed")

        existing = conn.execute("""
            SELECT restaurant_id FROM carts WHERE user_id = ? LIMIT 1
        """, (user_id,)).fetchone()

        if existing and existing["restaurant_id"] != dish["restaurant_id"]:
            raise HTTPException(
                400,
                "Your cart contains dishes from another restaurant. Clear it first."
            )

        conn.execute("""
            INSERT INTO carts (user_id, dish_id, restaurant_id, quantity)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, dish_id)
            DO UPDATE SET quantity = quantity + excluded.quantity
        """, (
            user_id,
            request.dish_id,
            dish["restaurant_id"],
            request.quantity
        ))

        conn.commit()

        return fetch_cart(user_id)

    finally:
        conn.close()


# View cart
@app.get("/cart")
def view_cart(user_id: str = Depends(get_current_user)):
    return fetch_cart(user_id)


# Remove dish from cart
@app.delete("/cart/items/{dish_id}")
def remove_cart_item(
    dish_id: str,
    user_id: str = Depends(get_current_user)
):
    conn = get_db()
    try:
        result = conn.execute("""
            DELETE FROM carts
            WHERE user_id = ? AND dish_id = ?
        """, (user_id, dish_id))

        conn.commit()

        if result.rowcount == 0:
            raise HTTPException(404, "Cart item not found")

        return fetch_cart(user_id)
    finally:
        conn.close()


# Create pending order (does not place the order yet)
@app.post("/orders/checkout")
def checkout(user_id: str = Depends(get_current_user)):
    cart = fetch_cart(user_id)

    if not cart["items"]:
        raise HTTPException(400, "Your cart is empty")

    restaurant_id = cart["items"][0]["restaurant_id"]

    conn = get_db()
    try:
        restaurant = conn.execute("""
            SELECT is_open FROM restaurants WHERE id = ?
        """, (restaurant_id,)).fetchone()

        if not restaurant or not restaurant["is_open"]:
            raise HTTPException(400, "Restaurant is closed")

        order_id = "ORD-" + uuid.uuid4().hex[:10].upper()

        conn.execute("""
            INSERT INTO orders
            (order_id, user_id, restaurant_id, total, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            order_id,
            user_id,
            restaurant_id,
            cart["total"],
            "PENDING_CONFIRMATION"
        ))

        for item in cart["items"]:
            conn.execute("""
                INSERT INTO order_items
                (order_id, dish_id, dish_name, quantity, unit_price)
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                item["dish_id"],
                item["name"],
                item["quantity"],
                item["price"]
            ))

        conn.commit()

        return {
            "message": "Review your order before confirming",
            "order_id": order_id,
            "status": "PENDING_CONFIRMATION",
            "total": cart["total"],
            "items": cart["items"],
            "confirmation_required": True
        }

    finally:
        conn.close()


# Explicit order confirmation
@app.post("/orders/confirm")
def confirm_order(
    request: ConfirmOrder,
    user_id: str = Depends(get_current_user)
):
    conn = get_db()
    try:
        order = conn.execute("""
            SELECT * FROM orders
            WHERE order_id = ? AND user_id = ?
        """, (request.order_id, user_id)).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        if order["status"] != "PENDING_CONFIRMATION":
            raise HTTPException(400, "Order is not awaiting confirmation")

        if not request.confirm:
            conn.execute("""
                UPDATE orders SET status = 'CANCELLED'
                WHERE order_id = ?
            """, (request.order_id,))
            conn.commit()
            return {"message": "Order cancelled", "status": "CANCELLED"}

        restaurant = conn.execute("""
            SELECT is_open FROM restaurants WHERE id = ?
        """, (order["restaurant_id"],)).fetchone()

        if not restaurant or not restaurant["is_open"]:
            raise HTTPException(400, "Restaurant is closed")

        conn.execute("""
            UPDATE orders SET status = 'CONFIRMED'
            WHERE order_id = ?
        """, (request.order_id,))

        conn.execute("""
            DELETE FROM carts WHERE user_id = ?
        """, (user_id,))

        conn.commit()

        return {
            "message": "Order confirmed successfully",
            "order_id": request.order_id,
            "status": "CONFIRMED",
            "total": order["total"]
        }

    finally:
        conn.close()


# View user's orders
@app.get("/orders")
def get_orders(user_id: str = Depends(get_current_user)):
    conn = get_db()
    try:
        orders = conn.execute("""
            SELECT * FROM orders
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()

        return {"orders": [dict(order) for order in orders]}
    finally:
        conn.close()
