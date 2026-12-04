# pipeline/

Moves a generated dataset from `data/<name>/` into the databases. Works for any dataset that follows [`data/README.md`](../data/README.md).

```bash
make small     # or make big: schema + generate + load + sync
make check     # count what each database holds
```

Step by step, `make small` runs:

```bash
bash setup/schema.sh                        # empty databases
.venv/bin/python -m datagen.small.generate  # write data/small/
.venv/bin/python -m pipeline.load small     # data/small/ -> MySQL, MongoDB, Redis sessions
.venv/bin/python -m pipeline.sync           # MySQL + MongoDB -> Redis copies, Neo4j graph
```

| File | What it does |
|---|---|
| `connections.py` | Connects to each database with the settings of `setup/docker-compose.yml`. |
| `load.py` | Loads the CSVs into MySQL (parents before children), the JSONL files into MongoDB, and the sessions into Redis. Expects empty databases and stops if data is already there. |
| `sync.py` | Rebuilds the derived copies from scratch: Redis carts, stock, recently viewed, and view counts, and the whole Neo4j graph. Keeps the Redis sessions. |
| `check.py` | Prints row, document, key, node, and relationship counts. |

The Redis keys and the graph model are described in [`setup/README.md`](../setup/README.md#redis-no-structure-file).
