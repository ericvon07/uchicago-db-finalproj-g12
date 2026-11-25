"""
MongoDB structure: collections, minimal validation, and the indexes defined in Part 1.
Drops and recreates the ecommerce database.

Run from the repo root, with the databases up:  .venv/bin/python setup/mongo/init.py
"""

import os
from typing import Any

from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

# Documents are plain dicts with string keys and values of any type.
Document = dict[str, Any]

MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME: str = "ecommerce"

# products: one document per product, descriptive attributes only.
# The shape of "attributes" varies by category, so we only require it to exist and be an object.
PRODUCTS_SCHEMA: Document = {
    "bsonType": "object",
    "required": ["product_id", "name", "category", "attributes"],
    "properties": {
        "product_id": {"bsonType": "number"},
        "name": {"bsonType": "string"},
        "category": {"bsonType": "string"},
        "attributes": {"bsonType": "object"},
    },
}

# user_events: one document per interaction. Extra fields depend on event_type.
USER_EVENTS_SCHEMA: Document = {
    "bsonType": "object",
    "required": ["event_id", "user_id", "session_id", "event_type", "timestamp"],
    "properties": {
        "event_id": {"bsonType": "string"},
        "user_id": {"bsonType": "number"},
        "session_id": {"bsonType": "string"},
        "event_type": {"enum": ["product_view", "search", "product_click", "cart_add"]},
        "timestamp": {"bsonType": "date"},
    },
}


def create_structure(db: Database[Document]) -> None:
    """Create the collections with their validators and indexes."""
    db.create_collection("products", validator={"$jsonSchema": PRODUCTS_SCHEMA})
    db.create_collection("user_events", validator={"$jsonSchema": USER_EVENTS_SCHEMA})

    db.products.create_index("product_id", unique=True)
    db.products.create_index("attributes.$**")  # wildcard: filter on any attribute
    db.user_events.create_index(
        "event_id", unique=True
    )  # prevents duplicate events on retry
    db.user_events.create_index(
        [("user_id", ASCENDING), ("event_type", ASCENDING), ("timestamp", DESCENDING)]
    )  # a user's history
    db.user_events.create_index(
        [("event_type", ASCENDING), ("product_id", ASCENDING)]
    )  # view counts per product


def main() -> None:
    client: MongoClient[Document] = MongoClient(MONGO_URL)
    client.drop_database(DB_NAME)
    db: Database[Document] = client[DB_NAME]
    create_structure(db)
    print("mongo:", ", ".join(sorted(db.list_collection_names())))


if __name__ == "__main__":
    main()
