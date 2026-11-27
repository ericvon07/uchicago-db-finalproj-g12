# Task 7

> Retrieve information about all active carts: the device last used (for example, laptop or tablet), the number of items in the cart, and the cart's total amount.

**Stores:** MySQL

**Expected result (small dataset):**

**Group assumptions:**

- Number of items = total units, not distinct lines
- Order amount = quantity in cart x base price. Carts don't store prices so it reflects today's prices before tax and shipping (as most ecommerce websites do)
- Nulls are substituted for - and 0.00 in the queries