# Oberwolfach problem: search and notebook

Target: `AlspachConjecture.alspach_conjecture.variants.oberwolfach` on lefttosolve.com. **Not solved here**; the general statement is open.

- `starter.cpp`, `run_search.py`: search for a cyclic starter for each cycle type, n = 3 mod 4, with an independent check of each solution.
- `results.jsonl`: one line per type (`found`, `none` = exhaustive, `timeout`).
- `entries.json`: the notebook's text. Add an object here to add a page section and its navigation link.
- `site/`: static page. `site/publish.sh` rebuilds `site/data.js`, commits and pushes; `site/publish.sh 60` repeats every minute.
