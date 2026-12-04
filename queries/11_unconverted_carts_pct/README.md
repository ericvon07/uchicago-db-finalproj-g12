# Task 11: Unconverted carts in the past 30 days

> Calculate the percentage of carts created in the past 30 days that never converted to an order.

- **Stores:** MySQL
- **Run:** `make run T=11`

## Group assumptions

- Converted means the cart became an order (`status = 'converted'`). Active and abandoned carts count as not converted.
- Carts created on the day exactly 30 days ago are included.
