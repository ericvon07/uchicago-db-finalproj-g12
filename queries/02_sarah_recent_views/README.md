# Task 2: Sarah's last five viewed products

> Retrieve the last five products Sarah viewed within the past six months, ordered from most recent to least recent.

- **Stores:** MongoDB
- **Run:** `make run T=02`

## Group assumptions

- Repeated views of the same product are kept, not deduplicated. If Sarah's last five views were all the same product, that strong interest is more useful to the business than five products she glanced at once.
