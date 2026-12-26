# Twiggy Genie – AI-Powered Food Ordering Assistant

## Overview
Twiggy Genie is an MCP-enabled food ordering assistant built using Python, FastAPI, SQLite, and FastMCP. It enables AI assistants to interact with food delivery services through MCP tools for restaurant discovery, menu retrieval, cart management, and order operations.

## Features
- Search restaurants by city and cuisine.
- Retrieve restaurant menus.
- Add dishes to the shopping cart.
- View cart items and total price.
- Preview orders before confirmation.
- Confirm food orders.
- Track existing orders.
- Cancel pending orders.

## MCP Tools
1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

## Technology Stack
- Python
- FastAPI
- FastMCP (Model Context Protocol)
- SQLite
- HTTPX

## Project Structure
```text
twiggy-genie/
├── backend/
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   ├── mcp_server.py
│   └── models.py
├── data/
│   ├── restaurants.json
│   ├── dishes.json
│   ├── intents.json
│   └── README.md
├── requirements.txt
├── seed_db.py
├── test_db.py
└── inspect_dataset.py
```

## Setup Instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI backend:

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the MCP server in another terminal:

```bash
python -m backend.mcp_server
```

API documentation:

`http://127.0.0.1:8000/docs`

## Testing
The eight MCP tools have been individually tested against the local backend and database.

## Project Scope
This submission demonstrates backend food-ordering functionality and MCP integration. The current version focuses on backend and tool integration rather than a separately deployed frontend.

## Author
**Misbashaik**
