import pytest
from fastapi.testclient import TestClient
from main import app
from redis import Redis
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@pytest.fixture(scope="module")
def client():
    # Setup Redis connection
    redis = Redis(host='localhost', port=6379, db=0)
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")
    
    with TestClient(app) as c:
        yield c

def test_get_restaurant_list(client):
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert "restaurants" in response.json()

def test_get_individual_restaurant(client):
    response = client.get("/restaurants/1")
    assert response.status_code == 200
    assert "restaurant" in response.json()

def test_create_restaurant(client):
    response = client.post("/restaurants", json={"name": "Test Restaurant", "cuisine": "Italian"})
    assert response.status_code == 201
    assert response.json()["name"] == "Test Restaurant"

def test_update_restaurant(client):
    response = client.put("/restaurants/1", json={"name": "Updated Restaurant"})
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Restaurant"

def test_delete_restaurant(client):
    response = client.delete("/restaurants/1")
    assert response.status_code == 204

def test_cache_stats(client):
    response = client.get("/cache/stats")
    assert response.status_code == 200
    assert "cache" in response.json()

def test_clear_cache(client):
    response = client.delete("/cache/clear")
    assert response.status_code == 204

def test_clear_restaurant_cache(client):
    response = client.delete("/cache/clear/restaurants")
    assert response.status_code == 204

def test_cache_performance(client):
    response = client.get("/demo/cache-test/1")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Call again to check for cache hit
    response = client.get("/demo/cache-test/1")
    assert response.status_code == 200
    assert "CACHE HIT" in response.text

def test_create_sample_data(client):
    response = client.post("/demo/sample-data", json={"count": 5})
    assert response.status_code == 201
    assert response.json()["message"] == "Sample data created"