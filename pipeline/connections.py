"""
Connections to the databases started by setup/docker-compose.yml.
The settings below match that file.
"""

from typing import Any

import pymysql
from neo4j import Driver, GraphDatabase
from pymongo import MongoClient
from pymongo.database import Database
from redis import Redis

# A MongoDB document as Python sees it: a dict with string keys.
Document = dict[str, Any]


def mysql() -> pymysql.Connection:
    return pymysql.connect(
        host="127.0.0.1", port=3307, user="root", password="root", database="ecommerce"
    )


def mongo() -> Database[Document]:
    # tz_aware=True: dates come back in UTC instead of without a time zone.
    client: MongoClient[Document] = MongoClient(
        "mongodb://localhost:27017", tz_aware=True
    )
    return client["ecommerce"]


def redis() -> Redis:
    return Redis(host="localhost", port=6379, decode_responses=True)


def neo4j() -> Driver:
    return GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password123"))
