# bench/

Performance evaluation for Part 3: runs the 13 Part 2 tasks from `queries/` against the full-scale dataset and records, for each task, the runtime and the execution plan.

```bash
make big      # once: generate, load, and synchronize the full dataset
make bench    # time the 13 tasks and save the plans
```

## What it measures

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
| `run.py` | The runner: times each task, takes the median, saves the plan |
| `mongo_tasks.py` | The MongoDB queries of tasks 1, 2 and 6 in pymongo, and their `explain` |
| `results.md` | Results table: the three runs, the median, and the rows returned per task |
| `results.json` | The same results as data |
| `plans/task_NN.txt` | The saved execution plan of each task |

`make bench` overwrites `results.md`, `results.json`, and `plans/`. Runtimes change slightly on every run, so the plan files of MySQL and MongoDB tasks also change, because they include execution times.

## Results

Every task finishes far below the 2-second target (the slowest median is about 0.1 s), so no optimization was applied. See [`results.md`](results.md) for the numbers and the report for the plan summaries and the optimizations we would apply at a larger scale.

Note for grading: an AI coding assistant was used to help write `run.py` and `mongo_tasks.py`.
