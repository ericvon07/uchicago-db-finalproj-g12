# queries/

The 13 Part 2 tasks, one folder per task.

```bash
make small        # once: load the small dataset
make run T=03     # run task 3
```

## Conventions

- Each query file is named after its store: `mysql.sql`, `mongo.py`, `redis.py`, `neo4j.cypher`.
- A task that uses several stores has one file per store plus `app.py`, which runs them and combines the results. `make run` runs `app.py` when it exists, otherwise each query file.
- Python files get their connection from `pipeline/connections.py`: `from pipeline import connections`.
- In `mongo.py` and `redis.py`, put the query in a function and print the result under `if __name__ == "__main__":`, so `app.py` can `import mongo` and reuse it.
- `app.py` reads `mysql.sql` from its own folder and runs it with `connections.mysql()`.

## Tasks

| # | Folder | Stores |
|---|---|---|
| 1 | [`01_fashion_products_attributes`](01_fashion_products_attributes/) | MySQL, MongoDB |
| 2 | [`02_sarah_recent_views`](02_sarah_recent_views/) | MongoDB |
| 3 | [`03_low_stock_variants`](03_low_stock_variants/) | MySQL |
| 4 | [`04_fashion_blue_or_large`](04_fashion_blue_or_large/) | MySQL |
| 5 | [`05_product_page_views`](05_product_page_views/) | Redis |
| 6 | [`06_sarah_search_terms`](06_sarah_search_terms/) | MongoDB |
| 7 | [`07_active_carts`](07_active_carts/) | MySQL |
| 8 | [`08_sarah_orders`](08_sarah_orders/) | MySQL |
| 9 | [`09_sarah_returns`](09_sarah_returns/) | MySQL |
| 10 | [`10_sarah_days_between_purchases`](10_sarah_days_between_purchases/) | MySQL |
| 11 | [`11_unconverted_carts_pct`](11_unconverted_carts_pct/) | MySQL |
| 12 | [`12_bought_with_headphones`](12_bought_with_headphones/) | Neo4j |
| 13 | [`13_users_last_purchase`](13_users_last_purchase/) | MySQL |

## Group assumptions

- "Sarah" means a user named Sarah, with the name being unique in the data.
- Dates are UTC