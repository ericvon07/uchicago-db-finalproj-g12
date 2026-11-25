# datagen/small/

Generates the small dataset into `data/small/`.

```bash
.venv/bin/python -m datagen.small.generate
```

Run from the repo root. Rerun before working: dates are relative to the moment you generate.

- 6 users (including Sarah), 12 products, 14 orders. Small enough to check query results by hand.
- The data is defined in `datagen/common/fixture.py`.
- Use it to write and debug the Part 2 queries.
