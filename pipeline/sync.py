"""
Builds the derived copies from the sources, like the background jobs in Part 1:

    MySQL + MongoDB  ->  Redis: cart:<user_id>, stock:<variant_id>, recent:<user_id>, product_views
                     ->  Neo4j: User, Product, Category, BELONGS_TO, PURCHASED, BOUGHT_TOGETHER, VIEWED

Rebuilds everything from scratch, so it can run any number of times.
Redis sessions are kept: they are not a copy of anything.

Run after pipeline.load:  .venv/bin/python -m pipeline.sync
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations
from typing import Any

import pymysql

from pipeline import connections

RECENT_MAX = 20  # products kept in each recent:<user_id> list

# Note for grading: Coding agents were used to help setup the pipeline folder
# In this specific file it was used for:

# 1. Review Redis and Neo4j sync queries, to make sure they followed the right order and presented the right sintax
# 2. Solve bugs during coding

# Which information should be retained in which DB (and in which moment) was decided by the group when designing part 1.


def query_mysql(sql: str) -> list[dict[str, Any]]:
    """Run a SELECT and return each row as a dict: {"column": value, ...}."""
    with connections.mysql() as conn, conn.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(sql)
        return list(cursor.fetchall())


# --------------------------------------------------------------------------- Redis


def sync_redis() -> None:
    r = connections.redis()
    db = connections.mongo()

    # Delete old copies of the db (but not the sessions).
    for pattern in ["cart:*", "stock:*", "recent:*", "product_views"]:
        for key in r.scan_iter(pattern):
            r.delete(key)

    # cart:<user_id> -> {variant_id: quantity}, for active carts only
    cart_rows = query_mysql("""
        SELECT c.user_id, ci.variant_id, ci.quantity
        FROM carts c
        JOIN cart_items ci ON ci.cart_id = c.cart_id
        WHERE c.status = 'active'
    """)
    for row in cart_rows:
        r.hset(f"cart:{row['user_id']}", str(row["variant_id"]), row["quantity"])

    # stock:<variant_id> -> stock quantity.
    for row in query_mysql("SELECT variant_id, stock_quantity FROM product_variants"):
        r.set(f"stock:{row['variant_id']}", row["stock_quantity"])

    # One pass over the product views, newest first.
    recent: dict[int, list[int]] = defaultdict(list)
    view_counts: Counter[int] = Counter()
    for event in db.user_events.find({"event_type": "product_view"}).sort(
        "timestamp", -1
    ):
        user_id, product_id = event["user_id"], event["product_id"]
        view_counts[product_id] += 1
        if product_id not in recent[user_id] and len(recent[user_id]) < RECENT_MAX:
            recent[user_id].append(product_id)

    # recent:<user_id> -> product ids, most recent first.
    for user_id, product_ids in recent.items():
        r.rpush(f"recent:{user_id}", *product_ids)

    # product_views -> sorted set, member = product_id, score = number of views.
    # Every product is a member: a product that was never viewed gets a score of 0,
    # so task 5 lists all products and not only the viewed ones.
    views: dict[str, int] = {
        str(row["product_id"]): 0 for row in query_mysql("SELECT product_id FROM products")
    }
    views.update({str(product_id): n for product_id, n in view_counts.items()})
    r.zadd("product_views", views)

    print(
        f"  redis  cart lines: {len(cart_rows)}, recent lists: {len(recent)}, products with views: {len(view_counts)}"
    )


# --------------------------------------------------------------------------- Neo4j


def sync_neo4j() -> None:
    db = connections.mongo()

    # PURCHASED and BOUGHT_TOGETHER come from one query: which products each order contains.
    # Cancelled orders are not purchases.
    purchase_orders: dict[tuple[int, int], set[int]] = defaultdict(
        set
    )  # (user, product) -> order ids
    last_purchased: dict[tuple[int, int], datetime] = {}
    products_by_order: dict[int, set[int]] = defaultdict(set)
    for row in query_mysql("""
        SELECT o.order_id, o.user_id, v.product_id, o.order_date
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN product_variants v ON v.variant_id = oi.variant_id
        WHERE o.status <> 'cancelled'
    """):
        pair = (row["user_id"], row["product_id"])
        order_date = row["order_date"].replace(
            tzinfo=timezone.utc
        )  # MySQL returns it without a time zone
        purchase_orders[pair].add(row["order_id"])
        last_purchased[pair] = max(order_date, last_purchased.get(pair, order_date))
        products_by_order[row["order_id"]].add(row["product_id"])

    # Every pair of different products in the same order. sorted() stores each pair once, as (lower id, higher id).
    bought_together: Counter[tuple[int, int]] = Counter()
    for products in products_by_order.values():
        for pair in combinations(sorted(products), 2):
            bought_together[pair] += 1

    # VIEWED: views per (user, product). Newest first, so the first one seen is the last view.
    view_count: Counter[tuple[int, int]] = Counter()
    last_viewed: dict[tuple[int, int], datetime] = {}
    for event in db.user_events.find({"event_type": "product_view"}).sort(
        "timestamp", -1
    ):
        pair = (event["user_id"], event["product_id"])
        view_count[pair] += 1
        last_viewed.setdefault(pair, event["timestamp"])

    with connections.neo4j() as driver:
        # Empty the graph in batches: deleting a full-size graph in one transaction
        # runs out of transaction memory. IN TRANSACTIONS needs session.run.
        with driver.session() as session:
            session.run(
                "MATCH ()-[r]->() CALL { WITH r DELETE r } IN TRANSACTIONS OF 20000 ROWS"
            ).consume()
            session.run(
                "MATCH (n) CALL { WITH n DELETE n } IN TRANSACTIONS OF 20000 ROWS"
            ).consume()
        driver.execute_query(
            "UNWIND $rows AS row CREATE (:User {user_id: row.user_id, name: row.name})",
            rows=query_mysql("SELECT user_id, name FROM users"),
        )
        driver.execute_query(
            "UNWIND $rows AS row CREATE (:Category {category_id: row.category_id, name: row.category_name})",
            rows=query_mysql("SELECT category_id, category_name FROM categories"),
        )
        driver.execute_query(
            """
            UNWIND $rows AS row
            MATCH (c:Category {category_id: row.category_id})
            CREATE (:Product {product_id: row.product_id, name: row.name})-[:BELONGS_TO]->(c)
            """,
            rows=query_mysql("SELECT product_id, name, category_id FROM products"),
        )
        driver.execute_query(
            """
            UNWIND $rows AS row
            MATCH (u:User {user_id: row.user_id}), (p:Product {product_id: row.product_id})
            CREATE (u)-[:PURCHASED {count: row.count, last_purchased: row.last_purchased}]->(p)
            """,
            rows=[
                {
                    "user_id": user_id,
                    "product_id": product_id,
                    "count": len(orders),
                    "last_purchased": last_purchased[(user_id, product_id)],
                }
                for (user_id, product_id), orders in purchase_orders.items()
            ],
        )
        driver.execute_query(
            """
            UNWIND $rows AS row
            MATCH (a:Product {product_id: row.a}), (b:Product {product_id: row.b})
            CREATE (a)-[:BOUGHT_TOGETHER {count: row.count}]->(b)
            """,
            rows=[
                {"a": a, "b": b, "count": n} for (a, b), n in bought_together.items()
            ],
        )
        driver.execute_query(
            """
            UNWIND $rows AS row
            MATCH (u:User {user_id: row.user_id}), (p:Product {product_id: row.product_id})
            CREATE (u)-[:VIEWED {count: row.count, last_viewed: row.last_viewed}]->(p)
            """,
            rows=[
                {
                    "user_id": user_id,
                    "product_id": product_id,
                    "count": n,
                    "last_viewed": last_viewed[(user_id, product_id)],
                }
                for (user_id, product_id), n in view_count.items()
            ],
        )

    print(
        f"  neo4j  PURCHASED: {len(purchase_orders)}, BOUGHT_TOGETHER: {len(bought_together)}, VIEWED: {len(view_count)}"
    )


def main() -> None:
    print("syncing")
    sync_redis()
    sync_neo4j()
    print("done")


if __name__ == "__main__":
    main()
