# bench/

Performance evaluation for Part 3. Status: planned.

Runs the 13 Part 2 tasks from `queries/` against the big dataset (`data/big/`) and records, for each task:

- **Runtime**: the median of 3 runs. For tasks that use several stores, the total time including the application code that combines the results.
- **Execution plan**, where the store provides one: `EXPLAIN` / `EXPLAIN ANALYZE` in MySQL, `explain()` in MongoDB, `PROFILE` in Neo4j. Redis has no plan.

Target: every task under **2 seconds**. If a task is slower, identify the bottleneck, apply an optimization (an index, a denormalization, or a cache), and record the runtime again after the change.

## Planned

| Piece | Content |
|---|---|
| runner | Runs each task 3 times, takes the median, and saves the plan |
| results | One table with task, store(s), runtime before, optimization applied, runtime after |
| plans | The saved execution plans, one file per task |

Optimizations go in their own files (for example, extra index scripts) instead of editing `setup/`, so the "before" and "after" runs stay reproducible.
