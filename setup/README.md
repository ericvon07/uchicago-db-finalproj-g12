# setup/

Starts the four databases in Docker and creates their **empty structure**: tables, collections, indexes, and constraints. No data is loaded here; that is the job of `datagen/` and `pipeline/`.

Run every command from the repo root, after `make install` (`schema.sh` uses `.venv/bin/python` for MongoDB).

## Services

| Database | Image (tested version) | Port on your machine | Credentials | Data volume |
|---|---|---|---|---|
| MySQL | `mysql:8.0` (8.0.46) | **3307** | `root` / `root` | `mysql_data` |
| MongoDB | `mongo:7` (7.0.48) | 27017 | none | `mongo_data` |
| Redis | `redis:7` (7.4.12) | 6379 | none | `redis_data` |
| Neo4j | `neo4j:5` (5.26.33 Community) | 7474 (browser), 7687 (bolt) | `neo4j` / `password123` | `neo4j_data` |

- **MySQL is on port 3307**, not 3306, to avoid clashing with a local MySQL. Inside the container it is still 3306.
- **Data lives in named volumes**, so removing the containers keeps it. Only `make wipe` deletes it.
- **The repo root is mounted read-only at `/work`** in every container.

## Commands

| What | Command |
|---|---|
| Start the databases (waits until all are healthy) | `make up` |
| Check status | `make ps` |
| Create or reset the empty structure (deletes all data) | `make schema` |
| Stop (data is kept) | `make down` |
| Stop and delete all data | `make wipe` |

`make schema` is idempotent: each step drops what exists and recreates it.

## Opening each database

| Database | Command line | GUI |
|---|---|---|
| MySQL | `docker compose -f setup/docker-compose.yml exec mysql mysql -uroot -proot ecommerce` | DBeaver / Workbench at `localhost:3307` |
| MongoDB | `docker compose -f setup/docker-compose.yml exec mongo mongosh ecommerce` | Compass at `mongodb://localhost:27017` |
| Redis | `docker compose -f setup/docker-compose.yml exec redis redis-cli` | — |
| Neo4j | `docker compose -f setup/docker-compose.yml exec neo4j cypher-shell -u neo4j -p password123` | Neo4j Browser at <http://localhost:7474> |

Python code connects through [`pipeline/connections.py`](../pipeline/connections.py).

## What `schema.sh` creates

### MySQL: `mysql/schema.sql`

Drops and recreates the `ecommerce` database with the 13 tables of the Part 1 ERD: `users`, `addresses`, `categories`, `products`, `product_variants`, `carts`, `cart_items`, `orders`, `order_items`, `payments`, `shipping_options`, `shipments`, `returns`. Primary and foreign keys, `UNIQUE` constraints, and `ENUM` values match the ERD. MySQL indexes every key automatically; the only extra index is `orders(order_date)`.

### MongoDB: `mongo/init.py`

Drops and recreates the `ecommerce` database with two collections. A `$jsonSchema` validator requires the fields every document shares and leaves the rest flexible.

| Collection | Required fields | Indexes |
|---|---|---|
| `products` | `product_id`, `name`, `category`, `attributes` (object) | `product_id` (unique), wildcard `attributes.$**` |
| `user_events` | `event_id`, `user_id`, `session_id`, `event_type`, `timestamp` | `event_id` (unique), `(user_id, event_type, timestamp desc)`, `(event_type, product_id)` |

`attributes` changes shape with the category:

```json
{"product_id": 502, "name": "Blue Summer Dress", "category": "Fashion",
 "attributes": {"material": "Cotton", "fit": "Regular", "length": "Midi", "care_instructions": "Machine wash cold"}}
{"product_id": 501, "name": "Wireless Headphones", "category": "Headphones",
 "attributes": {"battery_life_hours": 30, "connectivity": ["Bluetooth 5.3"], "noise_cancelling": false, "weight_g": 250}}
```

Each `event_type` adds its own fields:

| `event_type` | Extra fields |
|---|---|
| `product_view` | `product_id`, `duration_seconds` |
| `product_click` | `product_id`, `source` |
| `search` | `search_term`, `results_count` |
| `cart_add` | `product_id`, `variant_id`, `quantity` |

### Redis: no structure file

Redis has no schema; `schema.sh` only runs `FLUSHALL`. The structure is the key naming convention from Part 1:

| Key | Type | Content | Written by |
|---|---|---|---|
| `session:<session_id>` | hash | `user_id`, `device`, `login_at`; 30-minute TTL | `pipeline/load.py` |
| `cart:<user_id>` | hash | field = `variant_id`, value = quantity (no prices); active carts only | `pipeline/sync.py` |
| `stock:<variant_id>` | string | stock count, copied from MySQL | `pipeline/sync.py` |
| `recent:<user_id>` | list | recently viewed `product_id`s, most recent first, no repeats, max 20 | `pipeline/sync.py` |
| `product_views` | sorted set | member = `product_id`, score = number of views (0 if never viewed) | `pipeline/sync.py` |
| `product:<product_id>` | string | cached product page (JSON), 10-minute TTL | designed in Part 1; no task reads it, so the pipeline does not fill it |

### Neo4j: `neo4j/constraints.cypher`

Deletes every node and relationship and declares uniqueness constraints (each also creates an index) on `User.user_id`, `Product.product_id`, and `Category.category_id`. `pipeline/sync.py` then builds the graph from MySQL and MongoDB:

```text
(:User {user_id, name})     -[:VIEWED {count, last_viewed}]->       (:Product {product_id, name})
(:User)                     -[:PURCHASED {count, last_purchased}]-> (:Product)
(:Product)                  -[:BELONGS_TO]->                        (:Category {category_id, name})
(:Product)                  -[:BOUGHT_TOGETHER {count}]->           (:Product)
```

- `PURCHASED` and `BOUGHT_TOGETHER` skip cancelled orders.
- `BOUGHT_TOGETHER` is stored once per pair (lower `product_id` → higher), so queries match it without direction. `count` = number of orders with both products.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ports are not available ... address already in use` | Another program uses that port. Find it with `sudo lsof -nP -iTCP:<port> -sTCP:LISTEN`, then stop it or change the left side of that port in `docker-compose.yml`. |
| `No module named pymongo` | Run `make install`. |
| `schema.sh` cannot connect | The databases are not up yet. Run `make up`, then `make ps`. |
| A container never becomes `healthy` | Check its logs: `docker compose -f setup/docker-compose.yml logs <service>`. |
