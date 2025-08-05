import time
import json
from functools import wraps
from typing import Any, Dict, List, Optional

class Cache:
    def __init__(self):
        self.store: Dict[str, Any] = {}
        self.expiry: Dict[str, float] = {}

    def set(self, key: str, value: Any, ttl: int):
        self.store[key] = value
        self.expiry[key] = time.time() + ttl

    def get(self, key: str) -> Optional[Any]:
        if key in self.store and time.time() < self.expiry[key]:
            return self.store[key]
        self.delete(key)
        return None

    def delete(self, key: str):
        if key in self.store:
            del self.store[key]
            del self.expiry[key]

    def clear(self):
        self.store.clear()
        self.expiry.clear()

class MenuItem:
    def __init__(self, name: str, price: float, category: str, dietary_preferences: List[str]):
        self.name = name
        self.price = price
        self.category = category
        self.dietary_preferences = dietary_preferences

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "price": self.price,
            "category": self.category,
            "dietary_preferences": self.dietary_preferences
        }

class MenuItemCache:
    def __init__(self):
        self.cache = Cache()

    def cache_menu_item(self, menu_item: MenuItem):
        key = f"menu-item:{menu_item.name}"
        self.cache.set(key, menu_item.to_dict(), ttl=480)  # 8 minutes

    def get_menu_item(self, name: str) -> Optional[Dict[str, Any]]:
        key = f"menu-item:{name}"
        return self.cache.get(key)

    def clear_menu_items(self):
        keys_to_delete = [key for key in self.cache.store if key.startswith("menu-item:")]
        for key in keys_to_delete:
            self.cache.delete(key)

class RestaurantMenu:
    def __init__(self, restaurant_name: str, menu_items: List[MenuItem]):
        self.restaurant_name = restaurant_name
        self.menu_items = menu_items

    def to_dict(self) -> Dict[str, Any]:
        return {
            "restaurant_name": self.restaurant_name,
            "menu_items": [item.to_dict() for item in self.menu_items]
        }

class RestaurantMenuCache:
    def __init__(self):
        self.cache = Cache()

    def cache_restaurant_menu(self, restaurant_menu: RestaurantMenu):
        key = f"restaurant-menu:{restaurant_menu.restaurant_name}"
        self.cache.set(key, restaurant_menu.to_dict(), ttl=900)  # 15 minutes

    def get_restaurant_menu(self, restaurant_name: str) -> Optional[Dict[str, Any]]:
        key = f"restaurant-menu:{restaurant_name}"
        return self.cache.get(key)

    def clear_restaurant_menus(self):
        keys_to_delete = [key for key in self.cache.store if key.startswith("restaurant-menu:")]
        for key in keys_to_delete:
            self.cache.delete(key)

class SearchCache:
    def __init__(self):
        self.cache = Cache()

    def cache_search_results(self, query: str, results: List[Dict[str, Any]]):
        key = f"search-results:{query}"
        self.cache.set(key, results, ttl=300)  # 5 minutes

    def get_search_results(self, query: str) -> Optional[List[Dict[str, Any]]]:
        key = f"search-results:{query}"
        return self.cache.get(key)

    def clear_search_results(self):
        keys_to_delete = [key for key in self.cache.store if key.startswith("search-results:")]
        for key in keys_to_delete:
            self.cache.delete(key)

def cache_stats(cache: Cache) -> Dict[str, Any]:
    return {
        "total_items": len(cache.store),
        "expiry_times": cache.expiry
    }

def performance_comparison(cached_time: float, non_cached_time: float) -> Dict[str, Any]:
    return {
        "cached_time": cached_time,
        "non_cached_time": non_cached_time,
        "performance_gain": non_cached_time - cached_time
    }