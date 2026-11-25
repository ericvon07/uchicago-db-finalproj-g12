# uchicago-db-finalproj-g12

Final project for the Databases class (Group 12): the backend of an e-commerce platform for Sarah, built on four databases. Each database holds the data its model fits best.

| Database | Type | Role |
|---|---|---|
| MySQL 8.0 | Relational | Source of truth for transactional data: users, products, variants and stock, carts, orders, payments, shipping, returns |
| MongoDB 7 | Document | Source of truth for product attributes (which vary by category) and user behavior events |
| Redis 7 | Key-value | Sessions, plus fast copies of active carts, stock, recently viewed products, and view counts |
| Neo4j 5 | Graph | Copy of purchases and views as relationships, for recommendations and co-purchase queries |

All stores share the identifiers issued by MySQL (`user_id`, `product_id`, `variant_id`, `order_id`).

## Quick start

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running) and Python 3.12+. Run every command from the repo root.

```bash
make install   # once: Python environment and packages
make small     # start the databases, create the structure, load the small dataset
make check     # count what each database holds
```

`make` alone lists every command. Details, ports and credentials are in [`setup/README.md`](setup/README.md).

## Repository layout

```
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
│   ├── common/                  definitions shared by both generators (planned)
│   ├── small/                   small dataset for writing and checking queries (planned)
│   └── big/                     full-scale dataset for Part 3 (planned)
│
├── data/                        generator output (git-ignored, except its README)
├── pipeline/                    loads generated data and builds the derived stores (planned)
├── queries/                     the 13 Part 2 tasks (planned)
└── bench/                       Part 3 runtimes and execution plans (planned)
```
