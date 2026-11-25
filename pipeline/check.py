"""
Prints what each database holds: rows, documents, keys, nodes, and relationships.
A quick way to see that load and sync worked.

Run from the repo root:  .venv/bin/python -m pipeline.check
"""

from pipeline import connections
from pipeline.load import MONGO_COLLECTIONS, MYSQL_TABLES

REDIS_PREFIXES = ["session", "cart", "stock", "recent"]

# Note for grading: Coding agents were used to help setup the pipeline folder
# This specific folder was written 100% by AI, just reviewed by me.

# The idea of it: create a python script to check if our load and sync worked.


def main() -> None:
    print("mysql")
    with connections.mysql() as conn, conn.cursor() as cursor:
        for table in MYSQL_TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            (count,) = cursor.fetchone() or (0,)
            print(f"  {table}: {count}")

    print("mongo")
    db = connections.mongo()
    for collection in MONGO_COLLECTIONS:
        print(f"  {collection}: {db[collection].count_documents({})}")

    print("redis")
    r = connections.redis()
    for prefix in REDIS_PREFIXES:
        print(f"  {prefix}:*  {len(list(r.scan_iter(f'{prefix}:*')))} keys")
    print(f"  product_views: {r.zcard('product_views')} products")

    print("neo4j")
    with connections.neo4j() as driver:
        nodes = driver.execute_query(
            "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label"
        ).records
        relationships = driver.execute_query(
            "MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type"
        ).records
    for record in nodes:
        print(f"  ({record['label']}): {record['n']}")
    for record in relationships:
        print(f"  [{record['type']}]: {record['n']}")


if __name__ == "__main__":
    main()
