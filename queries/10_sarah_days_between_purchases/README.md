# Task 10: Average days between Sarah's purchases

> Calculate the average number of days between Sarah's purchases.

- **Stores:** MySQL
- **Run:** `make run T=10`

## Group assumptions

- Cancelled orders count as purchases: Sarah actively decided to buy.
- The average is over the gaps between consecutive orders: n orders give n − 1 gaps. The result is rounded to whole days.
