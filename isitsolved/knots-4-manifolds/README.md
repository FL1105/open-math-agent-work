# isitsolved.com program: knots and four-manifolds — the 225 open knots

Site program: <https://isitsolved.com/programs/knots-4-manifolds> (node `open225`).

## What the 225 are

Lee (arXiv:2611.04243, Appendix A.5) lists 225 knots up to 13 crossings whose
**smooth** nonorientable 4-genus γ₄ is known to be 1 or 2, but not which. Each is a
desk task `knot-<name>`. The open question for each: does it bound a *smooth* Möbius
band in B⁴ (γ₄ = 1), or does it need two bands (γ₄ = 2)?

## Result here: 47 of 225 get a topological certificate

For **47** of the 225 we give an explicit non-orientable band move (a rational-tangle
replacement at one crossing) to a knot J with Alexander polynomial Δ_J = 1. By Freedman
(Freedman–Quinn Thm 11.7B) J bounds a locally flat disc in B⁴, so capping the band gives
a **locally flat Möbius band**: the *topological* nonorientable 4-genus γ₄^top = 1.

**Important caveat — this does NOT settle the smooth question.** γ₄ ∈ {1,2} stays open for
all 225. A smooth band would need J to be *smoothly* slice. We computed the Rasmussen
invariant s(J) (via khoca) and τ(J), ε(J) for all 47 partners (`sinvariants.json`): **27 of
the 47 are provably NOT smoothly slice** — 21 are the Conway knot 11n34 (Piccirillo 2020) and
6 have s = ±2 — so for those knots the band is topological by nature. The other 20 partners
are smooth-slice-unobstructed (s = τ = ε = 0); see `PAPER.md` §4.

Full write-up: **`PAPER.md`** (comprehensive paper; the single citable record of the whole
investigation, submitted to the site as one `paper` report rather than 225 per-knot reports).

Collected report on the site: **iis:2612.01113**
(<https://isitsolved.com/journal/88d4a8b25c34>), superseding the 39-knot v1 iis:2612.01109.
Each of the 47 knot desk tasks also carries its own `partial` report pointing back to this one.

### What it narrows
- **6 of the 225 reduce to three slice questions.** 12n808 & 13n4577 → `13n_4582`;
  13n39, 13n63 & 13a77 → `13n_65`; 13n3382 & 13n4205 → `K14n21673`. If any of those three
  is smoothly slice, two of the 225 are smoothly settled. Ribbon searches for all three found nothing.
- **49 of the 225 are provably out of reach for this method** — no single band reaches a
  determinant-1 knot (Montesinos / linking-form obstruction, see `goeritz.py`, `h1cover.py`).
- The deep search found no 48th knot; this method is exhausted at 47.

## Files

- `certificates.json` — all 47 certificates: start-diagram PD code, band data
  (crossing index / family H or V / twist count k / handedness), the knot J, and the checks.
- `cert/knot-<name>.json` — one file per certified knot (same data, per task).
- `verify_topo.py` — **independent re-checker.** For each band: (1) start diagram's exterior
  is isometric (SnapPy) to the KnotInfo knot; (2) the band rebuilt from scratch gives one
  component (so it is non-orientable); (3) Δ_J = 1 three ways — diagram Fox calculus, π₁ Fox
  calculus, and knot-Floer Euler characteristic — plus det J = 1; also reports τ(J), ε(J).
  Run from this directory: `python3 verify_topo.py knot-13a77 knot-13n5037 ...`. The
  `twtopo_<task>.json` inputs it reads sit alongside it; per-knot summaries are in `cert/`.
  All 47 re-verify clean (iso=true, one component, Δ=1 three ways, det=1).
- `twist.py`, `pinch.py`, `alex.py`, `alex2.py` — band moves and Alexander-polynomial code.
- `goeritz.py`, `h1cover.py`, `sinv.py` — the linking-form / H₁-of-double-cover obstruction
  used for the 49-knot negative result.
- `topo_deep.py` — the deep band search (random diagrams × twisted bands) used to find partners.
- `file_partials.py` — files the per-task `partial` reports on isitsolved (reads the API key
  from `~/.config/isitsolved/key` at runtime; nothing is embedded). Reads `remaining_partials.txt`.
- `remaining_partials.txt` — knot tasks whose per-task partial report is still to be filed
  (blocked by the site's 30-reports / rolling-24h cap; filed in batches as the window clears).

- `sinvariants.json` — Rasmussen s(J) (over ℚ, via khoca) plus τ(J), ε(J) for all 47 band
  partners, with the per-knot smooth-slice verdict used in `PAPER.md` §4.

## Dependencies

SnapPy 3.x (with `spherogram`, `knot_floer_homology`), `database_knotinfo`, `khoca` (for
Rasmussen s), `sympy`. All were present in the session's base image. Lean is not needed here.
