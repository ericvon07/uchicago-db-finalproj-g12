# Validates dataset requirements, relational integrity,
# and consistency across all four databases.
# Run after data loading and synchronization.


import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
from pipeline import connections

results = []


def check(description, condition):

    passed = bool(condition)
    results.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {description}")


def main():

    # Support both reduced and full-scale dataset validation.
    parser = argparse.ArgumentParser()

    parser.add_argument("--users", type=int, default=10000)
    parser.add_argument("--products", type=int, default=5000)
    parser.add_argument("--orders", type=int, default=100000)
    parser.add_argument("--events", type=int, default=500000)

    args = parser.parse_args()


    metadata_path = Path("data/big/metadata.json")

    with metadata_path.open(encoding="utf-8") as file:
        metadata = json.load(file)

    now = datetime.fromisoformat(
        metadata["generated_as_of"]
    )

    twelve_months_ago = now - timedelta(days=365)
    six_months_ago = now - timedelta(days=182)
    thirty_days_ago = now - timedelta(days=30)

    db = connections.mongo()
    redis = connections.redis()

    with connections.mysql() as conn:
        with conn.cursor() as cursor:

            def scalar(query):
                cursor.execute(query)
                return cursor.fetchone()[0]

            print("\n=== MINIMUM DATA COUNTS ===")

            for table, minimum in [
                ("users", args.users),
                ("products", args.products),
                ("orders", args.orders)
            ]:
                total = scalar(
                    f"SELECT COUNT(*) FROM {table}"
                )

                check(
                    f"{table}: {total:,} >= {minimum:,}",
                    total >= minimum
                )

            event_count = db.user_events.count_documents({})

            check(
                f"User events: {event_count:,} >= {args.events:,}",
                event_count >= args.events
            )

            print("\n=== TIMESTAMP VALIDATION ===")

            # Check the date range of generated orders.
            cursor.execute("""
                SELECT MIN(order_date), MAX(order_date)
                FROM orders
            """)

            earliest_order, latest_order = cursor.fetchone()

            print("Earliest order:", earliest_order)
            print("Latest order:", latest_order)

            check(
                "Orders fall within the past 12 months",
                earliest_order is not None
                and earliest_order.replace(tzinfo=timezone.utc)
                    >= twelve_months_ago
                and latest_order.replace(tzinfo=timezone.utc)
                    <= now
            )

            # Check the date range of historical user activity.
            earliest_event = db.user_events.find_one(
                sort=[("timestamp", 1)]
            )

            latest_event = db.user_events.find_one(
                sort=[("timestamp", -1)]
            )

            print("Earliest event:", earliest_event["timestamp"])
            print("Latest event:", latest_event["timestamp"])

            check(
                "Behavioral events fall within the past 12 months",
                earliest_event["timestamp"] >= twelve_months_ago
                and latest_event["timestamp"] <= now
            )

            print("\n=== SARAH'S HISTORY ===")

            check(
                "Exactly one Sarah",
                scalar("""
                    SELECT COUNT(*)
                    FROM users
                    WHERE name = 'Sarah'
                """) == 1
            )

            check(
                "Sarah has at least five recent orders",
                scalar("""
                    SELECT COUNT(*)
                    FROM orders
                    WHERE user_id = 101
                    AND order_date >=
                        NOW() - INTERVAL 12 MONTH
                """) >= 5
            )

            check(
                "Sarah purchased headphones",
                scalar("""
                    SELECT COUNT(DISTINCT o.order_id)
                    FROM orders o
                    JOIN order_items oi
                        ON oi.order_id = o.order_id
                    JOIN product_variants v
                        ON v.variant_id = oi.variant_id
                    JOIN products p
                        ON p.product_id = v.product_id
                    JOIN categories c
                        ON c.category_id = p.category_id
                    WHERE o.user_id = 101
                    AND LOWER(c.category_name) = 'headphones'
                    AND o.status <> 'cancelled'
                    AND o.order_date >=
                        NOW() - INTERVAL 12 MONTH
                """) >= 1
            )

            check(
                "Sarah has at least one return",
                scalar("""
                    SELECT COUNT(*)
                    FROM returns r
                    JOIN order_items oi
                        ON oi.order_item_id = r.order_item_id
                    JOIN orders o
                        ON o.order_id = oi.order_id
                    WHERE o.user_id = 101
                """) >= 1
            )

            check(
                "Sarah has recent product views",
                db.user_events.count_documents({
                    "user_id": 101,
                    "event_type": "product_view",
                    "timestamp": {
                        "$gte": six_months_ago,
                        "$lte": now
                    }
                }) > 0
            )

            check(
                "Sarah has searches within 30 days",
                db.user_events.count_documents({
                    "user_id": 101,
                    "event_type": "search",
                    "timestamp": {
                        "$gte": thirty_days_ago,
                        "$lte": now
                    }
                }) > 0
            )

            check(
                "Sarah used at least two cart devices",
                scalar("""
                    SELECT COUNT(DISTINCT last_device)
                    FROM carts
                    WHERE user_id = 101
                """) >= 2
            )

            print("\n=== RELATIONAL INTEGRITY ===")

            check(
                "No negative stock quantities",
                scalar("""
                    SELECT COUNT(*)
                    FROM product_variants
                    WHERE stock_quantity < 0
                """) == 0
            )

            check(
                "At most one active cart per user",
                scalar("""
                    SELECT COUNT(*)
                    FROM (
                        SELECT user_id
                        FROM carts
                        WHERE status = 'active'
                        GROUP BY user_id
                        HAVING COUNT(*) > 1
                    ) invalid
                """) == 0
            )

            check(
                "Order totals match order items",
                scalar("""
                    SELECT COUNT(*)
                    FROM (
                        SELECT o.order_id
                        FROM orders o
                        LEFT JOIN order_items oi
                            ON oi.order_id = o.order_id
                        GROUP BY o.order_id,
                                 o.total_amount,
                                 o.tax_amount,
                                 o.shipping_fee
                        HAVING o.total_amount <>
                            COALESCE(
                                SUM(oi.quantity * oi.unit_price),
                                0
                            )
                            + o.tax_amount
                            + o.shipping_fee
                    ) invalid
                """) == 0
            )

            check(
                "Returned quantities are valid",
                scalar("""
                    SELECT COUNT(*)
                    FROM (
                        SELECT oi.order_item_id
                        FROM order_items oi
                        JOIN returns r
                            ON r.order_item_id = oi.order_item_id
                        GROUP BY oi.order_item_id, oi.quantity
                        HAVING SUM(r.quantity) > oi.quantity
                    ) invalid
                """) == 0
            )

            check(
                "Orders reference the correct converted carts",
                scalar("""
                    SELECT COUNT(*)
                    FROM orders o
                    JOIN carts c
                        ON c.cart_id = o.cart_id
                    WHERE c.status <> 'converted'
                       OR c.user_id <> o.user_id
                """) == 0
            )

            cursor.execute("SELECT product_id FROM products")

            mysql_product_ids = {
                row[0] for row in cursor.fetchall()
            }

            cursor.execute("SELECT user_id FROM users")

            mysql_user_ids = {
                row[0] for row in cursor.fetchall()
            }

            cursor.execute("""
                SELECT variant_id, product_id, stock_quantity
                FROM product_variants
            """)

            variant_data = {
                row[0]: (row[1], row[2])
                for row in cursor.fetchall()
            }

            cursor.execute("""
                SELECT c.user_id, ci.variant_id, ci.quantity
                FROM carts c
                JOIN cart_items ci
                    ON ci.cart_id = c.cart_id
                WHERE c.status = 'active'
            """)

            expected_carts = {}

            for user_id, variant_id, quantity in cursor:
                expected_carts.setdefault(
                    user_id, {}
                )[str(variant_id)] = str(quantity)

    print("\n=== MYSQL AND MONGODB ===")

    # Verify that all required product categories exist.
    categories = set(db.products.distinct("category"))

    check(
        "All required product categories exist",
        {"Headphones", "Fashion", "Home Decor"}.issubset(
            categories
        )
    )

    # Verify that every product has at least one variant.
    check(
        "Every product has at least one variant",
        {product_id for product_id, stock in variant_data.values()}
        == mysql_product_ids
    )

    mongo_product_ids = {
        doc["product_id"]
        for doc in db.products.find(
            {}, {"product_id": 1}
        )
    }

    check(
        "Product IDs match across MySQL and MongoDB",
        mysql_product_ids == mongo_product_ids
    )

    event_user_ids = set(
        db.user_events.distinct("user_id")
    )

    check(
        "All event user IDs exist in MySQL",
        event_user_ids.issubset(mysql_user_ids)
    )

    event_product_ids = set(
        db.user_events.distinct("product_id")
    )

    check(
        "All event product IDs exist in MySQL",
        event_product_ids.issubset(mysql_product_ids)
    )

    invalid_cart_events = 0

    for event in db.user_events.find(
        {"event_type": "cart_add"},
        {"variant_id": 1, "product_id": 1}
    ):
        variant = variant_data.get(event.get("variant_id"))

        if variant is None or variant[0] != event["product_id"]:
            invalid_cart_events += 1

    check(
        "Cart events reference the correct product variant",
        invalid_cart_events == 0
    )

    print("\n=== REDIS CONSISTENCY ===")

    stock_keys = [
        f"stock:{variant_id}"
        for variant_id in variant_data
    ]

    stock_values = redis.mget(stock_keys)

    expected_stock = [
        str(stock)
        for product_id, stock in variant_data.values()
    ]

    check(
        "Redis stock matches MySQL",
        stock_values == expected_stock
    )

    cart_pipe = redis.pipeline()

    for user_id in expected_carts:
        cart_pipe.hgetall(f"cart:{user_id}")

    actual_carts = cart_pipe.execute()

    check(
        "Redis cart quantities match MySQL",
        actual_carts == list(expected_carts.values())
    )

    mongo_counts = {
        str(doc["_id"]): doc["count"]
        for doc in db.user_events.aggregate([
            {"$match": {
                "event_type": "product_view"
            }},
            {"$group": {
                "_id": "$product_id",
                "count": {"$sum": 1}
            }}
        ])
    }

    redis_counts = {
        member: int(score)
        for member, score in redis.zrange(
            "product_views",
            0,
            -1,
            withscores=True
        )
    }

    check(
        "Redis view counts match MongoDB",
        {
            k: v for k, v in redis_counts.items()
            if v != 0
        } == mongo_counts
    )

    print("\n=== NEO4J CONSISTENCY ===")

    with connections.neo4j() as driver:

        graph_users = driver.execute_query("""
            MATCH (u:User)
            RETURN u.user_id AS id
        """).records

        graph_products = driver.execute_query("""
            MATCH (p:Product)
            RETURN p.product_id AS id
        """).records

        check(
            "Neo4j user IDs match MySQL",
            {r["id"] for r in graph_users}
            == mysql_user_ids
        )

        check(
            "Neo4j product IDs match MySQL",
            {r["id"] for r in graph_products}
            == mysql_product_ids
        )

        graph_views = driver.execute_query("""
            MATCH (:User)-[r:VIEWED]->(:Product)
            RETURN coalesce(sum(r.count), 0) AS total
        """).records

        total_views = db.user_events.count_documents({
            "event_type": "product_view"
        })

        check(
            "Neo4j total view counts match MongoDB",
            graph_views[0]["total"] == total_views
        )

    print("\n=== VALIDATION SUMMARY ===")

    print(
        f"{sum(results)}/{len(results)} "
        f"checks passed"
    )

    if not all(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
