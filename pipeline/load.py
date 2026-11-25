"""
Loads a generated dataset from data/<name>/ into MySQL, MongoDB, and Redis (sessions).
Expects empty databases: run `bash setup/schema.sh` first.

Run from the repo root:  .venv/bin/python -m pipeline.load small
"""

import argparse
import csv
import sys
import time
from collections.abc import Iterable, Iterator
from datetime import timezone
from itertools import islice
from pathlib import Path
from typing import TypeVar

import pymysql
from bson import json_util
from bson.json_util import JSONOptions
from pymongo.errors import BulkWriteError

from pipeline import connections

# Note for grading: Coding agents were used to help setup the pipeline folder
# In this specific file it was used for:

# 1. Code review: to make sure the load module was properly working.
# 2. Help learn about / debug pymysql library.

DATA_ROOT = Path(__file__).resolve().parents[1] / "data"
BATCH_SIZE = 5000
SESSION_TTL_SECONDS = 30 * 60

# Parents before children, so every foreign key points to a row that already exists.
MYSQL_TABLES = (
    "categories",
    "products",
    "product_variants",
    "shipping_options",
    "users",
    "addresses",
    "carts",
    "cart_items",
    "orders",
    "order_items",
    "payments",
    "shipments",
    "returns",
)
MONGO_COLLECTIONS = ("products", "user_events")

# Reads {"$date": "..."} back as timezone-aware UTC datetimes.
JSON_OPTIONS = JSONOptions(tz_aware=True, tzinfo=timezone.utc)

T = TypeVar("T")


def batches(items: Iterable[T], size: int = BATCH_SIZE) -> Iterator[list[T]]:
    """Split any iterable into lists of `size` items, without reading it all at once."""
    iterator = iter(items)
    while batch := list(islice(iterator, size)):
        yield batch


def read_jsonl(path: Path) -> Iterator[connections.Document]:
    with path.open(encoding="utf-8") as f:
        for line in f:
            yield json_util.loads(line, json_options=JSON_OPTIONS)


def load_mysql(folder: Path) -> None:
    conn = connections.mysql()
    try:
        with conn.cursor() as cursor:
            for table in MYSQL_TABLES:
                with (folder / f"{table}.csv").open(newline="", encoding="utf-8") as f:
                    reader = csv.reader(f)
                    columns = next(reader)  # the header row
                    sql = (
                        f"INSERT INTO {table} ({', '.join(columns)}) "
                        f"VALUES ({', '.join(['%s'] * len(columns))})"
                    )
                    count = 0
                    for batch in batches(reader):
                        # Empty field = NULL (data/README.md). MySQL converts the other strings to each column's type.
                        cursor.executemany(
                            sql,
                            [
                                [value if value != "" else None for value in row]
                                for row in batch
                            ],
                        )
                        count += len(batch)
                conn.commit()  # one table at a time
                print(f"  mysql  {table:<17} {count:>7} rows")
    except Exception:
        conn.rollback()  # undo the table that failed
        raise
    finally:
        conn.close()


def load_mongo(folder: Path) -> None:
    db = connections.mongo()
    for collection in MONGO_COLLECTIONS:
        count = 0
        for batch in batches(read_jsonl(folder / f"{collection}.jsonl")):
            db[collection].insert_many(batch)
            count += len(batch)
        print(f"  mongo  {collection:<17} {count:>7} documents")


def load_sessions(folder: Path) -> None:
    r = connections.redis()
    count = 0
    for batch in batches(read_jsonl(folder / "sessions.jsonl")):
        pipe = r.pipeline()  # send the whole batch in one round trip
        for session in batch:
            key = f"session:{session['session_id']}"
            pipe.hset(
                key,
                mapping={
                    "user_id": session["user_id"],
                    "device": session["device"],
                    "login_at": session["login_at"].isoformat(),
                },
            )
            pipe.expire(key, SESSION_TTL_SECONDS)
        pipe.execute()
        count += len(batch)
    print(
        f"  redis  {'sessions':<17} {count:>7} keys (expire in {SESSION_TTL_SECONDS // 60} min)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load data/<dataset>/ into MySQL, MongoDB, and Redis."
    )
    parser.add_argument("dataset", help="folder name under data/, e.g. small")
    folder = DATA_ROOT / parser.parse_args().dataset
    if not folder.is_dir():
        sys.exit(
            f"{folder} not found. Generate it first, e.g. .venv/bin/python -m datagen.small.generate"
        )

    start = time.perf_counter()
    print(f"loading {folder}")
    try:
        load_mysql(folder / "mysql")
        load_mongo(folder / "mongo")
        load_sessions(folder / "redis")
    except (pymysql.err.IntegrityError, BulkWriteError) as error:
        sys.exit(
            f"\n{type(error).__name__}: {error}\nThe databases are not empty. Run `bash setup/schema.sh` and load again."
        )
    print(f"done in {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    main()
