# Task 3

> Check the current stock level of every product variant (for example, each size and color of a dress), and return only the variants that are low in stock, meaning fewer than five units.

**Stores:** MySQL

**Expected result (small dataset):**

**Group assumptions:**

- Reads stock from MySQL (source of truth), not the Redis copy 
- Out-of-stock variantes are included as low stock.