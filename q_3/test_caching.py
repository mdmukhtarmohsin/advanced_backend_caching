import pytest
from fastapi.testclient import TestClient
from main import app
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisCache
import aioredis

@pytest.fixture(scope="module")
async def setup_cache():
    redis = await aioredis.from_url("redis://localhost:6379")
    FastAPICache.init(RedisCache(redis), prefix="test-cache")
    yield
    await redis.flushdb()
    await redis.close()

@pytest.fixture(scope="module")
def client(setup_cache):
    with TestClient(app) as c:
        yield c

def test_get_customer_profile(client):
    response = client.get("/customer/1")
    assert response.status_code == 200
    assert "customer" in response.json()

def test_get_order_details(client):
    response = client.get("/order/1")
    assert response.status_code == 200
    assert "order" in response.json()

def test_update_restaurant_rating(client):
    response = client.post("/restaurant/1/rating", json={"new_rating": 4.5})
    assert response.status_code == 200
    assert response.json()["message"] == "Rating updated successfully"

def test_get_popular_items(client):
    response = client.get("/restaurant/1/popular-items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_cache_invalidation_on_order_placement(client):
    client.post("/order", json={"customer_id": 1, "restaurant_id": 1})
    response = client.get("/customer/1")
    assert response.status_code == 200
    assert "customer" in response.json()

def test_cache_warming(client):
    response = client.get("/warm-cache")
    assert response.status_code == 200
    assert response.json()["message"] == "Cache warmed successfully"

def test_cache_hit_ratio(client):
    response = client.get("/analytics/cache-hit-ratio")
    assert response.status_code == 200
    assert response.json()["hit_ratio"] >= 0.8

def test_cache_memory_usage(client):
    response = client.get("/analytics/cache-memory-usage")
    assert response.status_code == 200
    assert "memory_usage" in response.json()