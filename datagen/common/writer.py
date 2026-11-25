"""
Writes a dataset in the format defined in data/README.md, the contract between
the generators (datagen/) and the pipeline (pipeline/).

Usage:
    ds = Dataset("small")                       # writes to data/small/
    ds.write_table("users", user_rows)          # MySQL: one dict per row, keys = column names
    ds.write_collection("user_events", events)  # MongoDB: one dict per document
    ds.write_sessions(sessions)                 # Redis sessions

Every write accepts any iterable, including a generator, and writes row by row,
so large datasets never need to fit in memory.
"""

import csv
from collections.abc import Callable, Iterable, Mapping
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from bson import json_util
from bson.json_util import JSONMode, JSONOptions

# data/ at the repo root (this file is datagen/common/writer.py).
DATA_ROOT: Path = Path(__file__).resolve().parents[2] / "data"

# MySQL tables and their columns, exactly as in setup/mysql/schema.sql.
TABLE_COLUMNS: dict[str, tuple[str, ...]] = {
    "users": ("user_id", "name", "email", "password_hash", "created_at"),
    "addresses": (
        "address_id",
        "user_id",
        "line1",
        "city",
        "state",
        "postal_code",
        "country",
    ),
    "categories": ("category_id", "category_name"),
    "products": (
        "product_id",
        "category_id",
        "name",
        "base_price",
        "restocking_fee_pct",
    ),
    "product_variants": (
        "variant_id",
        "product_id",
        "sku",
        "size",
        "color",
        "stock_quantity",
    ),
    "shipping_options": ("shipping_option_id", "name", "fee", "estimated_days"),
    "carts": (
        "cart_id",
        "user_id",
        "status",
        "last_device",
        "created_at",
        "updated_at",
    ),
    "cart_items": ("cart_item_id", "cart_id", "variant_id", "quantity"),
    "orders": (
        "order_id",
        "user_id",
        "cart_id",
        "order_date",
        "status",
        "tax_amount",
        "shipping_fee",
        "total_amount",
    ),
    "order_items": (
        "order_item_id",
        "order_id",
        "variant_id",
        "quantity",
        "unit_price",
    ),
    "payments": (
        "payment_id",
        "order_id",
        "payment_method",
        "provider_token",
        "amount",
        "status",
        "created_at",
    ),
    "shipments": (
        "shipment_id",
        "order_id",
        "shipping_option_id",
        "address_id",
        "tracking_number",
        "status",
        "expected_ship_date",
        "expected_delivery_date",
    ),
    "returns": (
        "return_id",
        "order_item_id",
        "quantity",
        "return_type",
        "status",
        "refund_amount",
        "restocking_fee",
        "exchange_variant_id",
        "requested_at",
    ),
}

# MongoDB collections.
COLLECTIONS: tuple[str, ...] = ("products", "user_events")

# Fields every Redis session must have.
SESSION_FIELDS: frozenset[str] = frozenset(
    {"session_id", "user_id", "device", "login_at"}
)

# Types accepted in a CSV cell. Monetary values must be Decimal
CsvValue = str | int | Decimal | datetime | date | None
Row = Mapping[str, CsvValue]
Document = Mapping[str, Any]

# Relaxed Extended JSON: plain numbers, and dates as {"$date": "2026-11-20T14:30:00Z"}.
JSON_OPTIONS: JSONOptions = JSONOptions(
    json_mode=JSONMode.RELAXED, tz_aware=True, tzinfo=timezone.utc
)


def to_utc(value: datetime) -> datetime:
    """Return the datetime in UTC. Rejects naive datetimes, which have no time zone."""
    if value.tzinfo is None:
        raise ValueError(
            f"naive datetime {value!r}: use timezone-aware datetimes, e.g. datetime.now(timezone.utc)"
        )
    return value.astimezone(timezone.utc)


def format_csv_value(value: CsvValue) -> str:
    """Format one value as a CSV cell, following the contract."""
    if value is None:
        return ""  # empty field = NULL
    if isinstance(value, bool):  # bool is a subclass of int; no column uses it
        raise TypeError(f"unexpected bool {value!r}")
    if isinstance(value, datetime):  # check before date: datetime is a subclass of date
        return to_utc(value).strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, date):
        return value.isoformat()  # YYYY-MM-DD
    if isinstance(value, Decimal):
        return format(value, "f")  # 1499.90, never 1.4999E+3
    if isinstance(value, (int, str)):
        return str(value)
    raise TypeError(
        f"unsupported value {value!r} ({type(value).__name__}); use Decimal for money"
    )


def check_dates(value: Any, where: str) -> None:
    """Walk a document and reject naive datetimes at any depth."""
    if isinstance(value, datetime):
        to_utc(value)
    elif isinstance(value, Mapping):
        for key, item in value.items():
            check_dates(item, f"{where}.{key}")
    elif isinstance(value, (list, tuple)):
        for i, item in enumerate(value):
            check_dates(item, f"{where}[{i}]")


class Dataset:
    """One dataset folder, data/<name>/, with mysql/, mongo/ and redis/ inside."""

    def __init__(self, name: str, root: Path = DATA_ROOT) -> None:
        self.name = name
        self.path = root / name

    def _file(self, folder: str, filename: str) -> Path:
        path = self.path / folder / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def write_table(self, table: str, rows: Iterable[Row]) -> int:
        """Write data/<name>/mysql/<table>.csv. Returns the number of rows written."""
        if table not in TABLE_COLUMNS:
            raise ValueError(
                f"unknown table {table!r}; expected one of {sorted(TABLE_COLUMNS)}"
            )
        columns = TABLE_COLUMNS[table]
        expected = set(columns)
        count = 0
        with self._file("mysql", f"{table}.csv").open(
            "w", newline="", encoding="utf-8"
        ) as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(columns)
            for row in rows:
                if set(row) != expected:
                    missing = sorted(expected - set(row))
                    extra = sorted(set(row) - expected)
                    raise ValueError(
                        f"{table} row {count}: missing columns {missing}, unexpected columns {extra}"
                    )
                writer.writerow([format_csv_value(row[column]) for column in columns])
                count += 1
        return count

    def _write_jsonl(
        self,
        folder: str,
        filename: str,
        docs: Iterable[Document],
        check: Callable[[Document, str], None] | None = None,
    ) -> int:
        count = 0
        with self._file(folder, filename).open("w", encoding="utf-8") as f:
            for doc in docs:
                where = f"{filename} line {count + 1}"
                if "_id" in doc:
                    raise ValueError(f"{where}: remove _id, MongoDB creates it")
                if check is not None:
                    check(doc, where)
                check_dates(doc, where)
                f.write(json_util.dumps(doc, json_options=JSON_OPTIONS) + "\n")
                count += 1
        return count

    def write_collection(self, collection: str, docs: Iterable[Document]) -> int:
        """Write data/<name>/mongo/<collection>.jsonl. Returns the number of documents written."""
        if collection not in COLLECTIONS:
            raise ValueError(
                f"unknown collection {collection!r}; expected one of {list(COLLECTIONS)}"
            )
        return self._write_jsonl("mongo", f"{collection}.jsonl", docs)

    def write_sessions(self, sessions: Iterable[Document]) -> int:
        """Write data/<name>/redis/sessions.jsonl. Returns the number of sessions written."""

        def check(doc: Document, where: str) -> None:
            if set(doc) != SESSION_FIELDS:
                raise ValueError(
                    f"{where}: session fields must be exactly {sorted(SESSION_FIELDS)}, got {sorted(doc)}"
                )

        return self._write_jsonl("redis", "sessions.jsonl", sessions, check)
