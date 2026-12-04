"""
Part 3 performance evaluation: times the 13 Part 2 tasks on the loaded dataset.

Run from the repo root, with the databases up and the big dataset loaded:

    make bench            (or: .venv/bin/python -m bench.run)

It measures every task twice: "before", without the optimizations in
bench/optimizations.py, and "after", with them. The optimizations stay applied
when it ends. In each phase, for each task, it:
  - runs the task RUNS times and records every runtime and the median;
  - saves the execution plan to bench/plans/ (EXPLAIN ANALYZE in MySQL,
    explain("executionStats") in MongoDB, PROFILE in Neo4j; Redis has none);
and then it writes the before/after table to bench/results.md and bench/results.json.

What is timed: sending the query from Python and fetching every result row.
  - MySQL and Neo4j tasks run the query file in queries/ unchanged.
  - Tasks with Python code (1: app.py, 5: redis_query.py) run that file as it
    is, so the time includes its connections, the code that combines the
    stores, and printing the rows (output is discarded).
  - MongoDB tasks 2 and 6 are written for mongosh, which Python cannot run, so
    bench/mongo_tasks.py holds the same queries in pymongo.
"""

import contextlib
import io
import json
import platform
import runpy
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from bench import mongo_tasks, optimizations
from pipeline import connections

RUNS = 3
LIMIT_SECONDS = 2.0
ROOT = Path(__file__).resolve().parent.parent
QUERIES = ROOT / "queries"
PLANS = ROOT / "bench" / "plans"

# (task number, folder in queries/, stores, kind)
TASKS = [
    (1, "01_fashion_products_attributes", "MySQL + MongoDB", "python"),
    (2, "02_sarah_recent_views", "MongoDB", "mongo"),
    (3, "03_low_stock_variants", "MySQL", "mysql"),
    (4, "04_fashion_blue_or_large", "MySQL", "mysql"),
    (5, "05_product_page_views", "Redis", "python"),
    (6, "06_sarah_search_terms", "MongoDB", "mongo"),
    (7, "07_active_carts", "MySQL", "mysql"),
    (8, "08_sarah_orders", "MySQL", "mysql"),
    (9, "09_sarah_returns", "MySQL", "mysql"),
    (10, "10_sarah_days_between_purchases", "MySQL", "mysql"),
    (11, "11_unconverted_carts_pct", "MySQL", "mysql"),
    (12, "12_bought_with_headphones", "Neo4j", "neo4j"),
    (13, "13_users_last_purchase", "MySQL", "mysql"),
]


# ---------- MySQL ----------

def sql_statements(folder: str, filename: str = "mysql.sql") -> list[str]:
    text = (QUERIES / folder / filename).read_text()
    return [s for s in text.split(";") if s.strip()]


def run_mysql(conn: Any, folder: str) -> int:
    with conn.cursor() as cursor:
        for statement in sql_statements(folder):
            cursor.execute(statement)
        return len(cursor.fetchall())


def plan_mysql(conn: Any, folder: str, filename: str = "mysql.sql") -> str:
    parts = []
    with conn.cursor() as cursor:
        for statement in sql_statements(folder, filename):
            cursor.execute("EXPLAIN ANALYZE " + statement)
            parts.append("\n".join(str(row[0]) for row in cursor.fetchall()))
    return "\n\n".join(parts)


# ---------- Neo4j ----------

def cypher(folder: str) -> str:
    return (QUERIES / folder / "neo4j.cypher").read_text().strip().rstrip(";")


def run_neo4j(driver: Any, folder: str) -> int:
    with driver.session() as session:
        return len(session.run(cypher(folder)).data())


def plan_neo4j(driver: Any, folder: str) -> str:
    with driver.session() as session:
        result = session.run("PROFILE " + cypher(folder))
        result.data()
        profile = result.consume().profile or {}
    lines: list[str] = []

    def walk(node: dict[str, Any], depth: int) -> None:
        args = node.get("args", {})
        details = args.get("Details", "")
        lines.append(
            f"{'  ' * depth}+ {node.get('operatorType', '?')}"
            f"  rows={node.get('rows', args.get('Rows', '?'))}"
            f"  dbHits={node.get('dbHits', args.get('DbHits', '?'))}"
            + (f"  | {details}" if details else "")
        )
        for child in node.get("children", []):
            walk(child, depth + 1)

    if profile:
        walk(profile, 0)
        table = profile.get("args", {}).get("string-representation")
        if table:
            lines += ["", "Plan as printed by Neo4j:", str(table)]
    return "\n".join(lines) or "no profile returned"


# ---------- Python tasks (app.py / redis_query.py) ----------

class LineCounter(io.TextIOBase):
    """Discards what is printed and counts the lines."""

    def __init__(self) -> None:
        self.lines = 0

    def write(self, text: str) -> int:
        self.lines += text.count("\n")
        return len(text)


def run_python(folder: str) -> int:
    files = sorted((QUERIES / folder).glob("*.py"))
    script = next((f for f in files if f.name == "app.py"), files[0])
    counter = LineCounter()
    with contextlib.redirect_stdout(counter):
        runpy.run_path(str(script), run_name="__main__")
    return counter.lines


# ---------- Timing ----------

def measure(run: Callable[[], int]) -> tuple[list[float], int]:
    times, rows = [], 0
    for _ in range(RUNS):
        start = time.perf_counter()
        rows = run()
        times.append(time.perf_counter() - start)
    return times, rows


def measure_all(phase: str) -> list[dict[str, Any]]:
    """Times every task and saves its plan as bench/plans/task_NN_<phase>.txt."""
    print(f"\n== {phase}")
    mysql = connections.mysql()
    mysql.autocommit(True)  # no open transaction, so indexes can be created or dropped later
    mongo = connections.mongo()
    neo4j = connections.neo4j()
    results = []

    for number, folder, stores, kind in TASKS:
        plan_file = PLANS / f"task_{number:02d}_{phase}.txt"
        if kind == "mysql":
            times, rows = measure(lambda: run_mysql(mysql, folder))
            plan = plan_mysql(mysql, folder)
        elif kind == "neo4j":
            times, rows = measure(lambda: run_neo4j(neo4j, folder))
            plan = plan_neo4j(neo4j, folder)
        elif kind == "mongo":
            times, rows = measure(lambda: mongo_tasks.run(mongo, number))
            plan = mongo_tasks.plan(mongo, number)
        else:
            times, rows = measure(lambda: run_python(folder))
            if number == 1:
                plan = (
                    "MySQL part (EXPLAIN ANALYZE):\n"
                    + plan_mysql(mysql, folder)
                    + "\n\nMongoDB part (explain executionStats):\n"
                    + mongo_tasks.plan(mongo, number)
                )
            else:
                plan = (
                    "Redis has no execution plan. The task is one command, "
                    "ZRANGE product_views 0 -1 REV WITHSCORES, on a sorted set: "
                    "O(log N + M) for N members and M returned."
                )
        plan_file.write_text(plan + "\n")
        times = [round(t, 6) for t in times]
        median = statistics.median(times)
        results.append(
            {
                "task": number,
                "folder": folder,
                "stores": stores,
                "runs_seconds": times,
                "median_seconds": median,
                "rows": rows,
                "under_limit": median < LIMIT_SECONDS,
                "plan_file": f"bench/plans/{plan_file.name}",
            }
        )
        print(
            f"task {number:>2}  {stores:<16} median {median * 1000:8.2f} ms  "
            f"runs {', '.join(f'{t * 1000:.2f}' for t in times)}  rows {rows}"
        )

    neo4j.close()
    mysql.close()
    return results


def main() -> None:
    PLANS.mkdir(parents=True, exist_ok=True)

    # Before: without the optimizations in bench/optimizations.py. After: with them.
    optimizations.drop()
    before = measure_all("before")
    optimizations.apply()
    after = measure_all("after")

    for b, a in zip(before, after):
        if b["rows"] != a["rows"]:
            print(f"WARNING: task {b['task']} returned {b['rows']} rows before and {a['rows']} after")

    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (ROOT / "bench" / "results.json").write_text(
        json.dumps(
            {"measured_at": when, "runs": RUNS, "before": before, "after": after}, indent=2
        )
        + "\n"
    )

    def ms(values: list[float]) -> str:
        return ", ".join(f"{v * 1000:.2f}" for v in values)

    lines = [
        "# Benchmark results",
        "",
        f"Measured {when} on {platform.system()} {platform.machine()}, "
        f"Python {platform.python_version()}. Median of {RUNS} runs, in milliseconds "
        f"(limit: {LIMIT_SECONDS * 1000:.0f} ms).",
        "",
        "Before: the schema in `setup/`. After: with the indexes in `bench/optimizations.py`.",
        "",
        "| Task | Stores | Before: runs | Before: median | After: runs | After: median | Change | Rows | Under 2 s |",
        "|---:|---|---|---:|---|---:|---:|---:|:---:|",
    ]
    for b, a in zip(before, after):
        change = (a["median_seconds"] - b["median_seconds"]) / b["median_seconds"] * 100
        lines.append(
            f"| {b['task']} | {b['stores']} | {ms(b['runs_seconds'])} | "
            f"{b['median_seconds'] * 1000:.2f} | {ms(a['runs_seconds'])} | "
            f"{a['median_seconds'] * 1000:.2f} | {change:+.0f}% | {a['rows']} | "
            f"{'yes' if b['under_limit'] and a['under_limit'] else 'NO'} |"
        )
    lines += [
        "",
        "Execution plans: `plans/task_NN_before.txt` and `plans/task_NN_after.txt`.",
    ]
    (ROOT / "bench" / "results.md").write_text("\n".join(lines) + "\n")
    print("\nwrote bench/results.md, bench/results.json and bench/plans/")


if __name__ == "__main__":
    main()
