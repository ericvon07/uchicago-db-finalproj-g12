# Task 5: Product page views

> Display the number of times each product page has been viewed, ordered from most viewed to least viewed.

- **Stores:** Redis
- **Run:** `make run T=05`

`redis_query.py` reads the sorted set `product_views` (member = `product_id`, score = views). In redis-cli: `ZRANGE product_views 0 -1 REV WITHSCORES`.

## Group assumptions

- The counts are a Redis copy of the `product_view` events in MongoDB, rebuilt by `pipeline/sync.py`.
- Products never viewed are listed with 0 views.
