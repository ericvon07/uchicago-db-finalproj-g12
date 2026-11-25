# setup/

Starts the four databases in Docker and creates their **empty structure**: tables, collections, indexes, and constraints. No data is loaded here; that is the job of `datagen/` and `pipeline/`.

Run every command from the **repo root**.

## Prerequisites

- **Docker Desktop**, open and running.
- **Python 3.10+** with the project environment: `python3 -m venv .venv` and then `.venv/bin/pip install -r requirements.txt`. `schema.sh` uses `.venv/bin/python` to set up MongoDB.

## Services

| Database | Image | Port on your machine | Credentials | Data volume |
|---|---|---|---|---|
| MySQL | `mysql:8.0` | **3307** | `root` / `root` | `mysql_data` |
| MongoDB | `mongo:7` | 27017 | none | `mongo_data` |
| Redis | `redis:7` | 6379 | none | `redis_data` |
| Neo4j | `neo4j:5` | 7474 (browser), 7687 (bolt) | `neo4j` / `password123` | `neo4j_data` |

- **MySQL listens on 3307 on your machine** (3306 inside the container). Many of us have a local MySQL from the class already on 3306, so the project uses 3307 to avoid the conflict. Clients outside the container (Python, DBeaver, Workbench) use 3307. Commands run inside the container (`docker compose exec mysql ...`) still use 3306.
- **Data lives in named volumes**, not in the containers. Removing the containers keeps the data; only `down -v` deletes it.
- **The repo root is mounted read-only at `/work`** in every container, so a container can read project files directly.

## Commands

| What | Command |
|---|---|
| Start the databases | `docker compose -f setup/docker-compose.yml up -d --wait` |
| Check status (all should be `healthy`) | `docker compose -f setup/docker-compose.yml ps` |
| Create or reset the empty structure | `bash setup/schema.sh` |
| Stop (data is kept) | `docker compose -f setup/docker-compose.yml down` |
| Stop and delete all data | `docker compose -f setup/docker-compose.yml down -v` |

`up --wait` returns only when every healthcheck passes, so the next command can assume the databases accept connections. MySQL takes about 20–30 seconds on a fresh start.

`schema.sh` is **idempotent**: each step drops what exists and recreates it, so running it once or many times gives the same result. Use it any time you want a clean, empty structure.

## Opening each database

| Database | Command line | GUI |
|---|---|---|
| MySQL | `docker compose -f setup/docker-compose.yml exec mysql mysql -uroot -proot ecommerce` | DBeaver or MySQL Workbench at `localhost:3307` |
| MongoDB | `docker compose -f setup/docker-compose.yml exec mongo mongosh ecommerce` | MongoDB Compass at `mongodb://localhost:27017` |
| Redis | `docker compose -f setup/docker-compose.yml exec redis redis-cli` | — |
| Neo4j | `docker compose -f setup/docker-compose.yml exec neo4j cypher-shell -u neo4j -p password123` | Neo4j Browser at http://localhost:7474 |

From Python (on your machine):

```python
pymysql.connect(host="127.0.0.1", port=3307, user="root", password="root", database="ecommerce")
pymongo.MongoClient("mongodb://localhost:27017")["ecommerce"]
redis.Redis(host="localhost", port=6379, decode_responses=True)
neo4j.GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password123"))
```

## What `schema.sh` creates

### MySQL: `mysql/schema.sql`

Drops and recreates the `ecommerce` database with the 13 tables of the Part 1 ERD: same columns, types, primary and foreign keys, `UNIQUE` constraints, and `ENUM` values. MySQL indexes every primary key, unique column, and foreign key automatically. The only extra index is `orders(order_date)`.

### MongoDB: `mongo/init.py`

Drops and recreates the `ecommerce` database with two collections. Each has a `$jsonSchema` validator that requires the fields every document shares and leaves the rest flexible.

| Collection | Required fields | Indexes |
|---|---|---|
| `products` | `product_id`, `name`, `category`, `attributes` (object; shape varies by category) | `product_id` (unique), wildcard on `attributes.$**` |
| `user_events` | `event_id`, `user_id`, `session_id`, `event_type`, `timestamp` | `event_id` (unique), `(user_id, event_type, timestamp desc)`, `(event_type, product_id)` |

`event_type` must be one of `product_view`, `search`, `product_click`, `cart_add`.

### Redis: no structure file

Redis has no schema. `schema.sh` only runs `FLUSHALL` to delete every key. The structure is the key naming convention from Part 1:

| Key | Type | Content |
|---|---|---|
| `session:<session_id>` | hash | `user_id`, `device`, `login_at`; 30-minute TTL |
| `cart:<user_id>` | hash | field = `variant_id`, value = quantity (no prices) |
| `stock:<variant_id>` | string | stock count, copied from MySQL |
| `recent:<user_id>` | list | recently viewed `product_id`s, most recent first, capped at 20 |
| `product_views` | sorted set | member = `product_id`, score = number of views |
| `product:<product_id>` | string | cached product page (JSON); 10-minute TTL |

### Neo4j: `neo4j/constraints.cypher`

Deletes every node and relationship and declares uniqueness constraints on `User.user_id`, `Product.product_id`, and `Category.category_id`. Each constraint also creates an index. Nodes and relationships are created later by the pipeline:

```
(:User)-[:VIEWED {count, last_viewed}]->(:Product)
(:User)-[:PURCHASED {count, last_purchased}]->(:Product)
(:Product)-[:BELONGS_TO]->(:Category)
(:Product)-[:BOUGHT_TOGETHER {count}]->(:Product)
```

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `ports are not available ... address already in use` | Something else on your machine uses that port. Find it with `sudo lsof -nP -iTCP:<port> -sTCP:LISTEN`, then stop it or change the left side of that port in `docker-compose.yml`. |
| `No module named pymongo` | The Python environment is missing. Run `.venv/bin/pip install -r requirements.txt`. |
| `schema.sh` fails to connect | The databases are not up yet. Run `up -d --wait` first and check `ps`. |
| A container never becomes `healthy` | See its logs: `docker compose -f setup/docker-compose.yml logs <service>`. |
