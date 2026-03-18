from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI()

# ══ MODELS ════════════════════════════════════════
class OrderRequest(BaseModel):
    customer_name: str = Field(..., min_length=2)
    product_id: int
    quantity: int
    delivery_address: str

# ══ DATA ══════════════════════════════════════════
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery", "in_stock": True},
    {"id": 3, "name": "USB Hub", "price": 799, "category": "Electronics", "in_stock": False},
    {"id": 4, "name": "Pen Set", "price": 49, "category": "Stationery", "in_stock": True},
]

orders = []
order_counter = 1

# ══ HELPERS ═══════════════════════════════════════
def find_product(product_id):
    for p in products:
        if p["id"] == product_id:
            return p
    return None

# ══ DAY 6 EXISTING ENDPOINTS ═══════════════════════

# SEARCH
@app.get("/products/search")
def search_products(keyword: str = Query(...)):
    results = [p for p in products if keyword.lower() in p["name"].lower()]
    
    if not results:
        return {"message": f"No products found for: {keyword}", "results": []}
    
    return {"keyword": keyword, "total_found": len(results), "results": results}


# SORT
@app.get("/products/sort")
def sort_products(
    sort_by: str = Query("price"),
    order: str = Query("asc")
):
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}
    
    reverse = (order == "desc")
    sorted_products = sorted(products, key=lambda p: p[sort_by], reverse=reverse)

    return {"sort_by": sort_by, "order": order, "products": sorted_products}


# PAGINATION
@app.get("/products/page")
def get_products_page(
    page: int = Query(1, ge=1),
    limit: int = Query(2, ge=1)
):
    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "limit": limit,
        "total": len(products),
        "total_pages": -(-len(products) // limit),
        "products": products[start:end]
    }


# ══ Q4 — SEARCH ORDERS ════════════════════════════
@app.get("/orders/search")
def search_orders(customer_name: str = Query(...)):
    results = [
        o for o in orders
        if customer_name.lower() in o["customer_name"].lower()
    ]

    if not results:
        return {"message": f"No orders found for: {customer_name}"}

    return {
        "customer_name": customer_name,
        "total_found": len(results),
        "orders": results
    }


# ══ Q5 — SORT BY CATEGORY + PRICE ═════════════════
@app.get("/products/sort-by-category")
def sort_by_category():
    result = sorted(products, key=lambda p: (p["category"], p["price"]))
    return {"products": result, "total": len(result)}


# ══ Q6 — BROWSE (SEARCH + SORT + PAGINATION) ═════
@app.get("/products/browse")
def browse_products(
    keyword: str = Query(None),
    sort_by: str = Query("price"),
    order: str = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1)
):
    result = products

    # SEARCH
    if keyword:
        result = [p for p in result if keyword.lower() in p["name"].lower()]

    # SORT
    if sort_by in ["price", "name"]:
        result = sorted(result, key=lambda p: p[sort_by], reverse=(order == "desc"))

    # PAGINATION
    total = len(result)
    start = (page - 1) * limit
    paged = result[start:start + limit]

    return {
        "keyword": keyword,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total_found": total,
        "total_pages": -(-total // limit),
        "products": paged
    }


# ══ BONUS — ORDERS PAGINATION ═════════════════════
@app.get("/orders/page")
def orders_page(
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1)
):
    start = (page - 1) * limit

    return {
        "page": page,
        "limit": limit,
        "total": len(orders),
        "total_pages": -(-len(orders) // limit),
        "orders": orders[start:start + limit]
    }


# ══ OPTIONAL (FOR TESTING ORDERS) ═════════════════
@app.post("/orders")
def place_order(order: OrderRequest):
    global order_counter

    product = find_product(order.product_id)
    if not product:
        return {"error": "Product not found"}

    new_order = {
        "order_id": order_counter,
        "customer_name": order.customer_name,
        "product": product["name"],
        "quantity": order.quantity,
        "delivery_address": order.delivery_address
    }

    orders.append(new_order)
    order_counter += 1

    return {"message": "Order placed", "order": new_order}