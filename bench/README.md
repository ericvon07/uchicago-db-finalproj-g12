# bench/

Part 3 performance evaluation: runs the 13 tasks from `queries/` on the full-scale dataset and records each task's runtime and execution plan, before and after the indexes in `optimizations.py`.

```bash
make big      # once: generate, load, and sync the full dataset
make bench    # measure before and after, write results.md, results.json, and plans/
```

## How it measures

`make bench` runs two phases. **Before** uses the schema in `setup/` (it first drops the optimization indexes if present); **after** adds the indexes in `optimizations.py`. The indexes stay applied at the end: `make unoptimize` drops them, `make optimize` recreates them, and `make schema` also resets without them.

In each phase, for each task:

- **Runtime**: 3 runs; all three and the median are recorded. A run covers sending the query from Python and fetching every result row.
- **Execution plan**: `EXPLAIN ANALYZE` in MySQL, `explain("executionStats")` in MongoDB, `PROFILE` in Neo4j. Redis has no plan.

| Tasks | What runs |
|---|---|
| MySQL (3, 4, 7–11, 13), Neo4j (12) | The query file in `queries/`, unchanged |
| 1 (MySQL + MongoDB), 5 (Redis) | Their Python file as is, so the time includes connecting, combining stores, and printing |
| MongoDB (2, 6) | The same queries in pymongo (`mongo_tasks.py`), since Python cannot run mongosh files |

## Files

| File | Content |
|---|---|
| `run.py` | The runner: both phases, medians, plans, results |
| `optimizations.py` | The indexes (4 in MySQL, 1 in MongoDB), with `apply` and `drop` |
| `mongo_tasks.py` | Tasks 2 and 6 in pymongo, and the MongoDB `explain` for tasks 1, 2, and 6 |
| `results.md`, `results.json` | Per task: the three runs and the median, before and after, and the change |
| `plans/task_NN_{before,after}.txt` | Each task's execution plan in each phase |

`make bench` overwrites `results.*` and `plans/`. MySQL and MongoDB plans include timings, so they change slightly on every run.

## Optimizations

| Index | For |
|---|---|
| MySQL `carts(status)` | Task 7: read only active carts |
| MySQL `carts(created_at, status)` | Task 11: read the last 30 days of carts from the index alone. The filter was also rewritten as `created_at >= CURDATE() - INTERVAL 30 DAY`, because a function on the column prevents index use |
| MySQL `users(name)` | Tasks 8, 9, 10: find Sarah without scanning `users` |
| MySQL `product_variants(stock_quantity)` | Task 3: read only low-stock variants |
| MongoDB `products.category` | Task 1: read only fashion products |

## Results

Every task finishes far below the 2-second limit, before and after. The indexes cut the medians of tasks 7 to 11 by 43% to 97%. Tasks 1 and 3 get a better plan but the same runtime, because returning their large results dominates. Numbers in [`results.md`](results.md); analysis in the report.

Note for grading: an AI coding assistant helped write `run.py` and `mongo_tasks.py`.
