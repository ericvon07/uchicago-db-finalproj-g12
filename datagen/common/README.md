# datagen/common/

Code shared by the generators.

| File | What it does |
|---|---|
| `writer.py` | Writes `data/<name>/` in the format of [`data/README.md`](../../data/README.md). Fails if a row does not match it. |
| `fixture.py` | The hand-written data: catalog, 6 users including Sarah, and their history. |

For `big/`: write the fixture first, then random data with ids from 10,000. No other user named Sarah.
