import unittest
import time
from restaurant_menu_system import CacheManager, RestaurantMenuSystem

class TestPerformanceTesting(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.cache_manager = CacheManager()
        cls.menu_system = RestaurantMenuSystem(cache_manager=cls.cache_manager)

    def test_cache_warming(self):
        # Warm up the cache with initial data
        self.menu_system.load_initial_data()
        time.sleep(1)  # Simulate time taken to load data
        self.assertTrue(self.cache_manager.is_cache_warmed(), "Cache should be warmed after loading initial data.")

    def test_cache_hit_miss_ratio(self):
        # Access some data to create cache hits
        self.menu_system.get_restaurant_data(1)
        self.menu_system.get_menu_items(1)
        self.menu_system.get_restaurant_with_menu(1)

        # Check cache hit/miss ratio
        hit_ratio = self.cache_manager.get_cache_hit_ratio()
        self.assertGreater(hit_ratio, 0.5, "Cache hit ratio should be greater than 50% after accessing data.")

    def test_cache_memory_usage(self):
        # Simulate adding data to cache
        self.menu_system.load_initial_data()
        memory_usage = self.cache_manager.get_memory_usage()
        self.assertLess(memory_usage, 1024 * 1024, "Cache memory usage should be less than 1MB.")

    def test_performance_comparison(self):
        # Measure performance without caching
        start_time = time.time()
        self.menu_system.get_search_results("pizza")
        non_cached_duration = time.time() - start_time

        # Warm up cache
        self.menu_system.load_initial_data()
        time.sleep(1)  # Allow time for cache to warm

        # Measure performance with caching
        start_time = time.time()
        self.menu_system.get_search_results("pizza")
        cached_duration = time.time() - start_time

        self.assertLess(cached_duration, non_cached_duration, "Cached performance should be better than non-cached.")

    def test_cache_invalidation(self):
        # Load initial data and cache it
        self.menu_system.load_initial_data()
        self.cache_manager.clear_cache('menu-items')
        self.assertFalse(self.cache_manager.is_cache_valid('menu-items'), "Cache for menu-items should be invalid after clearing.")

    def test_detailed_cache_stats(self):
        # Load initial data
        self.menu_system.load_initial_data()
        stats = self.cache_manager.get_detailed_cache_stats()
        self.assertIn('restaurants', stats, "Cache stats should include 'restaurants' namespace.")
        self.assertIn('menu-items', stats, "Cache stats should include 'menu-items' namespace.")

if __name__ == '__main__':
    unittest.main()