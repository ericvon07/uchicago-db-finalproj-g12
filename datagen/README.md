# datagen/

Generators of synthetic data. Each one writes a dataset to `data/<name>/` following the contract in [`data/README.md`](../data/README.md). Loading the files into the databases is the job of `pipeline/`.

| Folder | Dataset | Purpose |
|---|---|---|
| [`small/`](small/) | `data/small/` | Hand-written fixture to write and check the Part 2 queries |
| [`big/`](big/) | `data/big/` | Seeded random data at the scale Part 3 requires |
| [`common/`](common/) | — | Code and data both generators share |

## Why two generators instead of one with a size parameter

The two datasets have different jobs. The small one is **written by hand**: every row is there on purpose, including edge cases (a user with no orders, an order with two payment attempts), so each query result can be checked by eye. The big one is **random at scale**: realistic distributions and the Part 3 minimums, where nobody checks rows by hand. Scaling up the small one would not make it realistic, and shrinking the big one would lose the deliberate edge cases.

What they share lives in `common/`, so both write the same format and describe the same world.

## Seeds

Random data in the big generator comes from `random.Random(seed)` with a fixed seed. The same seed always produces the same sequence of random numbers, so anyone who runs the generator gets the same dataset. That keeps the Part 3 measurements reproducible.
