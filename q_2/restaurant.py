import time
from flask import Flask, jsonify, request
from flask_caching import Cache

app = Flask(__name__)

# Configure cache
cache = Cache(app, config={
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300
})

# Cache time-to-live settings
CACHE_SETTINGS = {
    'restaurants': 600,  # 10 minutes
    'menu-items': 480,   # 8 minutes
    'restaurant-menus': 900,  # 15 minutes
    'search-results': 300  # 5 minutes
}

# Sample data
restaurants_data = {
    1: {'name': 'Pasta Place', 'location': 'Downtown', 'rating': 4.5},
    2: {'name': 'Burger Joint', 'location': 'Uptown', 'rating': 4.0}
}

menu_items_data = {
    1: {'name': 'Spaghetti', 'category': 'Pasta', 'price': 12.99},
    2: {'name': 'Fettuccine Alfredo', 'category': 'Pasta', 'price': 14.99},
    3: {'name': 'Cheeseburger', 'category': 'Burger', 'price': 10.99}
}

restaurant_menus_data = {
    1: [1, 2],  # Restaurant 1 has menu items 1 and 2
    2: [3]      # Restaurant 2 has menu item 3
}

# Caching restaurant data
@cache.cached(timeout=CACHE_SETTINGS['restaurants'], key_prefix='restaurants')
def get_restaurants():
    return restaurants_data

# Caching menu items
@cache.cached(timeout=CACHE_SETTINGS['menu-items'], key_prefix='menu-items')
def get_menu_items():
    return menu_items_data

# Caching restaurant with menu
@cache.cached(timeout=CACHE_SETTINGS['restaurant-menus'], key_prefix='restaurant-menus')
def get_restaurant_menus():
    return restaurant_menus_data

# Caching search results
@cache.cached(timeout=CACHE_SETTINGS['search-results'], key_prefix='search-results')
def search_restaurants(query):
    results = {id: data for id, data in restaurants_data.items() if query.lower() in data['name'].lower()}
    return results

# Endpoint to get all restaurants
@app.route('/restaurants', methods=['GET'])
def fetch_restaurants():
    return jsonify(get_restaurants())

# Endpoint to get all menu items
@app.route('/menu-items', methods=['GET'])
def fetch_menu_items():
    return jsonify(get_menu_items())

# Endpoint to get restaurant menus
@app.route('/restaurant-menus', methods=['GET'])
def fetch_restaurant_menus():
    return jsonify(get_restaurant_menus())

# Endpoint to search restaurants
@app.route('/search', methods=['GET'])
def fetch_search():
    query = request.args.get('query', '')
    return jsonify(search_restaurants(query))

# Clear menu items cache
@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_items_cache():
    cache.delete('menu-items')
    return jsonify({"message": "Menu items cache cleared."})

# Clear search results cache
@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache.delete('search-results')
    return jsonify({"message": "Search results cache cleared."})

# Get detailed cache stats
@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {
        'restaurants': cache.cache._cache.get('restaurants'),
        'menu-items': cache.cache._cache.get('menu-items'),
        'restaurant-menus': cache.cache._cache.get('restaurant-menus'),
        'search-results': cache.cache._cache.get('search-results')
    }
    return jsonify(stats)

# Performance comparison endpoint
@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    start_time = time.time()
    fetch_restaurants()
    cached_time = time.time() - start_time

    start_time = time.time()
    fetch_restaurants()
    non_cached_time = time.time() - start_time

    return jsonify({
        "cached_time": cached_time,
        "non_cached_time": non_cached_time
    })

if __name__ == '__main__':
    app.run(debug=True)