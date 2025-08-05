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

def test_get_restaurant_list_cache(client):
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Fetch again to check cache hit
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert "CACHE HIT" in response.text

def test_get_individual_restaurant_cache(client):
    restaurant_id = 1
    response = client.get(f"/restaurants/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Fetch again to check cache hit
    response = client.get(f"/restaurants/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE HIT" in response.text

def test_cache_stats(client):
    response = client.get("/cache/stats")
    assert response.status_code == 200
    assert "keys" in response.json()

def test_clear_cache(client):
    response = client.delete("/cache/clear")
    assert response.status_code == 200
    assert response.json() == {"message": "Cache cleared"}

def test_clear_restaurant_cache(client):
    response = client.delete("/cache/clear/restaurants")
    assert response.status_code == 200
    assert response.json() == {"message": "Restaurant cache cleared"}

def test_cache_performance(client):
    restaurant_id = 1
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Measure response time for cache hit
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE HIT" in response.text
    assert response.elapsed.total_seconds() < 0.01  # Less than 10ms

def test_create_sample_data(client):
    sample_data = {
        "name": "Test Restaurant",
        "cuisine": "Italian",
        "location": "Test Location"
    }
    response = client.post("/demo/sample-data", json=sample_data)
    assert response.status_code == 201
    assert response.json()["message"] == "Sample restaurant created"