# datagen/

Synthetic data generators. Each writes a dataset to `data/<name>/` in the format of [`data/README.md`](../data/README.md); `pipeline/` loads it into the databases.

| Folder | Writes | Purpose |
|---|---|---|
| [`small/`](small/) | `data/small/` | Hand-written fixture for writing and checking the Part 2 queries |
| [`big/`](big/) | `data/big/` | The fixture plus seeded random data at the scale Part 3 requires |
| [`common/`](common/) | — | The fixture and the file writer, shared by both |

## Why two generators

The datasets have different jobs. The small one is **written by hand**: every row is there on purpose, including edge cases (a user with no orders, an order with two payment attempts), so each query result can be checked by eye. The big one is **random at scale**, with realistic distributions and the Part 3 minimums. It keeps the fixture, including Sarah's history, so the Part 2 queries still find her data.

Both use `common/`, so they write the same format and describe the same world.
