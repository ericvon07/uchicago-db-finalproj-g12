# uchicago-db-finalproj-g12

Databases final project, Group 12: the backend of an e-commerce platform built on four databases. Each one holds the data its model fits best, and all of them share the ids issued by MySQL (`user_id`, `product_id`, `variant_id`, `order_id`).

| Database | Docker image | Tested version | Role |
|---|---|---|---|
| MySQL | `mysql:8.0` | 8.0.46 | Source of truth for transactions: users, products, variants and stock, carts, orders, payments, shipping, returns |
| MongoDB | `mongo:7` | 7.0.48 | Source of truth for product attributes (they vary by category) and user behavior events |
| Redis | `redis:7` | 7.4.12 | Sessions, plus fast copies of active carts, stock, recently viewed products, and view counts |
| Neo4j | `neo4j:5` | 5.26.33 Community | Copy of purchases and views as a graph, for recommendation and co-purchase queries |

Python 3.12+ with `pymysql`, `pymongo`, `redis`, and `neo4j` (see `requirements.txt`).

## Where to find each deliverable

| Deliverable | Location |
|---|---|
| MySQL schema (DDL) | [`setup/mysql/schema.sql`](setup/mysql/schema.sql) |
| MongoDB document structure | [`setup/mongo/init.py`](setup/mongo/init.py), described in [`setup/README.md`](setup/README.md#mongodb-mongoinitpy) |
| Redis key-value structure | [`setup/README.md`](setup/README.md#redis-no-structure-file) |
| Neo4j graph model | [`setup/neo4j/constraints.cypher`](setup/neo4j/constraints.cypher), described in [`setup/README.md`](setup/README.md#neo4j-neo4jconstraintscypher) |
| Data generators | [`datagen/`](datagen/) (small fixture and full-scale generator) |
| Loading and syncing the stores | [`pipeline/`](pipeline/) |
| The 13 Part 2 queries | [`queries/`](queries/), one folder per task |
| Code that combines stores | [`queries/01_fashion_products_attributes/app.py`](queries/01_fashion_products_attributes/app.py) (MySQL + MongoDB) |
| Part 3 benchmark | [`bench/`](bench/) |

## Setup

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running), Python 3.12+, Make, and Bash. On Windows, use WSL 2. Run every command from the repo root.

```bash
make install   # once: create .venv and install the Python packages
```

Then load one of the two datasets. Both commands start the databases, recreate the empty structure (**deleting any existing data**), and load and sync the data.

```bash
make small     # Part 2: hand-written fixture, small enough to check results by eye
make big       # Part 3: fixture + seeded synthetic data at full scale
make check     # count what each database holds
```

Ports and credentials are in [`setup/README.md`](setup/README.md). Every command is defined in the [`Makefile`](Makefile).

## Running the queries

```bash
make run T=03                                   # one task
for t in 01 02 03 04 05 06 07 08 09 10 11 12 13; do make run T=$t; done   # all 13
```

`make run` runs the task's `app.py` if it has one (it combines stores), otherwise each query file in the folder with that store's shell. The queries work on either dataset.

Tasks 2, 6, and 11 use windows relative to today ("past 30 days"). Data timestamps are relative to when the data was generated, so rerun `make small` or `make big` if the data is a few days old.

## Part 3: full-scale dataset and performance

```bash
make big        # generate, load, and sync the full dataset
make validate   # 30 checks: sizes, Sarah's history, integrity, cross-store consistency
make bench      # time the 13 tasks before and after the optimization indexes
```

| Entity | Required | Generated |
|---|---:|---:|
| Users | 10,000 | 10,000 |
| Products | 5,000 | 5,000 |
| Orders | 100,000 | 100,000 |
| User events | 500,000 | 500,000 |

All 30 validation checks pass. Every task runs well under the 2-second limit, before and after the indexes.

- Generator, full counts, validation, and how to reproduce the exact dataset (seed 42): [`datagen/big/README.md`](datagen/big/README.md)
- Recorded outputs: [`datagen/big/results/`](datagen/big/results/)
- Runtimes and execution plans: [`bench/README.md`](bench/README.md), [`bench/results.md`](bench/results.md)

## Repository layout

```text
.
├── Makefile          project commands
├── requirements.txt  Python packages
├── setup/            Docker Compose and the empty structure of each database
├── datagen/          data generators (small/, big/, common/)
├── data/             generated files (git-ignored; format contract in data/README.md)
├── pipeline/         loads data/ into the databases and builds the derived copies
├── queries/          the 13 Part 2 tasks, one folder each
└── bench/            Part 3 runtimes, indexes, and execution plans
```
