
from pydantic import BaseModel, Field
from typing import Optional, List


# Restaurant response
class RestaurantResponse(BaseModel):
    id: str
    name: str
    city: str
    cuisine: Optional[str] = None
    description: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    rating: Optional[float] = None
    open_hours: Optional[str] = None
    is_open: bool
    price_band: Optional[int] = None


# Dish response
class DishResponse(BaseModel):
    id: str
    restaurant_id: str
    name: str
    veg_type: Optional[str] = None
    jain_friendly: Optional[bool] = None
    spice_level: Optional[int] = None
    allergens: List[str] = []
    price: float
    prep_minutes: Optional[int] = None
    rating: Optional[float] = None


# Add item to cart
class CartItemRequest(BaseModel):
    user_id: str
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


# Checkout request
class CheckoutRequest(BaseModel):
    user_id: str
    restaurant_id: str


# Order confirmation
class OrderConfirmationRequest(BaseModel):
    user_id: str
    order_id: str
    confirm: bool

class AddCartItem(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class ConfirmOrder(BaseModel):
    order_id: str
    confirm: bool
