from fastapi import FastAPI, Depends
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisCache
from sqlalchemy.orm import Session
from .database import get_db
import aioredis

app = FastAPI()

REDIS_URL = "redis://localhost:6379"
CACHE_PREFIX = "zomato-cache"
DEFAULT_TTL = 300  # 5 minutes

@app.on_event("startup")
async def startup_event():
    redis = await aioredis.from_url(REDIS_URL)
    FastAPICache.init(RedisCache(redis), prefix=CACHE_PREFIX)

@app.on_event("shutdown")
async def shutdown_event():
    await FastAPICache.clear()

@FastAPICache(namespace="customers", expire=1800, key_builder=lambda *args, **kwargs: f"customer:{kwargs['customer_id']}")
async def get_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    # Customer profile with personalized data
    pass

@FastAPICache(namespace="orders", expire=3600, condition=lambda order_status: order_status == "delivered")
async def get_order_details(order_id: int, db: Session = Depends(get_db)):
    # Order details for completed orders
    pass

@app.on_event("startup")
async def warm_cache():
    # Pre-populate frequently accessed data
    # Popular restaurants, trending menu items
    pass

async def update_restaurant_rating(restaurant_id: int, new_rating: float):
    # Update database
    # Update cache immediately
    await FastAPICache.set(f"restaurants:rating:{restaurant_id}", new_rating, expire=1800)

async def get_popular_items(restaurant_id: int):
    # Try cache first
    cached = await FastAPICache.get(f"analytics:popular:{restaurant_id}")
    if cached:
        return cached

    # Calculate and cache
    popular_items = calculate_popular_items(restaurant_id)
    await FastAPICache.set(f"analytics:popular:{restaurant_id}", popular_items, expire=900)
    return popular_items

@app.task
async def refresh_analytics_cache():
    # Background task to refresh cache before expiration
    pass

async def calculate_popular_items(restaurant_id: int):
    # Logic to calculate popular items
    pass