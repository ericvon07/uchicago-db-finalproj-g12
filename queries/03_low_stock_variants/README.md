# Task 3: Low-stock variants

> Check the current stock level of every product variant (for example, each size and color of a dress), and return only the variants that are low in stock, meaning fewer than five units.

- **Stores:** MySQL
- **Run:** `make run T=03`

## Group assumptions

- Stock is read from MySQL (the source of truth), not from the Redis copy.
- Out-of-stock variants (0 units) count as low stock.
