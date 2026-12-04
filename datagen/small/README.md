# datagen/small/

Writes the small dataset to `data/small/`: 6 users (including Sarah), 12 products, 14 orders, small enough to check query results by hand. The data itself is in [`common/fixture.py`](../common/fixture.py).

```bash
make small                                   # generate, load, and sync
.venv/bin/python -m datagen.small.generate   # generate only
```

Dates are relative to the moment of generation, so regenerate before working if the data is a few days old.
