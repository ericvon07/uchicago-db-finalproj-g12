# uchicago-db-finalproj-g12

Final project for the Databases class (Group 12): the backend of an e-commerce platform for Sarah, built on four databases. Each database holds the data its model fits best.

| Database | Type | Role |
|---|---|---|
| MySQL 8.0 | Relational | Source of truth for transactional data: users, products, variants and stock, carts, orders, payments, shipping, returns |
| MongoDB 7 | Document | Source of truth for product attributes (which vary by category) and user behavior events |
| Redis 7 | Key-value | Sessions, plus fast copies of active carts, stock, recently viewed products, and view counts |
| Neo4j 5 | Graph | Copy of purchases and views as relationships, for recommendations and co-purchase queries |

All stores share the identifiers issued by MySQL (`user_id`, `product_id`, `variant_id`, `order_id`) where applicable.

## Quick start

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running), Python 3.12+, Make, and a Bash-compatible environment. Windows users can use WSL 2 with Ubuntu.

Run every command from the repo root.

### Small dataset (Part 2)

```bash
make install   # once: Python environment and packages
make small     # start the databases, create the structure, load the small dataset
make check     # count what each database holds
```

The small dataset contains a hand-written fixture with predefined shopping scenarios and edge cases for developing and verifying the Part 2 queries.

### Full-scale dataset (Part 3)

```bash
make install   # once: Python environment and packages
make big       # generate, initialize, load, and synchronize the full dataset
make check     # count what each database holds
make validate  # verify dataset requirements and cross-database consistency
```

The full-scale generator preserves the original fixture, including Sarah's shopping history, and extends it with seeded synthetic data.

Note: `make small` and `make big` reset the existing local database contents before loading their respective datasets.

### Performance evaluation (Part 3)

```bash
make bench     # time the 13 tasks (median of 3 runs), before and after the optimizations
```

Run it after `make big`. It writes the before/after results table to [`bench/results.md`](bench/results.md) and the execution plans to `bench/plans/`. The optimization indexes are in `bench/optimizations.py`. Details are in [`bench/README.md`](bench/README.md).

To generate the full dataset without loading it into the databases:

```bash
make generate-big
```

`make` alone lists the available commands. Details, ports and credentials are in [`setup/README.md`](setup/README.md).

## Full-scale dataset results

The full-scale dataset successfully meets all minimum data generation requirements specified in Part 3.

| Entity | Required minimum | Generated count |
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
| Sessions | — | 15,011 |

Redis sessions are temporary and expire after 30 minutes. The session count above represents the number of generated session records.

Redis caches and Neo4j nodes and relationships are constructed from the source databases through the synchronization pipeline.

### Data validation

The generator was successfully tested at two scales:

| Dataset | Users | Products | Orders | Events | Validation |
|---|---:|---:|---:|---:|---:|
| Reduced | 100 | 100 | 1,000 | 5,000 | 30/30 passed |
| Full-scale | 10,000 | 5,000 | 100,000 | 500,000 | 30/30 passed |

Validation checks cover:

- Minimum dataset sizes
- Historical timestamp ranges
- Sarah's required shopping history
- Relational integrity and order total calculations
- Product diversity and variant consistency
- Shared identifiers across databases
- Redis inventory, cart, and product view consistency
- Neo4j user, product, and view consistency

Both datasets successfully passed all 30 implemented validation checks after loading and synchronization.

Recorded generation statistics, database counts, validation results, and data distributions are available in [`datagen/big/results/`](datagen/big/results/).

## Reproducibility

The full-scale generator uses a default random seed of 42. Dataset sizes, the random seed, and the reference timestamp are configurable through command-line arguments.

Generation parameters and actual record counts are recorded in `data/big/metadata.json`.

To reproduce the validated full-scale dataset using the same generator version and dependencies:

```bash
.venv/bin/python -m datagen.big.generate \
  --seed 42 \
  --as-of "2026-12-03T05:59:46+00:00"

make schema
.venv/bin/python -m pipeline.load big
.venv/bin/python -m pipeline.sync
make check
make validate
```

For queries involving relative date ranges, a fresh dataset can be generated using `make big`.

Generated CSV and JSONL files are excluded from Git because they can be reproduced locally using the generator.

See [`datagen/README.md`](datagen/README.md) and [`datagen/big/README.md`](datagen/big/README.md) for implementation details, testing instructions, and generation methodology.

## Repository layout

```text
.
├── README.md                    project overview and quick start (this file)
├── Makefile                     project commands (`make` lists them)
├── requirements.txt             Python packages used by the scripts
│
├── setup/                       start the databases and create their empty structure
│   ├── README.md                ports, credentials, commands, and what each store contains
│   ├── docker-compose.yml       the four database containers
│   ├── schema.sh                applies the structure files below to all four stores
│   ├── mysql/schema.sql         MySQL tables, keys, and indexes (from the Part 1 ERD)
│   ├── mongo/init.py            MongoDB collections, validators, and indexes
│   └── neo4j/constraints.cypher Neo4j uniqueness constraints
│
├── datagen/                     synthetic data generators
│   ├── README.md                data generation overview
│   ├── common/                  code and data shared by both generators
│   ├── small/                   small dataset for writing and checking queries
│   └── big/                     full-scale dataset generator for Part 3
│       ├── README.md            implementation and execution instructions
│       ├── __init__.py          Python package initialization
│       ├── customers.py         synthetic users and addresses
│       ├── catalog.py           products, variants, inventory, and attributes
│       ├── transactions.py      carts, orders, payments, shipments, and returns
│       ├── events.py            behavioral events and active sessions
│       ├── generate.py          integrated data generation
│       └── validate.py          dataset and cross-database validation
│       └── results/             recorded generation statistics and validation evidence
│
├── data/                        generator output (git-ignored, except its README)
├── pipeline/                    loads generated data and builds the derived stores
├── queries/                     the 13 Part 2 tasks, one folder each (`make run T=03`)
└── bench/                       Part 3 runtimes and execution plans
```