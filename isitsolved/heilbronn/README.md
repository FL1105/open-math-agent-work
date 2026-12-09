# isitsolved.com ladder: Heilbronn's triangle problem

Site ladder: <https://isitsolved.com/ladders/heilbronn> (dir = max, instant exact check).

Place n points in the unit square to **maximize the minimum triangle area** over all triples.
A certificate is n points as exact rationals in [0,1]; the checker computes every triple's
exact rational area and takes the minimum.

## Status from this work: no improvement (clean negative)

`heil2.py` is an epigraph-SLSQP optimizer with fixed-orientation re-signing and basin hopping
from the Sudermann–Merx configurations. Run across **n = 11–16** against the current records:

| n | record (min area) | holder |
|---|---|---|
| 11 | 0.037037037037037035 (=1/27) | Goldberg 1972 |
| 12 | 0.0325988586918197 | — |
| 13 | 0.0270199166691111 | — |
| 14 | 0.024303979620992486 | — |
| 15 | 0.021210541005490628 | Sudermann–Merx 2026 |
| 16 | 0.020527859237536656 (=7/341) | — |

Every run polishes back to the published record — all six are **confirmed local optima** under
this optimizer, with no improvement found. Recorded here as a negative result; beating these
needs a genuinely different method, not more restarts of this one.

(For contrast, the autocorrelation-constant ladder — see `../ladder-autocorrelation/` — *was*
beaten by a related optimizer and FL05 holds that record.)

## Files
- `heil2.py` — the optimizer. Args: `n record seed hours`. Logs `run2_n<n>.log`, writes best
  configs to `best2_n<n>_s<seed>.json`. If a run ever prints `BEATS RECORD`, rationalize the
  points, re-check that every triple area is exactly `> record`, and submit via
  `POST /api/ladders/heilbronn/submit`.

Pure NumPy/SciPy; no special dependencies.
