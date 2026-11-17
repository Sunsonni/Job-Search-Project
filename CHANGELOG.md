# Change Log: differences from the Project 1A design

Fill in one row per difference between the 1A design and what was built.
Compare against your 1A Level 1/2/3 diagrams and write the real reason, not a generic one.

| # | 1A design said | Final implementation | Why it changed |
| --- | --- | --- | --- |
| 1 | _(e.g. job source in 1A)_ | Indeed via python-jobspy | _(e.g. no key, no cost)_ |
| 2 | _(e.g. how similarity was computed in 1A)_ | Keyword-overlap score | _(why)_ |
| 3 | _(e.g. resume input in 1A)_ | PDF only, with a review step to edit keywords | _(why)_ |
| 4 | _(e.g. storage in 1A)_ | SQLite with a 24h search cache | _(why)_ |
| 5 | _(top-5 display in 1A)_ | _(fill in)_ | _(why)_ |

## Additions not in 1A

- Generic keyword extraction (`generic_terms.py`): the curated tech list found almost nothing on a healthcare resume, so keywords are now the curated terms plus repeated words/phrases from the resume itself (frequency-based, no model needed)

- Favorites (per-browser anonymous id)
- Job preview modal
- Search filters (job type, posted within, distance, remote)
