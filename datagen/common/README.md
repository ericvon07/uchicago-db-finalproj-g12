# datagen/common/

Code shared by the generators.

| File | What it does |
|---|---|
| `fixture.py` | The hand-written data: 3 categories, 12 products, 6 users including Sarah (`user_id` 101), and their history. |
| `writer.py` | Writes `data/<name>/` in the format of [`data/README.md`](../../data/README.md). Fails if a row does not match it. |

`big/` writes the fixture first, then random data with ids from 10,000, so ids never collide. No random user is named Sarah.
