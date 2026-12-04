# data/

Output of `datagen/`, input of `pipeline/`. Everything here except this README is git-ignored: regenerate it instead of committing it.

This README is the **contract** between generators and pipeline: any generator that writes this format can be loaded by the same pipeline.

## Layout

```text
data/
├── small/            written by datagen/small
│   ├── mysql/        one CSV per MySQL table
│   ├── mongo/        products.jsonl, user_events.jsonl
│   └── redis/        sessions.jsonl
└── big/              written by datagen/big: same layout, plus metadata.json
```

MySQL CSVs: `users`, `addresses`, `categories`, `products`, `product_variants`, `shipping_options`, `carts`, `cart_items`, `orders`, `order_items`, `payments`, `shipments`, `returns`.

Redis carts, stock, recently viewed, view counts, and the Neo4j graph have **no files**: `pipeline/sync.py` derives them from MySQL and MongoDB, so they always match their source.

## Rules

**CSV (MySQL)**

- The header has the exact column names of `setup/mysql/schema.sql`.
- Every row includes its own id; the database does not generate ids.
- An empty field means `NULL`.
- Datetimes are UTC, `YYYY-MM-DD HH:MM:SS`; dates are `YYYY-MM-DD`; decimals use a dot, no thousands separator.

**JSONL (MongoDB and Redis)**

- One JSON document per line, no `_id` (MongoDB creates it).
- Dates use MongoDB Extended JSON in UTC: `{"$date": "2026-11-20T14:30:00Z"}`.
- Document shapes are in [`setup/README.md`](../setup/README.md#mongodb-mongoinitpy). A session looks like:

```json
{"session_id": "sess-a1f3", "user_id": 101, "device": "tablet", "login_at": {"$date": "2026-11-25T15:00:00Z"}}
```

**Across files**

- Ids are shared: a `product_id` in `user_events.jsonl` must exist in `mysql/products.csv`.
- Timestamps are relative to the moment of generation, so "the past 30 days" always has data. Regenerate if the data is old.
