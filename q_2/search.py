import time
from flask import Flask, jsonify, request
from functools import wraps
from cachetools import TTLCache

app = Flask(__name__)

# Cache configurations
restaurant_cache = TTLCache(maxsize=100, ttl=600)  # 10 minutes
menu_item_cache = TTLCache(maxsize=100, ttl=480)  # 8 minutes
restaurant_menu_cache = TTLCache(maxsize=100, ttl=900)  # 15 minutes
search_result_cache = TTLCache(maxsize=100, ttl=300)  # 5 minutes

# Sample data
restaurants = {
    1: {"name": "Pasta Place", "location": "Downtown"},
    2: {"name": "Burger Joint", "location": "Uptown"},
}

menu_items = {
    1: {"name": "Spaghetti", "category": "Pasta", "price": 12.99},
    2: {"name": "Fettuccine Alfredo", "category": "Pasta", "price": 14.99},
    3: {"name": "Cheeseburger", "category": "Burger", "price": 10.99},
}

# Caching decorator
def cache_data(cache):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = str(args) + str(kwargs)
            if cache_key in cache:
                return cache[cache_key]
            result = func(*args, **kwargs)
            cache[cache_key] = result
            return result
        return wrapper
    return decorator

@app.route('/restaurants/<int:restaurant_id>', methods=['GET'])
@cache_data(restaurant_cache)
def get_restaurant(restaurant_id):
    restaurant = restaurants.get(restaurant_id)
    if restaurant:
        return jsonify(restaurant), 200
    return jsonify({"error": "Restaurant not found"}), 404

@app.route('/menu-items/<int:item_id>', methods=['GET'])
@cache_data(menu_item_cache)
def get_menu_item(item_id):
    menu_item = menu_items.get(item_id)
    if menu_item:
        return jsonify(menu_item), 200
    return jsonify({"error": "Menu item not found"}), 404

@app.route('/restaurant-menus', methods=['GET'])
@cache_data(restaurant_menu_cache)
def get_restaurant_menus():
    # Simulate a complex join operation
    menus = {restaurant_id: {"restaurant": restaurants[restaurant_id], "menu": [menu_items[item_id] for item_id in menu_items]} for restaurant_id in restaurants}
    return jsonify(menus), 200

@app.route('/search', methods=['GET'])
@cache_data(search_result_cache)
def search_menu_items():
    query = request.args.get('query', '').lower()
    results = {item_id: item for item_id, item in menu_items.items() if query in item['name'].lower()}
    return jsonify(results), 200

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {
        "restaurant_cache": len(restaurant_cache),
        "menu_item_cache": len(menu_item_cache),
        "restaurant_menu_cache": len(restaurant_menu_cache),
        "search_result_cache": len(search_result_cache),
    }
    return jsonify(stats), 200

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_item_cache():
    menu_item_cache.clear()
    return jsonify({"message": "Menu item cache cleared"}), 200

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    search_result_cache.clear()
    return jsonify({"message": "Search result cache cleared"}), 200

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Placeholder for performance comparison logic
    return jsonify({"message": "Performance comparison data"}), 200

if __name__ == '__main__':
    app.run(debug=True)