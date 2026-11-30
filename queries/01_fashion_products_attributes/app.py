"""
Task 1: Fashion products with size and color (MySQL, per variant)
and material and other attributes (MongoDB, per product), joined on product_id.
"""

from pathlib import Path

import pymysql

from pipeline import connections

# null values will come out as None after conversion to python types.

# MongoDB: product_id -> attributes (same query as mongo.js, rewritten here to simplify the pipeline script)
attributes = {
    doc["product_id"]: doc["attributes"]
    for doc in connections.mongo().products.find({"category": "Fashion"})
}

# MySQL: run mysql.sql, one row per variant
sql = (Path(__file__).parent / "mysql.sql").read_text()
with connections.mysql() as conn, conn.cursor(pymysql.cursors.DictCursor) as cursor:
    for statement in sql.split(";"):
        if statement.strip():
            cursor.execute(statement)
    rows = cursor.fetchall()

# Merge: add each product's attributes to its variant rows
for row in rows:
    row.update(attributes.get(row["product_id"], {}))
    print(row)
