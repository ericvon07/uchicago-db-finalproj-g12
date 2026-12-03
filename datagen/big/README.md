# Full-Scale Synthetic Data Generation

## Overview

The full-scale generator extends the existing small fixture with synthetic customer, product, transaction, behavioral event, and session records to satisfy the data requirements of Part 3.

The original fixture is preserved, including Sarah's shopping history and predefined query edge cases.

## Implementation

| Module | Responsibility |
|---|---|
| `customers.py` | Synthetic users and addresses |
| `catalog.py` | Products, variants, inventory, and category-specific attributes |
| `transactions.py` | Carts, orders, order items, payments, shipments, and returns |
| `events.py` | Behavioral events and active sessions |
| `generate.py` | Integrated dataset generation and file writing |
| `validate.py` | Dataset integrity and cross-database consistency checks |

The generator reuses the shared fixture and writing utilities in `datagen/common/`.

## Full-scale execution

From the repository root, with Docker running:

```bash
make install
make big
make check
make validate
```

Note: `make big` resets the existing local database contents before loading the generated dataset.

To generate data without loading it into the databases:

```bash
make generate-big
```

## Step-by-step execution

The individual stages can also be executed separately:

```bash
make generate-big
make schema
.venv/bin/python -m pipeline.load big
.venv/bin/python -m pipeline.sync
make check
make validate
```

## Reduced-scale testing

The generator supports configurable dataset sizes for preliminary testing.

```bash
.venv/bin/python -m datagen.big.generate \
  --users 100 \
  --products 100 \
  --orders 1000 \
  --events 5000
```

After loading and synchronizing the reduced dataset, run:

```bash
.venv/bin/python -m datagen.big.validate \
  --users 100 \
  --products 100 \
  --orders 1000 \
  --events 5000
```

Reduced-scale generation writes to `data/big/` and replaces any previously generated files in that directory.

## Full-scale dataset results

The full-scale generator successfully produced the following records:

| Entity | Required minimum | Generated count |
|---|---:|---:|
| Users | 10,000 | 10,000 |
| Products | 5,000 | 5,000 |
| Orders | 100,000 | 100,000 |
| User events | 500,000 | 500,000 |
| Product variants | — | 26,047 |
| Addresses | — | 10,001 |
| Shopping carts | — | 113,332 |
| Cart items | — | 283,594 |
| Order items | — | 250,350 |
| Payments | — | 100,001 |
| Shipments | — | 96,969 |
| Returns | — | 6,468 |
| Sessions | — | 15,011 |

## Data validation

The generator was successfully tested at two scales:

- Reduced dataset: 100 users, 100 products, 1,000 orders, and 5,000 events.
- Full dataset: 10,000 users, 5,000 products, 100,000 orders, and 500,000 events.

Both datasets passed all 30 implemented validation checks after loading and synchronization.

| Validation category | Passed |
|---|---:|
| Minimum data counts | 4/4 |
| Timestamp validation | 2/2 |
| Sarah's shopping history | 7/7 |
| Relational integrity | 5/5 |
| MySQL and MongoDB consistency | 6/6 |
| Redis consistency | 3/3 |
| Neo4j consistency | 3/3 |
| **Total** | **30/30** |

## Reproducibility

The default random seed is 42. The generation timestamp, target sizes, and actual record counts are recorded in `data/big/metadata.json`.

The validated full-scale dataset was generated using the reference timestamp `2026-12-03T05:59:46+00:00`.

To reproduce that dataset using the same generator version:

```bash
.venv/bin/python -m datagen.big.generate \
  --seed 42 \
  --as-of "2026-12-03T05:59:46+00:00"
```

For performance evaluation involving relative date ranges, generate a fresh dataset using the current timestamp when appropriate.

## Generated files

Generated files are stored in `data/big/`:

- `mysql/`: Relational CSV files.
- `mongo/`: Product and behavioral event JSONL files.
- `redis/`: Session JSONL files.
- `metadata.json`: Generation parameters and record counts.

Redis caches and Neo4j relationships are constructed through the existing synchronization pipeline rather than generated independently.

Generated datasets are excluded from Git and can be reproduced using the generator.