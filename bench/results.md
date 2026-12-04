# Benchmark results

Measured 2026-12-04 06:19 UTC on Darwin arm64, Python 3.13.14. Median of 3 runs, in milliseconds (limit: 2000 ms).

| Task | Stores | Run 1 (ms) | Run 2 (ms) | Run 3 (ms) | Median (ms) | Rows | Under 2 s | Plan |
|---:|---|---:|---:|---:|---:|---:|:---:|---|
| 1 | MySQL + MongoDB | 102.05 | 101.75 | 92.52 | 101.75 | 20123 | yes | [plan](plans/task_01.txt) |
| 2 | MongoDB | 0.54 | 0.41 | 0.37 | 0.41 | 5 | yes | [plan](plans/task_02.txt) |
| 3 | MySQL | 7.81 | 7.81 | 7.33 | 7.81 | 3885 | yes | [plan](plans/task_03.txt) |
| 4 | MySQL | 10.25 | 10.21 | 9.98 | 10.21 | 2516 | yes | [plan](plans/task_04.txt) |
| 5 | Redis | 14.56 | 10.21 | 9.88 | 10.21 | 5000 | yes | [plan](plans/task_05.txt) |
| 6 | MongoDB | 1.03 | 0.51 | 0.51 | 0.51 | 5 | yes | [plan](plans/task_06.txt) |
| 7 | MySQL | 23.58 | 21.07 | 19.98 | 21.07 | 3336 | yes | [plan](plans/task_07.txt) |
| 8 | MySQL | 1.76 | 1.44 | 1.50 | 1.50 | 12 | yes | [plan](plans/task_08.txt) |
| 9 | MySQL | 12.63 | 9.98 | 10.69 | 10.69 | 2 | yes | [plan](plans/task_09.txt) |
| 10 | MySQL | 1.54 | 1.37 | 1.20 | 1.37 | 1 | yes | [plan](plans/task_10.txt) |
| 11 | MySQL | 10.73 | 10.64 | 10.90 | 10.73 | 1 | yes | [plan](plans/task_11.txt) |
| 12 | Neo4j | 105.61 | 36.64 | 29.29 | 36.64 | 3 | yes | [plan](plans/task_12.txt) |
| 13 | MySQL | 56.49 | 45.56 | 50.23 | 50.23 | 10000 | yes | [plan](plans/task_13.txt) |
