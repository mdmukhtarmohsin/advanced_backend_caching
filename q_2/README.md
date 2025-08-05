# Restaurant Menu System with Advanced Caching

## Version 2: Restaurant-Menu System with Advanced Caching

### Problem Statement
Extend your restaurant-menu system to implement sophisticated caching strategies for related data, including menu items, restaurant-with-menu combinations, and complex queries.

### New Caching Requirements (In addition to Version 2 base requirements)

**Multi-Level Caching Strategy:**
- **Restaurant Data:** 10-minute cache
- **Menu Items:** 8-minute cache (more dynamic)
- **Restaurant-with-Menu:** 15-minute cache (expensive joins)
- **Search Results:** 5-minute cache (frequently changing)

**Namespace Organization:**
- `restaurants` - Basic restaurant data
- `menu-items` - Individual menu items
- `restaurant-menus` - Complete restaurant-menu combinations
- `search-results` - Search and filter results

**Complex Caching Scenarios:**
- Cache menu items by category with different TTLs
- Cache dietary preference filters (vegetarian/vegan searches)
- Cache restaurant analytics (average menu price, item count)
- Implement hierarchical cache invalidation

**New Cache Management Endpoints:**
- `GET /cache/stats/detailed` - Detailed cache statistics by namespace
- `DELETE /cache/clear/menu-items` - Clear menu-related caches
- `DELETE /cache/clear/search` - Clear search result caches
- `GET /demo/performance-comparison` - Compare cached vs non-cached performance

**Advanced Invalidation Logic:**
![Advanced Invalidation Logic](https://coding-platform.s3.amazonaws.com/dev/lms/tickets/51c56e29-ec7a-42ae-8d93-53119f7f944b/FBcTeYWc2XoNmeiL.png)

**Performance Testing Requirements:**
- Implement cache warming strategies
- Add cache hit/miss ratio tracking
- Monitor cache memory usage
- Performance comparison endpoints showing before/after caching benefits

**Business Logic Caching:**
- Cache calculated fields (average rating, total menu items)
- Cache expensive aggregations (popular cuisines, price ranges)
- Implement smart cache refresh for frequently accessed data

### Getting Started
1. Clone the repository.
2. Install the required dependencies.
3. Configure the caching settings in the application.
4. Run the application and test the caching strategies.

### Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

### License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.