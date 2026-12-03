# datagen/

Generators of synthetic data. Each one writes a dataset to `data/<name>/` following the contract in [`data/README.md`](../data/README.md). Loading the files into the databases is the job of `pipeline/`.

| Folder | Dataset | Purpose |
|---|---|---|
| [`small/`](small/) | `data/small/` | Hand-written fixture to write and check the Part 2 queries |
| [`big/`](big/) | `data/big/` | Seeded random data at the scale Part 3 requires |
| [`common/`](common/) | — | Code and data both generators share |

## Why two generators instead of one with a size parameter

The two datasets have different jobs. The small one is **written by hand**: every row is there on purpose, including edge cases (a user with no orders, an order with two payment attempts), so each query result can be checked by eye.

The big one is **random at scale**: realistic distributions and the Part 3 minimums, where nobody checks rows by hand. The full-scale generator preserves the original fixture and extends it with additional synthetic records.

What they share lives in `common/`, so both write the same format and describe the same world.

## Seeds and reproducibility

Random data in the big generator comes from `random.Random(seed)` with a default seed of 42.

The generator also accepts a reference timestamp through the `--as-of` argument. Using the same seed, reference timestamp, dataset sizes, and generator version allows the dataset to be reproduced consistently.

Generation parameters and actual record counts are recorded in `data/big/metadata.json`.

See [`big/README.md`](big/README.md) for full-scale generation, loading, and validation instructions.