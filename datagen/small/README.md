# datagen/small/

Writes the small dataset to `data/small/`, following [`data/README.md`](../../data/README.md).

It is a **fixture**: a few users, a dozen products, and a few orders, written by hand. It is small enough to check any Part 2 query result by eye, and it includes deliberate edge cases that a wrong query gets wrong (for example, a user with no orders, an active cart with no items, an order with two payment attempts, repeated views of the same product).

Use it to **write and debug queries**. Use the big dataset to measure their performance.

Status: in progress.
