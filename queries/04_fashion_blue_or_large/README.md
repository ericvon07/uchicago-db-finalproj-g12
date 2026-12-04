# Task 4: Fashion products available in blue or size L

> Retrieve all products in the "fashion" category that are available in blue or in size large.

- **Stores:** MySQL
- **Run:** `make run T=04`

## Group assumptions

- "Available" means the matching variant has `stock_quantity > 0`.
- Size large is stored as `L`.
- Each product is listed once, even if several of its variants match.
