"""
The MongoDB queries of tasks 1, 2 and 6 in pymongo, for the benchmark.

The files in queries/ are written for mongosh, which Python cannot run, so the
same filters and pipeline are repeated here. Keep them equal to:
  queries/01_fashion_products_attributes/mongo.js
  queries/02_sarah_recent_views/mongo.js
  queries/06_sarah_search_terms/mongo.js
"""

import calendar
import json
from datetime import datetime, timedelta, timezone
from typing import Any

SARAH = 101


def six_months_ago() -> datetime:
    now = datetime.now(timezone.utc)
    year, month = now.year, now.month - 6
    if month <= 0:
        year, month = year - 1, month + 12
    day = min(now.day, calendar.monthrange(year, month)[1])
    return now.replace(year=year, month=month, day=day)


def views_filter() -> dict[str, Any]:
    return {
        "user_id": SARAH,
        "event_type": "product_view",
        "timestamp": {"$gte": six_months_ago()},
    }


def search_pipeline() -> list[dict[str, Any]]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    return [
        {"$match": {"user_id": SARAH, "event_type": "search", "timestamp": {"$gte": cutoff}}},
        {"$set": {"hour": {"$hour": "$timestamp"}}},
        {"$set": {"period": {"$switch": {
            "branches": [
                {"case": {"$lt": ["$hour", 6]}, "then": "night"},
                {"case": {"$lt": ["$hour", 12]}, "then": "morning"},
                {"case": {"$lt": ["$hour", 18]}, "then": "afternoon"},
            ],
            "default": "evening",
        }}}},
        {"$group": {"_id": {"term": "$search_term", "period": "$period"}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id.period": 1}},
        {"$group": {
            "_id": "$_id.term",
            "total": {"$sum": "$count"},
            "by_period": {"$push": {"period": "$_id.period", "count": "$count"}},
        }},
        {"$sort": {"total": -1, "_id": 1}},
        {"$project": {"_id": 0, "search_term": "$_id", "total": 1, "by_period": 1}},
    ]


def run(db: Any, task: int) -> int:
    """Runs the task's query, fetches every document, returns how many."""
    if task == 2:
        cursor = db.user_events.find(views_filter()).sort("timestamp", -1).limit(5)
        return len(list(cursor))
    if task == 6:
        return len(list(db.user_events.aggregate(search_pipeline())))
    raise ValueError(f"task {task} has no MongoDB query here")


def find_key(value: Any, key: str) -> Any:
    """First value stored under `key` anywhere in a nested explain result."""
    if isinstance(value, dict):
        if key in value:
            return value[key]
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            found = find_key(item, key)
            if found is not None:
                return found
    return None


def plan(db: Any, task: int) -> str:
    if task == 1:
        command: dict[str, Any] = {"find": "products", "filter": {"category": "Fashion"}}
    elif task == 2:
        command = {"find": "user_events", "filter": views_filter(),
                   "sort": {"timestamp": -1}, "limit": 5}
    elif task == 6:
        command = {"aggregate": "user_events", "pipeline": search_pipeline(), "cursor": {}}
    else:
        raise ValueError(f"task {task} has no MongoDB query here")
    explained = db.command({"explain": command, "verbosity": "executionStats"})
    stats = find_key(explained, "executionStats") or {}
    summary = {
        "winningPlan": find_key(explained, "winningPlan"),
        "nReturned": stats.get("nReturned"),
        "totalKeysExamined": stats.get("totalKeysExamined"),
        "totalDocsExamined": stats.get("totalDocsExamined"),
        "executionTimeMillis": stats.get("executionTimeMillis"),
    }
    return (
        "Summary:\n" + json.dumps(summary, indent=2, default=str)
        + "\n\nFull explain output:\n" + json.dumps(explained, indent=2, default=str)
    )
