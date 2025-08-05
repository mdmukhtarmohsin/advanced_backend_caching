import time
import json
from collections import defaultdict
from functools import wraps

class CacheManager:
    def __init__(self):
        self.cache = defaultdict(dict)
        self.ttl = {
            'restaurants': 600,  # 10 minutes
            'menu-items': 480,   # 8 minutes
            'restaurant-menus': 900,  # 15 minutes
            'search-results': 300  # 5 minutes
        }
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'memory_usage': 0
        }

    def _is_cache_valid(self, namespace, key):
        if key in self.cache[namespace]:
            entry = self.cache[namespace][key]
            if time.time() - entry['timestamp'] < self.ttl[namespace]:
                return True
        return False

    def get(self, namespace, key):
        if self._is_cache_valid(namespace, key):
            self.cache_stats['hits'] += 1
            return self.cache[namespace][key]['value']
        else:
            self.cache_stats['misses'] += 1
            return None

    def set(self, namespace, key, value):
        self.cache[namespace][key] = {
            'value': value,
            'timestamp': time.time()
        }
        self.cache_stats['memory_usage'] += len(json.dumps(value))

    def clear(self, namespace):
        if namespace in self.cache:
            del self.cache[namespace]
            self.cache_stats['memory_usage'] = 0

    def get_cache_stats(self):
        return self.cache_stats

    def delete_cache(self, namespace, keys):
        for key in keys:
            if key in self.cache[namespace]:
                del self.cache[namespace][key]
                self.cache_stats['memory_usage'] -= len(json.dumps(self.cache[namespace][key]['value']))

cache_manager = CacheManager()

def cacheable(namespace):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{args}:{kwargs}"
            cached_result = cache_manager.get(namespace, key)
            if cached_result is not None:
                return cached_result
            result = func(*args, **kwargs)
            cache_manager.set(namespace, key, result)
            return result
        return wrapper
    return decorator

@cacheable('restaurants')
def get_restaurant_data(restaurant_id):
    # Simulate fetching restaurant data
    return {"id": restaurant_id, "name": "Restaurant A", "location": "Location A"}

@cacheable('menu-items')
def get_menu_items(restaurant_id):
    # Simulate fetching menu items
    return [{"id": 1, "name": "Pizza", "price": 10}, {"id": 2, "name": "Pasta", "price": 12}]

@cacheable('restaurant-menus')
def get_restaurant_menu(restaurant_id):
    # Simulate fetching restaurant menu
    return {"restaurant_id": restaurant_id, "menu": get_menu_items(restaurant_id)}

@cacheable('search-results')
def search_restaurants(query):
    # Simulate searching for restaurants
    return [{"id": 1, "name": "Restaurant A"}, {"id": 2, "name": "Restaurant B"}]

def clear_menu_cache():
    cache_manager.clear('menu-items')

def clear_search_cache():
    cache_manager.clear('search-results')

def get_detailed_cache_stats():
    return cache_manager.get_cache_stats()