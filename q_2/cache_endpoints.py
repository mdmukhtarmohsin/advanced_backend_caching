from flask import Flask, jsonify, request
from flask_caching import Cache
import time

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
restaurants_data = {}
menu_items_data = {}
restaurant_menus_data = {}
search_results_data = {}

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {
        'restaurants': cache.cache._cache.get('restaurants'),
        'menu-items': cache.cache._cache.get('menu-items'),
        'restaurant-menus': cache.cache._cache.get('restaurant-menus'),
        'search-results': cache.cache._cache.get('search-results'),
    }
    return jsonify(stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_items_cache():
    cache.delete('menu-items')
    return jsonify({"message": "Menu items cache cleared."}), 204

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache.delete('search-results')
    return jsonify({"message": "Search results cache cleared."}), 204

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    start_time = time.time()
    # Simulate a non-cached operation
    non_cached_result = perform_expensive_operation()
    non_cached_time = time.time() - start_time

    start_time = time.time()
    cached_result = cache.get('cached_operation')
    if cached_result is None:
        cached_result = perform_expensive_operation()
        cache.set('cached_operation', cached_result, timeout=CACHE_SETTINGS['restaurants'])
    cached_time = time.time() - start_time

    return jsonify({
        "non_cached_time": non_cached_time,
        "cached_time": cached_time,
        "non_cached_result": non_cached_result,
        "cached_result": cached_result
    })

def perform_expensive_operation():
    # Simulate a time-consuming operation
    time.sleep(2)
    return {"data": "Expensive operation result"}

@app.route('/restaurants', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurants'], query_string=True)
def get_restaurants():
    return jsonify(restaurants_data)

@app.route('/menu-items', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['menu-items'], query_string=True)
def get_menu_items():
    return jsonify(menu_items_data)

@app.route('/restaurant-menus', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurant-menus'], query_string=True)
def get_restaurant_menus():
    return jsonify(restaurant_menus_data)

@app.route('/search', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['search-results'], query_string=True)
def search():
    query = request.args.get('query')
    # Simulate search logic
    results = search_results_data.get(query, [])
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)