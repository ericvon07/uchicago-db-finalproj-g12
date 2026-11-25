# pipeline/

Moves a generated dataset from `data/<name>/` into the databases. Works for any dataset that follows [`data/README.md`](../data/README.md).

```bash
make small     # schema + generate + load + sync, all in one
make check     # count what each database holds
```

Step by step, `make small` runs:

```bash
bash setup/schema.sh                        # start from empty databases
.venv/bin/python -m datagen.small.generate  # write data/small/
.venv/bin/python -m pipeline.load small     # data/small/ -> MySQL, MongoDB, Redis sessions
.venv/bin/python -m pipeline.sync           # MySQL + MongoDB -> Redis copies, Neo4j graph
```

| File | What it does |
|---|---|
| `connections.py` | Connects to each database, with the settings of `setup/docker-compose.yml`. |
| `load.py` | Loads the CSV files into MySQL (in foreign-key order), the JSONL files into MongoDB, and the sessions into Redis. |
| `check.py` | Prints row, document, key, node, and relationship counts per database. |
| `sync.py` | Builds the derived copies from MySQL and MongoDB: Redis carts, stock, recently viewed, view counts, and the Neo4j graph. Rebuilds from scratch on every run; keeps the Redis sessions. |

`load` expects empty databases. If you load twice, it stops and asks you to run `schema.sh` again.
