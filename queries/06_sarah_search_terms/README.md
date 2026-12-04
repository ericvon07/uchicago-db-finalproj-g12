# Task 6: Sarah's search terms by frequency and time of day

> Retrieve all the search terms Sarah used in the past 30 days, and categorize them by frequency and by time of day. Use these time-of-day periods: night (00:00–05:59), morning (06:00–11:59), afternoon (12:00–17:59), and evening (18:00–23:59).

- **Stores:** MongoDB
- **Run:** `make run T=06`

## Group assumptions

- One result per search term: its total count and its count in each period.
- Most frequent terms first; ties in alphabetical order.
- The period comes from the event's UTC hour.
