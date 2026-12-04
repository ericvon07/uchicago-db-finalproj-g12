# Task 12: Products most bought with headphones

> Find the 3 products most frequently purchased in the same order as products in the "headphones" category.

- **Stores:** Neo4j
- **Run:** `make run T=12`

The query sums the `BOUGHT_TOGETHER {count}` relationships that `pipeline/sync.py` builds from MySQL orders.

## Group assumptions

- Other headphones are excluded: the goal is products that complement headphones.
- Cancelled orders are not purchases, so they are not counted.
- A product is counted once per headphone in the order. For example, an order with two headphones and one scarf counts the scarf twice.
- Ties are broken by `product_id`.
