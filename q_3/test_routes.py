import pytest
from fastapi.testclient import TestClient
from main import app  # Assuming your FastAPI app is in main.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db  # Assuming you have a database module

# Setup for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"  # Use a test database
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the database tables
Base.metadata.create_all(bind=engine)

# Dependency override for testing
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_get_customer_profile():
    response = client.get("/customers/1")  # Adjust the endpoint as necessary
    assert response.status_code == 200
    assert "customer_id" in response.json()

def test_get_order_details():
    response = client.get("/orders/1")  # Adjust the endpoint as necessary
    assert response.status_code == 200
    assert "order_id" in response.json()

def test_update_restaurant_rating():
    response = client.put("/restaurants/1/rating", json={"new_rating": 4.5})  # Adjust the endpoint as necessary
    assert response.status_code == 200
    assert response.json()["message"] == "Rating updated successfully"

def test_get_popular_items():
    response = client.get("/restaurants/1/popular-items")  # Adjust the endpoint as necessary
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_cache_warming():
    response = client.get("/cache/warm")  # Assuming you have an endpoint for cache warming
    assert response.status_code == 200
    assert response.json()["message"] == "Cache warmed successfully"

def test_cache_invalidation():
    response = client.delete("/cache/invalidate")  # Assuming you have an endpoint for cache invalidation
    assert response.status_code == 200
    assert response.json()["message"] == "Cache invalidated successfully"

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    # Setup code for the database
    yield
    # Teardown code for the database
    Base.metadata.drop_all(bind=engine)