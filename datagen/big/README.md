# datagen/big/

Writes the full-scale dataset for Part 3 to `data/big/`. Status: not started.

## What to build

A generator that follows the same contract as `small/` ([`data/README.md`](../../data/README.md)) and reuses `common/`. The pipeline, queries, and checks then work on it unchanged.

Differences from `small/`:
- Rows are **random**, from `random.Random(seed)` with a fixed seed, so the dataset is reproducible.
- It must meet the Part 3 minimums: 10,000 users, 5,000 products, 100,000 orders, 500,000 user events (views, searches, clicks, cart actions).
- Categories include at least fashion, headphones, and home décor, each with its own attributes and variants.
- Timestamps spread realistically over the past 12 months, up to the day of generation.
- Include Sarah from `common/` (at least 5 orders in the past 12 months, one with headphones, a return, views in the past 6 months, searches in the past 30 days, carts on two devices), so the Sarah tasks stay checkable by hand.
- Ids must stay consistent across all files.

At this scale, write files in streaming (row by row) instead of building everything in memory.
