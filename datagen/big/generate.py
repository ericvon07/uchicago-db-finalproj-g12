# Coordinates full-scale synthetic data generation
# and writes the dataset using shared utilities.


import argparse
import json
import random

from datetime import datetime, timezone
from itertools import chain

from datagen.common.fixture import build, CATEGORIES
from datagen.common.writer import Dataset

from datagen.big.catalog import generate_catalog
from datagen.big.customers import generate_customers
from datagen.big.transactions import (
    generate_transactions,
    TRANSACTION_TABLES
)
from datagen.big.events import (
    generate_events,
    generate_sessions
)


def main():
    # Allow configurable dataset sizes for testing and reproducible full-scale data generation.
    parser = argparse.ArgumentParser()

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--users", type=int, default=10000)
    parser.add_argument("--products", type=int, default=5000)
    parser.add_argument("--orders", type=int, default=100000)
    parser.add_argument("--events", type=int, default=500000)
    parser.add_argument("--as-of", default=None)

    args = parser.parse_args()

    # Use a supplied reference timestamp for reproducibility, or the current UTC time for a new dataset.
    if args.as_of:
        now = datetime.fromisoformat(
            args.as_of.replace("Z", "+00:00")
        )

        if now.tzinfo is None:
            parser.error("--as-of requires a timezone")

        now = now.astimezone(timezone.utc)
    else:
        now = datetime.now(timezone.utc)

    now = now.replace(microsecond=0)

    rng = random.Random(args.seed)

    # Preserve the original fixture, including Sarah's shopping history and predefined query test cases.
    fixture = build(now)
    dataset = Dataset("big")

    targets = {
        "users": args.users,
        "products": args.products,
        "orders": args.orders,
        "user_events": args.events
    }

    # Count existing fixture records so the final dataset meets the requested totals without duplicating data.
    existing = {
        "users": len(fixture.tables["users"]),
        "products": len(fixture.tables["products"]),
        "orders": len(fixture.tables["orders"]),
        "user_events": len(
            fixture.collections["user_events"]
        )
    }

    for name, target in targets.items():
        if target <= existing[name]:
            parser.error(
                f"{name} target must exceed "
                f"fixture count {existing[name]}"
            )

    counts = {}

    # Combine existing and generated rows without materializing the entire dataset in memory.
    def write_table(name, rows):
        counts[f"mysql/{name}"] = dataset.write_table(
            name,
            chain(fixture.tables[name], rows)
        )

        print(
            f"mysql/{name}: "
            f"{counts[f'mysql/{name}']:,} rows"
        )

    # Write MongoDB documents using the same shared identifiers as the relational records.
    def write_collection(name, documents):
        counts[f"mongo/{name}"] = (
            dataset.write_collection(
                name,
                chain(
                    fixture.collections[name],
                    documents
                )
            )
        )

        print(
            f"mongo/{name}: "
            f"{counts[f'mongo/{name}']:,} documents"
        )

    print(f"Generating dataset: {dataset.path}")
    print(f"Seed: {args.seed}")
    print(f"As of: {now.isoformat()}")


    # Generate parent entities before dependent transactions and behavioral events.
    users, addresses = generate_customers(
        rng,
        args.users - existing["users"],
        now
    )

    products, variants, documents = generate_catalog(
        rng,
        args.products - existing["products"],
        CATEGORIES
    )

    # Reuse existing reference data from the fixture.
    write_table("categories", [])
    write_table("shipping_options", [])

    write_table("users", users)
    write_table("addresses", addresses)

    write_table("products", products)
    write_table("product_variants", variants)

    write_collection("products", documents)

    order_count = args.orders - existing["orders"]

    transaction_seed = args.seed + 1

    # Replays the same deterministic transaction stream
    # for each table, keeping all IDs consistent.
    for table in TRANSACTION_TABLES:

        rows = (
            row
            for name, row in generate_transactions(
                transaction_seed,
                now,
                users,
                variants,
                products,
                fixture.tables["shipping_options"],
                order_count
            )
            if name == table
        )

        write_table(table, rows)

    # Use independent random seeds for transaction, behavioral event, and session generation.
    events = generate_events(
        random.Random(args.seed + 2),
        args.events - existing["user_events"],
        now,
        users,
        products,
        variants
    )

    write_collection("user_events", events)

    sessions = generate_sessions(
        random.Random(args.seed + 3),
        now,
        users
    )

    counts["redis/sessions"] = (
        dataset.write_sessions(
            chain(fixture.sessions, sessions)
        )
    )

    print(
        f"redis/sessions: "
        f"{counts['redis/sessions']:,} sessions"
    )

    # Record generation parameters and actual row counts for reproducibility, validation, and documentation.
    metadata = {
        "seed": args.seed,
        "generated_as_of": now.isoformat(),
        "targets": targets,
        "counts": counts
    }

    with (dataset.path / "metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=2)

    print("Dataset generation complete.")


if __name__ == "__main__":
    main()
