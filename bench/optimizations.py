"""
The optimizations measured in the Part 3 performance evaluation.

They are kept here, and not in setup/, so the benchmark can measure the tasks
without them ("before") and with them ("after"):

    .venv/bin/python -m bench.optimizations apply    (or: make optimize)
    .venv/bin/python -m bench.optimizations drop     (or: make unoptimize)

`make schema` recreates the databases without these indexes.
"""

import sys

from pipeline import connections

# (table, index name, columns, tasks it is meant to help)
MYSQL_INDEXES = [
    ("carts", "idx_carts_status", "(status)", "7"),
    ("carts", "idx_carts_created_status", "(created_at, status)", "11"),
    ("users", "idx_users_name", "(name)", "8, 9, 10"),
    ("product_variants", "idx_variants_stock", "(stock_quantity)", "3"),
]

# (collection, index name, field, tasks it is meant to help)
MONGO_INDEXES = [
    ("products", "idx_category", "category", "1"),
]


def mysql_index_exists(cursor, table: str, name: str) -> bool:
    cursor.execute(
        "SELECT COUNT(*) FROM information_schema.statistics "
        "WHERE table_schema = 'ecommerce' AND table_name = %s AND index_name = %s",
        (table, name),
    )
    return cursor.fetchone()[0] > 0


def apply() -> None:
    """Creates the indexes that do not exist yet."""
    with connections.mysql() as conn, conn.cursor() as cursor:
        for table, name, columns, _ in MYSQL_INDEXES:
            if not mysql_index_exists(cursor, table, name):
                cursor.execute(f"CREATE INDEX {name} ON {table} {columns}")
        # Refresh the statistics the optimizer uses to choose a plan.
        for table in sorted({t for t, _, _, _ in MYSQL_INDEXES}):
            cursor.execute(f"ANALYZE TABLE {table}")
            cursor.fetchall()
        conn.commit()
    db = connections.mongo()
    for collection, name, field, _ in MONGO_INDEXES:
        db[collection].create_index(field, name=name)


def drop() -> None:
    """Drops the indexes if they exist."""
    with connections.mysql() as conn, conn.cursor() as cursor:
        for table, name, _, _ in MYSQL_INDEXES:
            if mysql_index_exists(cursor, table, name):
                cursor.execute(f"DROP INDEX {name} ON {table}")
        for table in sorted({t for t, _, _, _ in MYSQL_INDEXES}):
            cursor.execute(f"ANALYZE TABLE {table}")
            cursor.fetchall()
        conn.commit()
    db = connections.mongo()
    for collection, name, _, _ in MONGO_INDEXES:
        if name in db[collection].index_information():
            db[collection].drop_index(name)


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action == "apply":
        apply()
        print("optimizations applied")
    elif action == "drop":
        drop()
        print("optimizations dropped")
    else:
        sys.exit("usage: python -m bench.optimizations apply|drop")
