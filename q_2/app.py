from flask import Flask, jsonify, request
from flask_caching import Cache
from datetime import timedelta
import random

app = Flask(__name__)

# Configure cache
cache = Cache(app, config={
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300
})

# Cache time-to-live settings
CACHE_SETTINGS = {
    'restaurants': timedelta(minutes=10),
    'menu-items': timedelta(minutes=8),
    'restaurant-menus': timedelta(minutes=15),
    'search-results': timedelta(minutes=5)
}

# Sample data
restaurants_data = {
    1: {'name': 'Pasta Place', 'location': 'Downtown'},
    2: {'name': 'Burger Joint', 'location': 'Uptown'}
}

menu_items_data = {
    1: {'name': 'Spaghetti', 'category': 'Pasta', 'price': 12.99},
    2: {'name': 'Fettuccine Alfredo', 'category': 'Pasta', 'price': 14.99},
    3: {'name': 'Cheeseburger', 'category': 'Burger', 'price': 10.99}
}

# Cache decorator for restaurant data
@cache.cached(timeout=CACHE_SETTINGS['restaurants'].total_seconds(), key_prefix='restaurants')
def get_restaurants():
    return restaurants_data

# Cache decorator for menu items
@cache.cached(timeout=CACHE_SETTINGS['menu-items'].total_seconds(), key_prefix='menu-items')
def get_menu_items():
    return menu_items_data

# Cache decorator for restaurant menus
@cache.cached(timeout=CACHE_SETTINGS['restaurant-menus'].total_seconds(), key_prefix='restaurant-menus')
def get_restaurant_menus():
    return {restaurant_id: {'restaurant': restaurant, 'menu': get_menu_items()} for restaurant_id, restaurant in get_restaurants().items()}

# Cache decorator for search results
@cache.cached(timeout=CACHE_SETTINGS['search-results'].total_seconds(), key_prefix='search-results')
def search_menu_items(query):
    return {item_id: item for item_id, item in get_menu_items().items() if query.lower() in item['name'].lower()}

@app.route('/restaurants', methods=['GET'])
def restaurants():
    return jsonify(get_restaurants())

@app.route('/menu-items', methods=['GET'])
def menu_items():
    return jsonify(get_menu_items())

@app.route('/restaurant-menus', methods=['GET'])
def restaurant_menus():
    return jsonify(get_restaurant_menus())

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query', '')
    return jsonify(search_menu_items(query))

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    return jsonify(cache.cache._cache)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    cache.delete('menu-items')
    return jsonify({"message": "Menu items cache cleared."})

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache.delete('search-results')
    return jsonify({"message": "Search results cache cleared."})

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Simulate performance comparison
    cached_time = random.uniform(0.1, 0.5)
    non_cached_time = random.uniform(0.5, 1.5)
    return jsonify({
        "cached_time": cached_time,
        "non_cached_time": non_cached_time,
        "improvement": non_cached_time - cached_time
    })

if __name__ == '__main__':
    app.run(debug=True)