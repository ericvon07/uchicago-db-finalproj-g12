# datagen/big/

Writes the full-scale dataset to `data/big/`: the fixture from `common/` (including Sarah's history and the Part 2 edge cases) plus seeded synthetic users, products, transactions, events, and sessions.

| Module | Generates |
|---|---|
| `customers.py` | Users and addresses |
| `catalog.py` | Products, variants with stock, and category-specific attributes |
| `transactions.py` | Carts, orders, order items, payments, shipments, and returns |
| `events.py` | Behavioral events and active sessions |
| `generate.py` | Runs the modules above and writes the files and `metadata.json` |
| `validate.py` | Checks the loaded databases (30 checks) |

## Running

From the repo root, with Docker running:

```bash
make big        # generate + schema + load + sync (deletes existing data)
make check      # count what each database holds
make validate   # run the 30 checks
```

Step by step, `make big` runs:

```bash
make generate-big                         # write data/big/ only
make schema                               # empty databases
.venv/bin/python -m pipeline.load big     # data/big/ -> MySQL, MongoDB, Redis sessions
.venv/bin/python -m pipeline.sync         # Redis copies and the Neo4j graph
```

### Options

`generate.py` accepts `--seed` (default 42), `--users`, `--products`, `--orders`, `--events`, and `--as-of` (reference timestamp; default: now). Smaller sizes are useful for a quick test; pass the same sizes to `validate.py`:

```bash
.venv/bin/python -m datagen.big.generate --users 100 --products 100 --orders 1000 --events 5000
# load and sync as above, then:
.venv/bin/python -m datagen.big.validate --users 100 --products 100 --orders 1000 --events 5000
```

Every run overwrites `data/big/`.

## Results

| Entity | Required | Generated |
|---|---:|---:|
| Users | 10,000 | 10,000 |
| Products | 5,000 | 5,000 |
| Orders | 100,000 | 100,000 |
| User events | 500,000 | 500,000 |
| Product variants | — | 26,047 |
| Addresses | — | 10,001 |
| Carts | — | 113,332 |
| Cart items | — | 283,594 |
| Order items | — | 250,350 |
| Payments | — | 100,001 |
| Shipments | — | 96,969 |
| Returns | — | 6,468 |
| Sessions (Redis, 30-minute TTL) | — | 15,011 |

Redis copies and the Neo4j graph are not generated; `pipeline/sync.py` derives them from MySQL and MongoDB.

Validation passed 30/30 at both full scale and reduced scale (100 users, 100 products, 1,000 orders, 5,000 events):

| Category | Passed |
|---|---:|
| Minimum counts | 4/4 |
| Timestamps within range | 2/2 |
| Sarah's shopping history | 7/7 |
| Relational integrity | 5/5 |
| MySQL and MongoDB consistency | 6/6 |
| Redis consistency | 3/3 |
| Neo4j consistency | 3/3 |

The recorded outputs (counts, distributions, Sarah's history, validation log, metadata) are in [`results/`](results/).

## Reproducing the validated dataset

```bash
.venv/bin/python -m datagen.big.generate --seed 42 --as-of "2026-12-03T05:59:46+00:00"
```

Then load and sync as above. Note that a fixed `--as-of` in the past shifts the relative windows of tasks 2, 6, and 11; for the benchmark, `make big` (as of now) is the better choice.
