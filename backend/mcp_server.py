import httpx
from fastmcp import FastMCP
from backend.main import app

mcp = FastMCP.from_fastapi(
    app=app,
    name="Twiggy Genie"
)

@mcp.tool()
def get_menu(restaurant_id: str) -> list:
    """Get the menu of a restaurant."""
    conn = sqlite3.connect("data/genie.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM dishes WHERE restaurant_id = ?",
        (restaurant_id,)
    )
    result = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return result


@mcp.tool()
async def add_to_cart(dish_id: str, quantity: int = 1):
    """Add a dish to the user's cart."""

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        # Get authentication token
        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        # Add dish to cart
        response = await client.post(
            "/cart/items",
            json={
                "dish_id": dish_id,
                "quantity": quantity
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "message": "Dish added successfully",
            "data": response.json()
        }

@mcp.tool()
async def view_cart():
    """View the current user's shopping cart."""

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        response = await client.get(
            "/cart",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "data": response.json()
        }

@mcp.tool()
async def preview_order():
    """Preview the current order before confirmation."""

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        response = await client.post(
            "/orders/checkout",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "data": response.json()
        }


@mcp.tool()
async def place_order(order_id: str, confirm: bool):
    """Confirm an order only when the user approves it."""

    if not confirm:
        return {
            "success": False,
            "message": "Order not confirmed. User approval required."
        }

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        response = await client.post(
            "/orders/confirm",
            json={
                "order_id": order_id,
                "confirm": True
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "data": response.json()
        }

@mcp.tool()
async def track_order():
    """Get the current user's order history and order statuses."""

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        response = await client.get(
            "/orders",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "data": response.json()
        }


@mcp.tool()
async def cancel_order(order_id: str):
    """Cancel an order awaiting confirmation."""

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=15
    ) as client:

        login = await client.post(
            "/auth/demo-token",
            params={"user_id": "U001"}
        )

        if login.status_code != 200:
            return {"success": False, "message": "Login failed"}

        token = login.json()["access_token"]

        response = await client.post(
            "/orders/confirm",
            json={
                "order_id": order_id,
                "confirm": False
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        if response.status_code >= 400:
            return {
                "success": False,
                "message": response.text
            }

        return {
            "success": True,
            "data": response.json()
        }
if __name__ == "__main__":
    
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )

import sqlite3

@mcp.tool()
def search_restaurants(city: str, cuisine: str = "") -> list:
    """Search restaurants by city and optional cuisine."""

    conn = sqlite3.connect("data/genie.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    query = """
        SELECT id, name, city, cuisine, rating, is_open, price_band
        FROM restaurants
        WHERE LOWER(city) = LOWER(?)
        AND is_open = 1
    """

    params = [city]

    if cuisine:
        query += " AND LOWER(cuisine) LIKE LOWER(?)"
        params.append("%" + cuisine + "%")

    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return results

