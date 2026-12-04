# bench/

Performance evaluation for Part 3: runs the 13 Part 2 tasks from `queries/` against the full-scale dataset and records, for each task, the runtime and the execution plan, before and after the optimizations in `optimizations.py`.

```bash
make big      # once: generate, load, and synchronize the full dataset
make bench    # time the 13 tasks before and after the optimizations, and save the plans
```

## What it measures

`make bench` measures every task twice: **before**, with the schema in `setup/` (it first drops the optimization indexes if they exist), and **after**, with the indexes in `optimizations.py`. The indexes stay applied when it ends; `make unoptimize` drops them and `make optimize` creates them again. `make schema` also recreates the databases without them.

In each phase:

- **Runtime**: each task runs 3 times; the three runtimes and their median are recorded. A runtime covers sending the query from a Python client and fetching every result row.
- **Execution plan**, where the store provides one: `EXPLAIN ANALYZE` in MySQL, `explain("executionStats")` in MongoDB, `PROFILE` in Neo4j. Redis has no plan.

How each kind of task runs:

| Tasks | How |
|---|---|
| MySQL (3, 4, 7–11, 13) and Neo4j (12) | The query file in `queries/` runs unchanged. |
| 1 (MySQL + MongoDB) and 5 (Redis) | Their Python file runs as it is, so the time includes its connections, the code that combines the stores, and printing the rows. |
| MongoDB (2, 6) | The files in `queries/` are written for mongosh, which Python cannot run, so `mongo_tasks.py` holds the same queries in pymongo. Keep both in sync. |

## Files

| File | Content |
|---|---|
| `run.py` | The runner: times each task in both phases, takes the median, saves the plans |
| `optimizations.py` | The optimization indexes (4 in MySQL, 1 in MongoDB), with `apply` and `drop` |
| `mongo_tasks.py` | The MongoDB queries of tasks 1, 2 and 6 in pymongo, and their `explain` |
| `results.md` | Results table: the three runs and the median per task, before and after, and the change |
| `results.json` | The same results as data |
| `plans/task_NN_before.txt`, `plans/task_NN_after.txt` | The saved execution plan of each task in each phase |

`make bench` overwrites `results.md`, `results.json`, and `plans/`. Runtimes change slightly on every run, so the plan files of MySQL and MongoDB tasks also change, because they include execution times.

## Optimizations

| Index | For |
|---|---|
| `carts(status)` | Task 7: read only the active carts |
| `carts(created_at, status)` | Task 11: read only the carts of the last 30 days, from the index alone. The task's filter was also rewritten as `created_at >= CURDATE() - INTERVAL 30 DAY`, because a function on the column prevents the use of an index |
| `users(name)` | Tasks 8, 9, 10: find Sarah without scanning `users` |
| `product_variants(stock_quantity)` | Task 3: read only the low-stock variants |
| MongoDB `products.category` | Task 1: read only the fashion products |

## Results

Every task finishes far below the 2-second target, before and after. The indexes cut the medians of tasks 7 to 11 by 43% to 97%; for tasks 1 and 3 the plan changes but the runtime does not, because it is dominated by returning a large result. See [`results.md`](results.md) for the numbers and the report for the analysis.

Note for grading: an AI coding assistant was used to help write `run.py` and `mongo_tasks.py`.
