# Twiggy Genie – Architecture

## System Overview
Twiggy Genie is an MCP-enabled food ordering backend built using Python, FastAPI, FastMCP, and SQLite.

## Architecture Components

### 1. Data Layer
- SQLite database stores restaurant, dish, cart, and order information.
- JSON and CSV files provide restaurant and dish datasets.

### 2. Backend API
- FastAPI exposes REST endpoints for restaurant menus, cart operations, authentication, checkout, order confirmation, and order tracking.

### 3. MCP Integration
- FastMCP exposes eight tools for AI assistants:
  - search_restaurants
  - get_menu
  - add_to_cart
  - view_cart
  - preview_order
  - place_order
  - track_order
  - cancel_order

### 4. Request Flow
1. An AI assistant invokes an MCP tool.
2. The MCP tool processes the request.
3. The tool accesses the database or calls the FastAPI backend.
4. The result is returned to the assistant.

## Technology Stack
Python, FastAPI, FastMCP, SQLite, HTTPX.

## Current Scope
The current implementation focuses on backend APIs, database operations, and MCP tool integration. A separately deployed frontend is not included.
