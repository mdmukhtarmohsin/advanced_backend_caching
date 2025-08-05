from fastapi import FastAPI, HTTPException
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from pydantic import BaseModel
import redis
import time

app = FastAPI()

# Redis configuration
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

# Initialize Redis client
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)

# Initialize FastAPI Cache with Redis backend
@app.on_event("startup")
async def startup():
    FastAPICache.init(RedisBackend(redis_client), prefix="cache")

# Sample data model for restaurant
class Restaurant(BaseModel):
    id: int
    name: str
    cuisine: str
    active: bool

# In-memory storage for restaurants
restaurants_db = {}

# Cache statistics endpoint
@app.get("/cache/stats")
async def get_cache_stats():
    keys = redis_client.keys()
    return {"cache_keys": keys, "total_keys": len(keys)}

# Clear entire cache
@app.delete("/cache/clear")
async def clear_cache():
    redis_client.flushdb()
    return {"message": "Cache cleared"}

# Clear restaurant-related caches
@app.delete("/cache/clear/restaurants")
async def clear_restaurant_cache():
    keys = redis_client.keys("cache:restaurants:*")
    for key in keys:
        redis_client.delete(key)
    return {"message": "Restaurant cache cleared"}

# Cache test endpoint
@app.get("/demo/cache-test/{restaurant_id}")
@cache(namespace="restaurants", expire=600)
async def get_restaurant(restaurant_id: int):
    start_time = time.time()
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurant = restaurants_db[restaurant_id]
    response_time = time.time() - start_time
    return {"restaurant": restaurant, "response_time": response_time}

# Sample data creation endpoint
@app.post("/demo/sample-data")
async def create_sample_restaurants(restaurants: list[Restaurant]):
    for restaurant in restaurants:
        restaurants_db[restaurant.id] = restaurant
    return {"message": "Sample restaurants created", "total": len(restaurants)}

# Cache restaurant list endpoint
@app.get("/restaurants")
@cache(namespace="restaurants", expire=300)
async def get_restaurants():
    start_time = time.time()
    response_time = time.time() - start_time
    return {"restaurants": list(restaurants_db.values()), "response_time": response_time}

# Cache individual restaurant details
@app.get("/restaurants/{restaurant_id}")
@cache(namespace="restaurants", expire=600)
async def get_individual_restaurant(restaurant_id: int):
    start_time = time.time()
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurant = restaurants_db[restaurant_id]
    response_time = time.time() - start_time
    return {"restaurant": restaurant, "response_time": response_time}

# Update restaurant details
@app.put("/restaurants/{restaurant_id}")
async def update_restaurant(restaurant_id: int, restaurant: Restaurant):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurants_db[restaurant_id] = restaurant
    clear_restaurant_cache()
    return {"message": "Restaurant updated"}

# Delete restaurant
@app.delete("/restaurants/{restaurant_id}")
async def delete_restaurant(restaurant_id: int):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    del restaurants_db[restaurant_id]
    clear_restaurant_cache()
    return {"message": "Restaurant deleted"}