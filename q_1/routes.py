from fastapi import FastAPI, HTTPException, Depends
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from pydantic import BaseModel
from typing import List
import redis

app = FastAPI()

# Redis configuration
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Sample data structure for restaurant
class Restaurant(BaseModel):
    id: int
    name: str
    cuisine: str
    active: bool

# In-memory storage for restaurants
restaurants_db = []

# Initialize cache
@app.on_event("startup")
async def startup():
    FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

# Create sample restaurants for testing
@app.post("/demo/sample-data")
async def create_sample_data():
    sample_restaurants = [
        Restaurant(id=1, name="Pizza Place", cuisine="Italian", active=True),
        Restaurant(id=2, name="Sushi Spot", cuisine="Japanese", active=True),
        Restaurant(id=3, name="Burger Joint", cuisine="American", active=False),
    ]
    restaurants_db.extend(sample_restaurants)
    return {"message": "Sample data created"}

# Get all restaurants with caching
@app.get("/restaurants", response_model=List[Restaurant])
@cache(namespace="restaurants", expire=300)
async def get_restaurants():
    return restaurants_db

# Get individual restaurant with caching
@app.get("/restaurants/{restaurant_id}", response_model=Restaurant)
@cache(namespace="restaurants", expire=600)
async def get_restaurant(restaurant_id: int):
    restaurant = next((r for r in restaurants_db if r.id == restaurant_id), None)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

# Clear entire cache
@app.delete("/cache/clear")
async def clear_cache():
    await FastAPICache.clear()
    return {"message": "Cache cleared"}

# Clear restaurant-related caches
@app.delete("/cache/clear/restaurants")
async def clear_restaurant_cache():
    await FastAPICache.clear(namespace="restaurants")
    return {"message": "Restaurant cache cleared"}

# View cache statistics
@app.get("/cache/stats")
async def cache_stats():
    keys = redis_client.keys()
    return {"cache_keys": keys, "total_keys": len(keys)}

# Demonstrate cache performance
@app.get("/demo/cache-test/{restaurant_id}")
async def cache_test(restaurant_id: int):
    restaurant = await get_restaurant(restaurant_id)
    return {"restaurant": restaurant, "cache_status": "CACHE HIT" if restaurant else "CACHE MISS"}