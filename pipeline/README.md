# pipeline/

Moves a generated dataset from `data/<name>/` into the databases. Works the same for `small` and `big`, as long as the files follow [`data/README.md`](../data/README.md). Status: planned.

```
data/<name>/ ──► load ──► MySQL + MongoDB (+ Redis sessions)
                               │
                               ▼
                             sync ──► Redis + Neo4j
```

| Step | Content |
|---|---|
| load | Reads the CSV and JSONL files and inserts them into MySQL (in foreign-key order), MongoDB, and the Redis sessions |
| sync | Reads MySQL and MongoDB and builds the derived copies: Redis carts, stock, recently viewed, and view counts; the Neo4j graph |

`sync` plays the role of the background jobs described in Part 1: every derived copy can be rebuilt from its source at any time.

Run `bash setup/schema.sh` first to start from an empty structure.
