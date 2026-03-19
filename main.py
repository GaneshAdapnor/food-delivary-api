"""
Food Delivery API - FastAPI Backend
====================================
A production-quality FastAPI backend for a Food Delivery Application.
Implements 20 endpoints covering CRUD, Cart, Orders, Search, Sort, and Pagination.
"""

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

# ─────────────────────────────────────────────────────────────────────────────
# APP INITIALIZATION
# ─────────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="🍕 Food Delivery API",
    description=(
        "A production-quality FastAPI backend for a Food Delivery Application.\n\n"
        "**Features:** CRUD, Cart Management, Order Workflow, Search, Sort, Pagination.\n\n"
        "Built with FastAPI + Pydantic for internship submission."
    ),
    version="1.0.0",
    contact={"name": "Food Delivery API", "url": "https://github.com"},
    license_info={"name": "MIT"},
)

# ─────────────────────────────────────────────────────────────────────────────
# PYDANTIC MODELS
# ─────────────────────────────────────────────────────────────────────────────

class FoodCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="Margherita Pizza")
    price: int = Field(..., gt=0, example=299)
    category: str = Field(..., min_length=2, max_length=50, example="Pizza")
    available: bool = Field(default=True, example=True)

    class Config:
        json_schema_extra = {
            "example": {
                "name": "BBQ Chicken Pizza",
                "price": 349,
                "category": "Pizza",
                "available": True,
            }
        }


class FoodUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    price: Optional[int] = Field(None, gt=0)
    category: Optional[str] = Field(None, min_length=2, max_length=50)
    available: Optional[bool] = None

    class Config:
        json_schema_extra = {
            "example": {
                "price": 320,
                "available": True,
            }
        }


class OrderItem(BaseModel):
    food_id: int = Field(..., gt=0, example=1)
    quantity: int = Field(..., gt=0, le=50, example=2)


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100, example="Arjun Sharma")
    items: List[OrderItem] = Field(..., min_length=1)
    delivery_address: str = Field(..., min_length=5, max_length=200, example="123, MG Road, Bangalore")

    class Config:
        json_schema_extra = {
            "example": {
                "customer_name": "Arjun Sharma",
                "items": [{"food_id": 1, "quantity": 2}, {"food_id": 5, "quantity": 1}],
                "delivery_address": "123, MG Road, Bangalore - 560001",
            }
        }


class CartAddItem(BaseModel):
    food_id: int = Field(..., gt=0, example=3)
    quantity: int = Field(..., gt=0, le=50, example=1)

    class Config:
        json_schema_extra = {"example": {"food_id": 3, "quantity": 2}}


# ─────────────────────────────────────────────────────────────────────────────
# IN-MEMORY DATA STORES
# ─────────────────────────────────────────────────────────────────────────────

foods_db: List[dict] = [
    {"id": 1,  "name": "Margherita Pizza",     "price": 299, "category": "Pizza",    "available": True},
    {"id": 2,  "name": "Pepperoni Pizza",       "price": 349, "category": "Pizza",    "available": True},
    {"id": 3,  "name": "Chicken Burger",        "price": 199, "category": "Burger",   "available": True},
    {"id": 4,  "name": "Veggie Burger",         "price": 149, "category": "Burger",   "available": False},
    {"id": 5,  "name": "Mango Smoothie",        "price": 99,  "category": "Drinks",   "available": True},
    {"id": 6,  "name": "Cold Coffee",           "price": 89,  "category": "Drinks",   "available": True},
    {"id": 7,  "name": "Pasta Alfredo",         "price": 249, "category": "Pasta",    "available": True},
    {"id": 8,  "name": "Spaghetti Bolognese",   "price": 279, "category": "Pasta",    "available": True},
    {"id": 9,  "name": "Caesar Salad",          "price": 179, "category": "Salads",   "available": True},
    {"id": 10, "name": "Chocolate Brownie",     "price": 129, "category": "Desserts", "available": True},
]

cart_db:   List[dict] = []
orders_db: List[dict] = []
food_id_counter: int = 11

# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def find_food(food_id: int) -> dict:
    """Locate a food item by ID; raise HTTP 404 if not found."""
    food = next((f for f in foods_db if f["id"] == food_id), None)
    if food is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food with ID {food_id} not found.",
        )
    return food


def calculate_total(price: int, quantity: int) -> int:
    """Return subtotal for a given price × quantity."""
    return price * quantity


def filter_foods_logic(
    foods: list,
    category: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    available: Optional[bool] = None,
) -> list:
    """Apply category / price range / availability filters to a food list."""
    result = foods[:]
    if category is not None:
        result = [f for f in result if f["category"].lower() == category.strip().lower()]
    if min_price is not None:
        result = [f for f in result if f["price"] >= min_price]
    if max_price is not None:
        result = [f for f in result if f["price"] <= max_price]
    if available is not None:
        result = [f for f in result if f["available"] == available]
    return result


def calculate_cart_total() -> int:
    """Sum all subtotals in the cart to produce the grand total."""
    return sum(item["subtotal"] for item in cart_db)


def generate_order(
    customer_name: str,
    items: list,
    total_price: int,
    delivery_address: str,
) -> dict:
    """Build and return a new order dictionary."""
    return {
        "order_id": str(uuid.uuid4())[:8].upper(),
        "customer_name": customer_name,
        "items": items,
        "total_price": total_price,
        "delivery_address": delivery_address,
        "status": "confirmed",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def success_response(message: str, data=None) -> dict:
    return {"success": True, "message": message, "data": data}


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE GROUP: HOME
# ─────────────────────────────────────────────────────────────────────────────

# ── Endpoint 1 ──────────────────────────────────────────────────────────────
@app.get(
    "/",
    tags=["🏠 Home"],
    summary="Welcome message",
)
def home():
    """Root endpoint — returns a welcome message and basic app info."""
    return success_response(
        message="Welcome to the Food Delivery API!",
        data={
            "app": "Food Delivery API",
            "version": "1.0.0",
            "swagger_docs": "/docs",
            "redoc": "/redoc",
            "total_foods_loaded": len(foods_db),
        },
    )


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE GROUP: FOODS  (fixed routes BEFORE dynamic /{id})
# ─────────────────────────────────────────────────────────────────────────────

# ── Endpoint 2 ──────────────────────────────────────────────────────────────
@app.get("/foods", tags=["🍔 Foods"], summary="Get all food items")
def get_all_foods():
    """Return the complete list of food items."""
    return success_response(
        message=f"Retrieved {len(foods_db)} food item(s).",
        data=foods_db,
    )


# ── Endpoint 3 ──────────────────────────────────────────────────────────────
@app.get("/foods/count", tags=["🍔 Foods"], summary="Get food counts")
def get_food_count():
    """Return total, available, and unavailable food counts."""
    total = len(foods_db)
    available_count = sum(1 for f in foods_db if f["available"])
    return success_response(
        message="Food count retrieved successfully.",
        data={
            "total": total,
            "available": available_count,
            "unavailable": total - available_count,
        },
    )


# ── Endpoint 4 ──────────────────────────────────────────────────────────────
@app.get("/foods/filter", tags=["🍔 Foods"], summary="Filter foods by criteria")
def filter_foods(
    category:  Optional[str] = Query(None, description="e.g. Pizza, Burger, Drinks"),
    min_price: Optional[int] = Query(None, gt=0, description="Minimum price (₹)"),
    max_price: Optional[int] = Query(None, gt=0, description="Maximum price (₹)"),
    available: Optional[bool] = Query(None, description="true = in-stock only"),
):
    """Filter foods by category, price range, and/or availability."""
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_price cannot be greater than max_price.",
        )
    result = filter_foods_logic(foods_db, category, min_price, max_price, available)
    return success_response(
        message=f"Found {len(result)} food(s) matching your filters.",
        data=result,
    )


# ── Endpoint 5 ──────────────────────────────────────────────────────────────
@app.get("/foods/compare", tags=["🍔 Foods"], summary="Compare two food items")
def compare_foods(
    id1: int = Query(..., gt=0, description="First food ID"),
    id2: int = Query(..., gt=0, description="Second food ID"),
):
    """Side-by-side price & category comparison of two foods."""
    if id1 == id2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide two different food IDs.",
        )
    food1 = find_food(id1)
    food2 = find_food(id2)
    cheaper = food1 if food1["price"] <= food2["price"] else food2
    return success_response(
        message="Food comparison completed.",
        data={
            "food_1": food1,
            "food_2": food2,
            "cheaper_option": cheaper["name"],
            "price_difference_INR": abs(food1["price"] - food2["price"]),
        },
    )


# ── Endpoint 6 ──────────────────────────────────────────────────────────────
@app.get("/foods/available", tags=["🍔 Foods"], summary="Get all available foods")
def get_available_foods():
    """Return only food items that are currently in stock."""
    available = [f for f in foods_db if f["available"]]
    return success_response(
        message=f"{len(available)} food item(s) currently available.",
        data=available,
    )


# ── Endpoint 7 ──────────────────────────────────────────────────────────────
@app.get("/foods/search", tags=["🔍 Advanced"], summary="Search foods by name or category")
def search_foods(
    q: str = Query(..., min_length=1, description="Search term (name or category)"),
):
    """Full-text search across food name and category fields."""
    q_lower = q.strip().lower()
    result = [
        f for f in foods_db
        if q_lower in f["name"].lower() or q_lower in f["category"].lower()
    ]
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No foods found matching '{q}'.",
        )
    return success_response(
        message=f"Found {len(result)} result(s) for '{q}'.",
        data=result,
    )


# ── Endpoint 8 ──────────────────────────────────────────────────────────────
@app.get("/foods/sort", tags=["🔍 Advanced"], summary="Sort foods by a field")
def sort_foods(
    by:    str = Query("price", description="Sort field: price | name | category"),
    order: str = Query("asc",   description="Sort order: asc | desc"),
):
    """Return foods sorted by the given field in ascending or descending order."""
    valid_fields = ["price", "name", "category"]
    if by not in valid_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid sort field '{by}'. Choose from: {valid_fields}.",
        )
    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must be 'asc' or 'desc'.",
        )
    sorted_foods = sorted(foods_db, key=lambda f: str(f[by]).lower() if isinstance(f[by], str) else f[by], reverse=(order == "desc"))
    return success_response(
        message=f"Foods sorted by '{by}' ({order}).",
        data=sorted_foods,
    )


# ── Endpoint 9 ──────────────────────────────────────────────────────────────
@app.get("/foods/page", tags=["🔍 Advanced"], summary="Paginate food items")
def paginate_foods(
    page: int = Query(1, gt=0, description="Page number (starts at 1)"),
    size: int = Query(5, gt=0, le=20, description="Items per page (max 20)"),
):
    """Return a single page of food items."""
    total = len(foods_db)
    total_pages = max(1, (total + size - 1) // size)
    if page > total_pages:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Page {page} does not exist. Total pages: {total_pages}.",
        )
    start = (page - 1) * size
    paginated = foods_db[start : start + size]
    return success_response(
        message=f"Page {page} of {total_pages}.",
        data={
            "page": page,
            "size": size,
            "total_items": total,
            "total_pages": total_pages,
            "items": paginated,
        },
    )


# ── Endpoint 10 ─────────────────────────────────────────────────────────────
@app.get("/foods/browse", tags=["🔍 Advanced"], summary="Browse: search + filter + sort + paginate")
def browse_foods(
    q:         Optional[str]  = Query(None, description="Search term"),
    category:  Optional[str]  = Query(None, description="Category filter"),
    min_price: Optional[int]  = Query(None, gt=0, description="Min price (₹)"),
    max_price: Optional[int]  = Query(None, gt=0, description="Max price (₹)"),
    available: Optional[bool] = Query(None, description="Availability filter"),
    sort_by:   str            = Query("price", description="Sort field: price | name | category"),
    order:     str            = Query("asc",   description="asc | desc"),
    page:      int            = Query(1, gt=0, description="Page number"),
    size:      int            = Query(5, gt=0, le=20, description="Items per page"),
):
    """
    Power-search endpoint — combines text search, filtering, sorting, and pagination
    in a single call.
    """
    result = foods_db[:]

    # 1. Text search
    if q is not None:
        q_lower = q.strip().lower()
        result = [f for f in result if q_lower in f["name"].lower() or q_lower in f["category"].lower()]

    # 2. Filters
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_price cannot be greater than max_price.",
        )
    result = filter_foods_logic(result, category, min_price, max_price, available)

    # 3. Sort
    valid_fields = ["price", "name", "category"]
    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid sort field. Choose from: {valid_fields}.",
        )
    result = sorted(
        result,
        key=lambda f: str(f[sort_by]).lower() if isinstance(f[sort_by], str) else f[sort_by],
        reverse=(order == "desc"),
    )

    # 4. Paginate
    total = len(result)
    total_pages = max(1, (total + size - 1) // size) if total > 0 else 1
    start = (page - 1) * size
    paginated = result[start : start + size]

    return success_response(
        message=f"Browse returned {total} item(s) — showing page {page} of {total_pages}.",
        data={
            "page": page,
            "size": size,
            "total_items": total,
            "total_pages": total_pages,
            "items": paginated,
        },
    )


# ── Endpoint 11 ─────────────────────────────────────────────────────────────
# IMPORTANT: dynamic route MUST come after all fixed /foods/* routes
@app.get("/foods/{food_id}", tags=["🍔 Foods"], summary="Get a food item by ID")
def get_food_by_id(food_id: int):
    """Fetch a single food item by its integer ID."""
    food = find_food(food_id)
    return success_response(message="Food retrieved successfully.", data=food)


# ── Endpoint 12 ─────────────────────────────────────────────────────────────
@app.post(
    "/foods",
    status_code=status.HTTP_201_CREATED,
    tags=["🍔 Foods"],
    summary="Add a new food item",
)
def add_food(food: FoodCreate):
    """Create a new food item. Rejects duplicate names (case-insensitive)."""
    global food_id_counter
    if any(f["name"].lower() == food.name.strip().lower() for f in foods_db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A food item named '{food.name}' already exists.",
        )
    new_food = {
        "id": food_id_counter,
        "name": food.name.strip(),
        "price": food.price,
        "category": food.category.strip(),
        "available": food.available,
    }
    foods_db.append(new_food)
    food_id_counter += 1
    return success_response(message="Food item added successfully.", data=new_food)


# ── Endpoint 13 ─────────────────────────────────────────────────────────────
@app.put("/foods/{food_id}", tags=["🍔 Foods"], summary="Update a food item")
def update_food(food_id: int, updates: FoodUpdate):
    """Partially update a food item — supply only the fields you want to change."""
    food = find_food(food_id)

    if updates.name is not None:
        duplicate = any(
            f["name"].lower() == updates.name.strip().lower() and f["id"] != food_id
            for f in foods_db
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Another food item named '{updates.name}' already exists.",
            )
        food["name"] = updates.name.strip()

    if updates.price is not None:
        food["price"] = updates.price

    if updates.category is not None:
        food["category"] = updates.category.strip()

    if updates.available is not None:
        food["available"] = updates.available

    return success_response(message="Food item updated successfully.", data=food)


# ── Endpoint 14 ─────────────────────────────────────────────────────────────
@app.delete("/foods/{food_id}", tags=["🍔 Foods"], summary="Delete a food item")
def delete_food(food_id: int):
    """Permanently remove a food item by ID."""
    food = find_food(food_id)
    foods_db.remove(food)
    return success_response(
        message=f"'{food['name']}' has been deleted successfully.",
        data={"deleted_id": food_id, "deleted_name": food["name"]},
    )


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE GROUP: ORDERS
# ─────────────────────────────────────────────────────────────────────────────

# ── Endpoint 15 ─────────────────────────────────────────────────────────────
@app.get("/orders", tags=["📦 Orders"], summary="Get all orders")
def get_orders():
    """Return all placed orders with full details."""
    return success_response(
        message=f"Retrieved {len(orders_db)} order(s).",
        data=orders_db,
    )


# ── Endpoint 16 ─────────────────────────────────────────────────────────────
@app.post(
    "/orders",
    status_code=status.HTTP_201_CREATED,
    tags=["📦 Orders"],
    summary="Place a new order directly",
)
def create_order(order: OrderCreate):
    """
    Place an order directly (bypassing cart).
    Validates each food ID, checks availability, and calculates the total.
    """
    order_items: List[dict] = []
    total_price = 0

    for item in order.items:
        food = find_food(item.food_id)
        if not food["available"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"'{food['name']}' is currently out of stock and cannot be ordered.",
            )
        subtotal = calculate_total(food["price"], item.quantity)
        total_price += subtotal
        order_items.append(
            {
                "food_id": food["id"],
                "name": food["name"],
                "quantity": item.quantity,
                "unit_price": food["price"],
                "subtotal": subtotal,
            }
        )

    new_order = generate_order(
        order.customer_name, order_items, total_price, order.delivery_address
    )
    orders_db.append(new_order)
    return success_response(message="Order placed successfully!", data=new_order)


# ─────────────────────────────────────────────────────────────────────────────
# ROUTE GROUP: CART  (fixed routes BEFORE dynamic /{food_id})
# ─────────────────────────────────────────────────────────────────────────────

# ── Endpoint 17 ─────────────────────────────────────────────────────────────
@app.post("/cart/add", tags=["🛒 Cart"], summary="Add item to cart")
def add_to_cart(item: CartAddItem):
    """
    Add a food item to the cart.
    If the item already exists, its quantity is incremented (smart upsert).
    """
    food = find_food(item.food_id)
    if not food["available"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"'{food['name']}' is currently out of stock.",
        )

    existing = next((c for c in cart_db if c["food_id"] == item.food_id), None)
    if existing:
        existing["quantity"] += item.quantity
        existing["subtotal"] = calculate_total(existing["unit_price"], existing["quantity"])
        msg = f"Quantity updated for '{food['name']}' in cart."
    else:
        cart_db.append(
            {
                "food_id": food["id"],
                "name": food["name"],
                "quantity": item.quantity,
                "unit_price": food["price"],
                "subtotal": calculate_total(food["price"], item.quantity),
            }
        )
        msg = f"'{food['name']}' added to cart."

    return success_response(
        message=msg,
        data={"cart_items": cart_db, "grand_total_INR": calculate_cart_total()},
    )


# ── Endpoint 18 ─────────────────────────────────────────────────────────────
@app.get("/cart", tags=["🛒 Cart"], summary="View current cart")
def view_cart():
    """Return all items currently in the cart along with the grand total."""
    if not cart_db:
        return success_response(
            message="Your cart is empty.",
            data={"items": [], "grand_total_INR": 0},
        )
    return success_response(
        message=f"{len(cart_db)} item(s) in your cart.",
        data={"items": cart_db, "grand_total_INR": calculate_cart_total()},
    )


# ── Endpoint 19 ─────────────────────────────────────────────────────────────
@app.delete("/cart/{food_id}", tags=["🛒 Cart"], summary="Remove an item from cart")
def remove_from_cart(food_id: int):
    """Remove a specific food item from the cart using its food_id."""
    cart_item = next((c for c in cart_db if c["food_id"] == food_id), None)
    if cart_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food ID {food_id} is not in the cart.",
        )
    cart_db.remove(cart_item)
    return success_response(
        message=f"'{cart_item['name']}' removed from cart.",
        data={"cart_items": cart_db, "grand_total_INR": calculate_cart_total()},
    )


# ── Endpoint 20 ─────────────────────────────────────────────────────────────
@app.post(
    "/cart/checkout",
    status_code=status.HTTP_201_CREATED,
    tags=["🛒 Cart"],
    summary="Checkout cart and place order",
)
def checkout(
    customer_name:    str = Query(..., min_length=2, description="Your full name"),
    delivery_address: str = Query(..., min_length=5, description="Delivery address"),
):
    """
    Convert the current cart into a confirmed order.
    The cart is cleared after a successful checkout.

    **Workflow:** Add items → View cart → Checkout → Order confirmed
    """
    if not cart_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot checkout — your cart is empty.",
        )

    total = calculate_cart_total()
    items_snapshot = [item.copy() for item in cart_db]
    new_order = generate_order(customer_name, items_snapshot, total, delivery_address)
    orders_db.append(new_order)
    cart_db.clear()

    return success_response(
        message="Checkout successful! Your order has been placed.",
        data=new_order,
    )
