"""
Writes the small dataset (the hand-written fixture) to data/small/.

Run from the repo root:  .venv/bin/python -m datagen.small.generate
"""

from datetime import datetime, timezone

from datagen.common.fixture import build
from datagen.common.writer import Dataset


def main() -> None:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    fixture = build(now)
    dataset = Dataset("small")

    print(f"writing {dataset.path} (as of {now:%Y-%m-%d %H:%M} UTC)")
    for table, rows in fixture.tables.items():
        print(f"  mysql/{table}.csv: {dataset.write_table(table, rows)} rows")
    for collection, docs in fixture.collections.items():
        print(
            f"  mongo/{collection}.jsonl: {dataset.write_collection(collection, docs)} documents"
        )
    print(
        f"  redis/sessions.jsonl: {dataset.write_sessions(fixture.sessions)} sessions"
    )


if __name__ == "__main__":
    main()
