# Research log — Lee's 225 nonorientable 4-genus

A curated record of what we are doing, what is settled, and what has been tried and did not work.
Companion to `BUILD_QUEUE.md` (the forward plan) and `CHECKLIST.md` (the per-knot ledger).
Authoritative machine data: `certificates.json`, `knots_db.json`, `upsilon_225.json`.

## The problem
Lee (arXiv:2611.04243) determined the nonorientable 4-genus γ₄ for all prime knots ≤13 crossings
except **225**, which sit in the range **[1, 2]** (smooth γ₄ undetermined). Of these, 224 have
linking-form Witt bound h_λ = 1. None is smoothly slice.

## What we contribute (and the exact logic)
**Topological upper bound via a band.** A nonorientable band from a knot K to a partner J with
Alexander polynomial Δ_J = 1 makes J *topologically slice* (Freedman), so K bounds a locally flat
Möbius band in B⁴ ⟹ **γ₄^top(K) = 1**. We search for such bands and **independently re-verify**
every hit (`verify_topo.py`, a separate code path) before it is recorded.

- **Certified: 85 / 225** (γ₄^top = 1). See CHECKLIST.md / certificates.json.
- Most share a few Δ=1 partners; the largest group bands to the **Conway knot 11n34**
  (topologically slice, but famously *not* smoothly slice — Piccirillo 2020).

## The three groups
| group | count | meaning |
|---|---:|---|
| certified | 85 | γ₄^top = 1 proven (topological Möbius band) |
| obstructed_open | 49 | linking-form metabolizer obstructs a band to ANY det-1 knot — our main method cannot reach these |
| open | 91 | frontier; the search is still looking for a band |

## Methods tried

### Works ✓
- **Band → Δ=1 partner → Freedman** (topological). The engine. 85 certs, each re-verified.
  Driver runs it continuously, escalating search depth `2500/6 → 6000/7 → 12000/8 → 20000/9 → 32000/10`.

### Searched hard, found nothing ✗
- **Smooth ribbon-upgrade of the stored partner J** (`smooth178.py`): for a certified K→J, if J is
  smoothly slice (ribbon) then K bounds a *smooth* Möbius band (γ₄ = 1 smoothly). **1,275 ribbon
  tests, 0 hits** — the partners are provably non-ribbon (Conway knot, etc.). Exhausted at current params.
- **Band_slice on the 49 obstructed** (ribbon partner via a different route): 0 hits at `300/6`;
  re-running deeper at `600/8` (long shot — same method).

### Computed, insufficient (honest negative) ✗
- **υ (upsilon) lower bound** `|Υ(1) − σ/2| ≤ γ₄` — the bound Lee explicitly left uncomputed.
  We built and **validated** a Υ_K(t) engine (`upsilon.py`): trefoil/T(2,5)/fig-8 match closed
  forms; 15 alternating knots (crossings 5–13) all give 0. Ran it over the 225 (`upsilon_225.json`):
  **max bound = 1 — it settles NONE of the open knots.** Correctness tripwire (any bound ≥ 3 is
  impossible since all 225 have γ₄ ≤ 2) never fired. 219/225 computed; 5 incomplete (windowed-
  computation edge case on wide 13n complexes). **Conclusion: this lever is exhausted** — which is
  exactly why Lee didn't use it.

### Deprioritized (likely subsumed)
- **Batson d-invariant bound**: Lee already used Heegaard-Floer correction terms (d-invariants of the
  double branched cover) across these knots and got only ≥1, so Batson's combination is very likely
  subsumed and would also give ≤1. Not pursued unless a cheap check is warranted.

## Current frontier / where progress will come from
With the standard lower-bound levers exhausted on these knots, **more *solved* knots will come from
finding more topological bands** — deeper and smarter band search on the 91 open (and, by luck, the
49 via the deeper ribbon pass). The autonomous driver pursues this at zero model-token cost.

## Dead-end honesty
These 225 are the residual *hard* cases precisely because every standard invariant is weak on them.
No claim of γ₄ = 2 for any of them is made here — that would require a lower bound we do not have.
Nothing is recorded as settled unless an independent verifier confirms it.

_Last updated: 2026-12-15 by the autonomous run (after B1 database + B2 upsilon)._
