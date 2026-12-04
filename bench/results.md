# Benchmark results

Measured 2026-12-04 05:48 UTC on Darwin arm64, Python 3.13.14. Median of 3 runs, in milliseconds (limit: 2000 ms).

| Task | Stores | Run 1 (ms) | Run 2 (ms) | Run 3 (ms) | Median (ms) | Rows | Under 2 s | Plan |
|---:|---|---:|---:|---:|---:|---:|:---:|---|
| 1 | MySQL + MongoDB | 98.17 | 95.19 | 87.47 | 95.19 | 20123 | yes | [plan](plans/task_01.txt) |
| 2 | MongoDB | 0.70 | 0.34 | 0.40 | 0.40 | 5 | yes | [plan](plans/task_02.txt) |
| 3 | MySQL | 7.57 | 7.82 | 7.45 | 7.57 | 3885 | yes | [plan](plans/task_03.txt) |
| 4 | MySQL | 9.74 | 10.12 | 9.84 | 9.84 | 2516 | yes | [plan](plans/task_04.txt) |
| 5 | Redis | 17.00 | 10.10 | 9.73 | 10.10 | 4999 | yes | [plan](plans/task_05.txt) |
| 6 | MongoDB | 1.17 | 0.41 | 0.34 | 0.41 | 5 | yes | [plan](plans/task_06.txt) |
| 7 | MySQL | 24.98 | 22.15 | 19.26 | 22.15 | 3336 | yes | [plan](plans/task_07.txt) |
| 8 | MySQL | 1.91 | 1.33 | 1.31 | 1.33 | 12 | yes | [plan](plans/task_08.txt) |
| 9 | MySQL | 19.74 | 10.08 | 10.63 | 10.63 | 2 | yes | [plan](plans/task_09.txt) |
| 10 | MySQL | 1.45 | 1.20 | 1.31 | 1.31 | 1 | yes | [plan](plans/task_10.txt) |
| 11 | MySQL | 10.84 | 10.45 | 10.61 | 10.61 | 1 | yes | [plan](plans/task_11.txt) |
| 12 | Neo4j | 38.13 | 27.35 | 24.74 | 27.35 | 3 | yes | [plan](plans/task_12.txt) |
| 13 | MySQL | 44.23 | 40.78 | 41.36 | 41.36 | 10000 | yes | [plan](plans/task_13.txt) |
