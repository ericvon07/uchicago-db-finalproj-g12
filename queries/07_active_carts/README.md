# Task 7: Active carts

> Retrieve information about all active carts: the device last used (for example, laptop or tablet), the number of items in the cart, and the cart's total amount.

- **Stores:** MySQL
- **Run:** `make run T=07`

## Group assumptions

- Number of items = total units, not distinct lines.
- Cart total = quantity × the product's current `base_price`, before tax and shipping. Carts store no prices, so, like most e-commerce sites, the total reflects today's prices.
- Empty active carts are listed with 0 items and a total of 0.
