from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi_cache import FastAPICache
from fastapi_cache.decorator import cache
from .database import get_db
from .models import Customer, Order, Restaurant
from .analytics import calculate_popular_items

app = FastAPI()

@app.on_event("startup")
async def warm_cache():
    # Pre-populate frequently accessed data
    # Popular restaurants, trending menu items
    pass

@cache(namespace="customers", expire=1800, key_builder=lambda *args, **kwargs: f"customer:{kwargs['customer_id']}")
async def get_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    # Customer profile with personalized data
    return db.query(Customer).filter(Customer.id == customer_id).first()

@cache(namespace="orders", expire=3600, condition=lambda order_status: order_status == "delivered")
async def get_order_details(order_id: int, db: Session = Depends(get_db)):
    # Get order details
    return db.query(Order).filter(Order.id == order_id).first()

@cache(namespace="analytics:popular", expire=900)
async def get_popular_items(restaurant_id: int):
    # Try cache first
    cached = await FastAPICache.get(f"analytics:popular:{restaurant_id}")
    if cached:
        return cached

    # Calculate and cache
    popular_items = calculate_popular_items(restaurant_id)
    await FastAPICache.set(f"analytics:popular:{restaurant_id}", popular_items, expire=900)
    return popular_items

async def update_restaurant_rating(restaurant_id: int, new_rating: float):
    # Update database
    # Update cache immediately
    await FastAPICache.set(f"restaurants:rating:{restaurant_id}", new_rating, expire=1800)

@app.task
async def refresh_analytics_cache():
    # Background task to refresh high-priority caches before they expire
    pass

@app.get("/customers/{customer_id}")
async def read_customer(customer_id: int, db: Session = Depends(get_db)):
    return await get_customer_profile(customer_id, db)

@app.get("/orders/{order_id}")
async def read_order(order_id: int, db: Session = Depends(get_db)):
    return await get_order_details(order_id, db)

@app.get("/restaurants/{restaurant_id}/popular-items")
async def read_popular_items(restaurant_id: int):
    return await get_popular_items(restaurant_id)