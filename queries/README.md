# queries/

The 13 Part 2 tasks, one folder per task. Each folder has a README with the task statement and the group's assumptions.

```bash
make small        # once: load a dataset (or make big)
make run T=03     # run task 3
```

## Tasks

| # | Folder | Stores | Files |
|---|---|---|---|
| 1 | [`01_fashion_products_attributes`](01_fashion_products_attributes/) | MySQL + MongoDB | `mysql.sql`, `mongo.js`, `app.py` |
| 2 | [`02_sarah_recent_views`](02_sarah_recent_views/) | MongoDB | `mongo.js` |
| 3 | [`03_low_stock_variants`](03_low_stock_variants/) | MySQL | `mysql.sql` |
| 4 | [`04_fashion_blue_or_large`](04_fashion_blue_or_large/) | MySQL | `mysql.sql` |
| 5 | [`05_product_page_views`](05_product_page_views/) | Redis | `redis_query.py` |
| 6 | [`06_sarah_search_terms`](06_sarah_search_terms/) | MongoDB | `mongo.js` |
| 7 | [`07_active_carts`](07_active_carts/) | MySQL | `mysql.sql` |
| 8 | [`08_sarah_orders`](08_sarah_orders/) | MySQL | `mysql.sql` |
| 9 | [`09_sarah_returns`](09_sarah_returns/) | MySQL | `mysql.sql` |
| 10 | [`10_sarah_days_between_purchases`](10_sarah_days_between_purchases/) | MySQL | `mysql.sql` |
| 11 | [`11_unconverted_carts_pct`](11_unconverted_carts_pct/) | MySQL | `mysql.sql` |
| 12 | [`12_bought_with_headphones`](12_bought_with_headphones/) | Neo4j | `neo4j.cypher` |
| 13 | [`13_users_last_purchase`](13_users_last_purchase/) | MySQL | `mysql.sql` |

## How they run

`make run T=NN` calls [`run.sh`](run.sh), which:

- runs `app.py` if the folder has one (it queries several stores and combines the results);
- otherwise runs each query file in its store's shell: `.sql` in `mysql`, `.js` in `mongosh`, `.cypher` in `cypher-shell`, `.py` with the project's Python.

Python files connect through `pipeline/connections.py`. To try MongoDB queries by hand: `docker compose -f setup/docker-compose.yml exec mongo mongosh ecommerce` (mongosh shows the first 20 documents; add `.toArray()` for all).

## Assumptions shared by all tasks

- "Sarah" is the only user named Sarah. MySQL queries find her by name; MongoDB stores no names, so MongoDB queries use her `user_id`, 101.
- Dates are in UTC.
- "Past N days/months" is measured from the moment the query runs. Data timestamps are relative to when it was generated, so reload the data (`make small` or `make big`) if it is a few days old.
- Query specific assumptions were registered in the query's own README.
