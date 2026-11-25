# data/

Output of the generators in `datagen/` and input of `pipeline/`. Everything here except this README is git-ignored: regenerate it instead of committing it.

This README is the **contract** between the generators and the pipeline. Any generator that writes files in this format can be loaded by the same pipeline.

## Layout

One folder per dataset:

```
data/
├── small/            written by datagen/small
│   ├── mysql/        one CSV per MySQL table
│   ├── mongo/        one JSONL per MongoDB collection
│   └── redis/        sessions.jsonl
└── big/              written by datagen/big, same layout
```

| Folder | Files |
|---|---|
| `mysql/` | `users.csv`, `addresses.csv`, `categories.csv`, `products.csv`, `product_variants.csv`, `shipping_options.csv`, `carts.csv`, `cart_items.csv`, `orders.csv`, `order_items.csv`, `payments.csv`, `shipments.csv`, `returns.csv` |
| `mongo/` | `products.jsonl`, `user_events.jsonl` |
| `redis/` | `sessions.jsonl` |

Redis carts, stock, recently viewed, view counts, and the whole Neo4j graph have **no files**. `pipeline/` derives them from MySQL and MongoDB after loading, so they are always consistent with their source.

## Rules

**CSV (MySQL)**
- First row is a header with the exact column names from `setup/mysql/schema.sql`.
- Every row includes its own id (`user_id`, `order_id`, ...). The database does not generate ids.
- An empty field means `NULL` (for example, `exchange_variant_id` of a refund).
- Datetimes are UTC, written as `YYYY-MM-DD HH:MM:SS`. Dates are `YYYY-MM-DD`.
- Decimals use a dot and no thousands separator: `1499.90`.

**JSONL (MongoDB and Redis)**
- One JSON document per line, no surrounding array.
- No `_id` field. MongoDB creates it.
- Dates use MongoDB Extended JSON, in UTC: `{"$date": "2026-11-20T14:30:00Z"}`. Read them with `bson.json_util.loads`, which turns them into real dates.
- The document shapes are in `setup/README.md` (collections) and below (sessions).

`sessions.jsonl`, one session per line:

```json
{"session_id": "sess-a1f3", "user_id": 101, "device": "tablet", "login_at": {"$date": "2026-11-25T15:00:00Z"}}
```

**Across all files**
- Ids are shared across stores: a `product_id` in `user_events.jsonl` must exist in `mysql/products.csv`.
- Timestamps are computed relative to the moment of generation, so "the past 30 days" always has data. Regenerate before working if the data is old.
