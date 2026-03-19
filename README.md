# 🍕 Food Delivery API — FastAPI Backend

A **production-quality REST API** for a Food Delivery Application built with **FastAPI** and **Pydantic**.
Implements **20 endpoints** covering full CRUD, smart cart management, order workflow, and advanced search/sort/pagination.

> Built as an internship-submission project demonstrating real-world FastAPI skills.

---

## 🚀 Features

| Category | What's included |
|---|---|
| **Foods CRUD** | Create, Read, Update, Delete food items |
| **Smart Cart** | Add / view / remove items; auto-updates quantity on duplicate |
| **Order Workflow** | Cart → Checkout → Confirmed Order with timestamp |
| **Advanced Search** | Full-text search across name & category |
| **Filter** | Filter by category, price range, availability |
| **Sort** | Sort by price, name, or category (asc/desc) |
| **Pagination** | Page-based results with total-pages metadata |
| **Power Browse** | Combined search + filter + sort + paginate in one call |
| **Error Handling** | HTTP 400 / 404 / 422 with descriptive messages |
| **Standard Responses** | Every endpoint returns `{success, message, data}` |

---

## 📁 Folder Structure

```
FastAPI Project/
├── main.py            ← All 20 endpoints + helper functions
├── requirements.txt   ← Dependencies
├── README.md          ← This file
└── screenshots/       ← Swagger UI screenshots (add after running)
    ├── Q1_home.png
    ├── Q2_get_all_foods.png
    ├── Q3_get_food_by_id.png
    ├── Q4_food_count.png
    ├── Q5_filter_foods.png
    ├── Q6_create_order.png
    ├── Q7_get_orders.png
    ├── Q8_compare_foods.png
    ├── Q9_available_foods.png
    ├── Q10_add_food.png
    ├── Q11_update_food.png
    ├── Q12_delete_food.png
    ├── Q13_add_to_cart.png
    ├── Q14_view_cart.png
    ├── Q15_remove_from_cart.png
    ├── Q16_checkout.png
    ├── Q17_search.png
    ├── Q18_sort.png
    ├── Q19_pagination.png
    └── Q20_browse.png
```

---

## ⚙️ How to Run

### 1. Clone / download the project

```bash
git clone https://github.com/<your-username>/food-delivery-api.git
cd food-delivery-api
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the server

```bash
uvicorn main:app --reload
```

### 5. Open Swagger UI

```
http://127.0.0.1:8000/docs
```

---

## 📌 API Endpoints — Full Reference (20 Endpoints)

### 🏠 Home

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 1 | GET | `/` | Welcome message & app info |

### 🍔 Foods

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 2 | GET | `/foods` | Get all food items |
| 3 | GET | `/foods/count` | Total / available / unavailable counts |
| 4 | GET | `/foods/filter` | Filter by category, price range, availability |
| 5 | GET | `/foods/compare?id1=1&id2=2` | Compare two foods side-by-side |
| 6 | GET | `/foods/available` | Only in-stock foods |
| 11 | GET | `/foods/{id}` | Get a single food by ID |
| 12 | POST | `/foods` | Add a new food item (201 Created) |
| 13 | PUT | `/foods/{id}` | Partially update a food item |
| 14 | DELETE | `/foods/{id}` | Delete a food item |

### 🔍 Advanced Search & Browse

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 7 | GET | `/foods/search?q=pizza` | Full-text search (name + category) |
| 8 | GET | `/foods/sort?by=price&order=asc` | Sort foods by any field |
| 9 | GET | `/foods/page?page=1&size=5` | Paginate food listing |
| 10 | GET | `/foods/browse` | Combined search + filter + sort + paginate |

### 📦 Orders

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 15 | GET | `/orders` | Get all orders |
| 16 | POST | `/orders` | Place order directly (with Pydantic validation) |

### 🛒 Cart

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 17 | POST | `/cart/add` | Add item to cart (smart upsert) |
| 18 | GET | `/cart` | View cart with grand total |
| 19 | DELETE | `/cart/{food_id}` | Remove item from cart |
| 20 | POST | `/cart/checkout` | Checkout cart → create confirmed order |

---

## 📊 Data Models

### Food
```json
{
  "id": 1,
  "name": "Margherita Pizza",
  "price": 299,
  "category": "Pizza",
  "available": true
}
```

### Cart Item
```json
{
  "food_id": 1,
  "name": "Margherita Pizza",
  "quantity": 2,
  "unit_price": 299,
  "subtotal": 598
}
```

### Order
```json
{
  "order_id": "A1B2C3D4",
  "customer_name": "Arjun Sharma",
  "items": [...],
  "total_price": 896,
  "delivery_address": "123, MG Road, Bangalore",
  "status": "confirmed",
  "created_at": "2026-03-20 14:35:00"
}
```

### Standard API Response
```json
{
  "success": true,
  "message": "Food retrieved successfully.",
  "data": { ... }
}
```

---

## 🧠 Helper Functions

| Function | Purpose |
|---|---|
| `find_food(food_id)` | Locate food by ID or raise HTTP 404 |
| `calculate_total(price, quantity)` | Return price × quantity |
| `filter_foods_logic(...)` | Apply category / price / availability filters |
| `calculate_cart_total()` | Sum all subtotals in the cart |
| `generate_order(...)` | Build a new order dict with UUID and timestamp |
| `success_response(message, data)` | Standardize all API responses |

---

## ⚡ Error Handling

| Status Code | When it occurs |
|---|---|
| `200 OK` | Successful GET / PUT / DELETE |
| `201 Created` | POST /foods, POST /orders, POST /cart/checkout |
| `400 Bad Request` | Duplicate food, out-of-stock item, empty cart, invalid price range |
| `404 Not Found` | Unknown food ID, item not in cart, page out of range |
| `422 Unprocessable Entity` | Pydantic validation failure (missing/wrong-type fields) |

---

## 🔄 Cart → Order Workflow

```
1. POST /cart/add        → Add food items to cart
2. GET  /cart            → Review cart & grand total
3. DELETE /cart/{id}     → Remove unwanted items (optional)
4. POST /cart/checkout   → Convert cart → confirmed order (cart cleared)
5. GET  /orders          → View all placed orders
```

---

## 📸 Screenshots

> After running the project, test every endpoint in Swagger UI (`/docs`) and save screenshots to the `screenshots/` folder.

| Endpoint | Screenshot |
|---|---|
| GET `/` | `screenshots/Q1_home.png` |
| GET `/foods` | `screenshots/Q2_get_all_foods.png` |
| GET `/foods/{id}` | `screenshots/Q3_get_food_by_id.png` |
| GET `/foods/count` | `screenshots/Q4_food_count.png` |
| GET `/foods/filter` | `screenshots/Q5_filter_foods.png` |
| POST `/orders` | `screenshots/Q6_create_order.png` |
| GET `/orders` | `screenshots/Q7_get_orders.png` |
| GET `/foods/compare` | `screenshots/Q8_compare_foods.png` |
| GET `/foods/available` | `screenshots/Q9_available_foods.png` |
| POST `/foods` | `screenshots/Q10_add_food.png` |
| PUT `/foods/{id}` | `screenshots/Q11_update_food.png` |
| DELETE `/foods/{id}` | `screenshots/Q12_delete_food.png` |
| POST `/cart/add` | `screenshots/Q13_add_to_cart.png` |
| GET `/cart` | `screenshots/Q14_view_cart.png` |
| DELETE `/cart/{id}` | `screenshots/Q15_remove_from_cart.png` |
| POST `/cart/checkout` | `screenshots/Q16_checkout.png` |
| GET `/foods/search` | `screenshots/Q17_search.png` |
| GET `/foods/sort` | `screenshots/Q18_sort.png` |
| GET `/foods/page` | `screenshots/Q19_pagination.png` |
| GET `/foods/browse` | `screenshots/Q20_browse.png` |

---

## 🛠️ Tech Stack

- **[FastAPI](https://fastapi.tiangolo.com/)** — Modern, high-performance web framework
- **[Pydantic v2](https://docs.pydantic.dev/)** — Data validation and serialization
- **[Uvicorn](https://www.uvicorn.org/)** — ASGI server for development and production

---

## 👤 Author

Built for internship submission demonstrating production-level FastAPI skills.

- 20 fully working endpoints
- Consistent JSON response structure
- Smart cart with upsert logic
- Real-world order tracking workflow
- Swagger UI ready out of the box

---

## 📄 License

MIT License — free to use and modify.
