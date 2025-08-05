import time
import random
from flask import Flask, jsonify, request
from functools import wraps
from cachetools import TTLCache

app = Flask(__name__)

# Cache configurations
restaurant_cache = TTLCache(maxsize=100, ttl=600)  # 10 minutes
menu_item_cache = TTLCache(maxsize=100, ttl=480)  # 8 minutes
restaurant_menu_cache = TTLCache(maxsize=100, ttl=900)  # 15 minutes
search_result_cache = TTLCache(maxsize=100, ttl=300)  # 5 minutes

# Cache hit/miss tracking
cache_stats = {
    'hits': 0,
    'misses': 0
}

def cache_decorator(cache):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = str(args) + str(kwargs)
            if cache_key in cache:
                cache_stats['hits'] += 1
                return cache[cache_key]
            else:
                cache_stats['misses'] += 1
                result = func(*args, **kwargs)
                cache[cache_key] = result
                return result
        return wrapper
    return decorator

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats_endpoint():
    return jsonify(cache_stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    menu_item_cache.clear()
    return jsonify({"message": "Menu item cache cleared."})

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    search_result_cache.clear()
    return jsonify({"message": "Search result cache cleared."})

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Simulate performance comparison
    start_time = time.time()
    result = expensive_operation()
    non_cached_time = time.time() - start_time

    start_time = time.time()
    cached_result = cached_expensive_operation()
    cached_time = time.time() - start_time

    return jsonify({
        "non_cached_time": non_cached_time,
        "cached_time": cached_time,
        "cache_hit_ratio": cache_stats['hits'] / (cache_stats['hits'] + cache_stats['misses']) if (cache_stats['hits'] + cache_stats['misses']) > 0 else 0
    })

@cache_decorator(restaurant_cache)
def get_restaurant_data(restaurant_id):
    # Simulate fetching restaurant data
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return {"id": restaurant_id, "name": f"Restaurant {restaurant_id}"}

@cache_decorator(menu_item_cache)
def get_menu_item(item_id):
    # Simulate fetching menu item data
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return {"id": item_id, "name": f"Menu Item {item_id}"}

@cache_decorator(restaurant_menu_cache)
def get_restaurant_menu(restaurant_id):
    # Simulate fetching restaurant menu
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return {"restaurant_id": restaurant_id, "menu": [get_menu_item(i) for i in range(1, 6)]}

@cache_decorator(search_result_cache)
def search_restaurants(query):
    # Simulate searching for restaurants
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return [{"id": i, "name": f"Restaurant {i}"} for i in range(1, 6) if query.lower() in f"Restaurant {i}".lower()]

def expensive_operation():
    # Simulate an expensive operation
    time.sleep(2)  # Simulate delay
    return {"data": "Expensive operation result"}

@cache_decorator(restaurant_menu_cache)
def cached_expensive_operation():
    return expensive_operation()

if __name__ == '__main__':
    app.run(debug=True)