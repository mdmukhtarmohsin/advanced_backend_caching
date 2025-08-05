import time
from flask import Flask, jsonify, request
from functools import wraps
from collections import defaultdict

app = Flask(__name__)

# Cache storage
cache = {
    'restaurants': {},
    'menu-items': {},
    'restaurant-menus': {},
    'search-results': {}
}

# Cache TTLs in seconds
cache_ttls = {
    'restaurants': 600,  # 10 minutes
    'menu-items': 480,   # 8 minutes
    'restaurant-menus': 900,  # 15 minutes
    'search-results': 300  # 5 minutes
}

# Cache timestamps
cache_timestamps = {
    'restaurants': {},
    'menu-items': {},
    'restaurant-menus': {},
    'search-results': {}
}

def cache_decorator(namespace):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Check if cached data is available and valid
            if namespace in cache and cache[namespace]:
                current_time = time.time()
                if current_time - cache_timestamps[namespace].get('data_time', 0) < cache_ttls[namespace]:
                    return jsonify(cache[namespace])
            # Call the original function and cache the result
            result = func(*args, **kwargs)
            cache[namespace] = result.get_json()
            cache_timestamps[namespace]['data_time'] = time.time()
            return result
        return wrapper
    return decorator

@app.route('/restaurants', methods=['GET'])
@cache_decorator('restaurants')
def get_restaurants():
    # Simulate fetching restaurant data
    restaurants = [
        {"id": 1, "name": "Pasta Place", "location": "Downtown"},
        {"id": 2, "name": "Burger Joint", "location": "Uptown"}
    ]
    return jsonify(restaurants)

@app.route('/menu-items', methods=['GET'])
@cache_decorator('menu-items')
def get_menu_items():
    # Simulate fetching menu items
    menu_items = [
        {"id": 1, "name": "Spaghetti", "price": 12.99, "restaurant_id": 1},
        {"id": 2, "name": "Cheeseburger", "price": 10.99, "restaurant_id": 2}
    ]
    return jsonify(menu_items)

@app.route('/restaurant-menus', methods=['GET'])
@cache_decorator('restaurant-menus')
def get_restaurant_menus():
    # Simulate fetching restaurant menus
    restaurant_menus = [
        {"restaurant_id": 1, "menu": ["Spaghetti", "Lasagna"]},
        {"restaurant_id": 2, "menu": ["Cheeseburger", "Fries"]}
    ]
    return jsonify(restaurant_menus)

@app.route('/search', methods=['GET'])
@cache_decorator('search-results')
def search():
    query = request.args.get('query', '')
    # Simulate search results
    search_results = [
        {"id": 1, "name": "Pasta Place", "location": "Downtown"},
        {"id": 2, "name": "Burger Joint", "location": "Uptown"}
    ]
    return jsonify(search_results)

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {namespace: {'count': len(data), 'last_updated': cache_timestamps[namespace].get('data_time', 0)} for namespace, data in cache.items()}
    return jsonify(stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    cache['menu-items'] = {}
    cache_timestamps['menu-items'] = {}
    return jsonify({"message": "Menu items cache cleared."})

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache['search-results'] = {}
    cache_timestamps['search-results'] = {}
    return jsonify({"message": "Search results cache cleared."})

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Simulate performance comparison
    comparison = {
        "cached": {"time": "50ms", "hits": 100},
        "non_cached": {"time": "200ms", "hits": 20}
    }
    return jsonify(comparison)

if __name__ == '__main__':
    app.run(debug=True)