"""
Task 5: number of times each product page has been viewed, most viewed first.

Reads the sorted set product_views (member = product_id, score = views),
built by pipeline/sync.py from the product_view events. Every product is a
member: products that were never viewed have a score of 0.
"""

from pipeline import connections

r = connections.redis()

# Equivalent in redis-cli:  ZRANGE product_views 0 -1 REV WITHSCORES
for product_id, views in r.zrange("product_views", 0, -1, desc=True, withscores=True):
    print(f"product {product_id}: {int(views)} views")
