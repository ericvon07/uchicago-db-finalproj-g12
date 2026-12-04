# Task 8: Sarah's orders

> Retrieve all orders placed by Sarah, showing the order ID, item details, payment method, shipping option chosen, and status of each order.

- **Stores:** MySQL
- **Run:** `make run T=08`

## Group assumptions

- One row per order item.
- Declined payment attempts are left out; each order shows only the payments that counted.
- Cancelled and refunded orders are included, since Sarah placed them.
