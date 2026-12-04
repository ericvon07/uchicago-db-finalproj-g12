# Task 1: Fashion products with their attributes

> Retrieve all products in the "fashion" category along with their attributes, such as size, color, and material.

- **Stores:** MySQL + MongoDB
- **Run:** `make run T=01`

The attributes live in two stores, so `app.py` combines them:

1. `mysql.sql`: one row per fashion variant, with its `size` and `color` (MySQL).
2. `mongo.js`: the fashion products with their `attributes` document (`material`, `fit`, ...). `app.py` runs the same filter in pymongo.
3. `app.py` adds each product's attributes to its variant rows, joining on `product_id`.

## Group assumptions

- Size and color belong to the variant (MySQL); material and the other category-specific attributes belong to the product (MongoDB).
- One output row per variant.
