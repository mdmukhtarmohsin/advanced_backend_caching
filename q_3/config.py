import os

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
CACHE_PREFIX = os.getenv("CACHE_PREFIX", "zomato-cache")
DEFAULT_TTL = int(os.getenv("DEFAULT_TTL", 300))  # 5 minutes

# Environment-specific cache settings
DEVELOPMENT_TTL = int(os.getenv("DEVELOPMENT_TTL", 60))    # Short for testing
PRODUCTION_TTL = int(os.getenv("PRODUCTION_TTL", 1800))   # Longer for production

# Caching settings for different data types
STATIC_DATA_TTL = int(os.getenv("STATIC_DATA_TTL", 1800))  # 30 minutes
DYNAMIC_DATA_TTL = int(os.getenv("DYNAMIC_DATA_TTL", 300))  # 5 minutes
REAL_TIME_DATA_TTL = int(os.getenv("REAL_TIME_DATA_TTL", 30))  # 30 seconds
ANALYTICS_DATA_TTL = int(os.getenv("ANALYTICS_DATA_TTL", 900))  # 15 minutes

# Cache namespaces
CUSTOMER_NAMESPACE = "customers"
ORDER_NAMESPACE = "orders"
RESTAURANT_NAMESPACE = "restaurants"
ANALYTICS_NAMESPACE = "analytics"

# Cache invalidation settings
INVALIDATE_ON_ORDER_PLACEMENT = True
INVALIDATE_ON_STATUS_UPDATE = True
INVALIDATE_ON_REVIEW_ADDITION = True
INVALIDATE_ON_MENU_UPDATE = True

# Monitoring settings
CACHE_HIT_RATIO_THRESHOLD = float(os.getenv("CACHE_HIT_RATIO_THRESHOLD", 0.8))  # 80%
RESPONSE_TIME_IMPROVEMENT_THRESHOLD = float(os.getenv("RESPONSE_TIME_IMPROVEMENT_THRESHOLD", 0.7))  # 70%