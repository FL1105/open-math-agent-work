# Non-orientable 4-genus toolkit (Lee's 225 knots)

## The logic
- γ₄(K) = 1 iff K bounds a Möbius band in B⁴. A **non-orientable band move** K → J (a band
  between two distinct knots is necessarily non-orientable) plus a disc for J gives a Möbius band.
- **Topological**: if Δ_J = 1, J is topologically slice (Freedman / Freedman–Quinn 11.7B), so K
  has γ₄^top = 1. Verify Δ=1 three independent ways (diagram, π₁ Fox calculus, HFK) — this is how
  49 of the 225 were certified (as of 2026-12-10; 12a1263 and 13n4999 added by deep topological band search).
- **Smooth**: needs J *smoothly* slice. Δ=1 is not enough: the Conway knot 11n34 has Δ=1, s=τ=0,
  and is not smoothly slice (Piccirillo 2020). Close routes with: Rasmussen s ≠ 0 (any
  characteristic), KnotInfo smooth_four_genus ≥ 1, known theorems.
- A smooth hit settles γ₄ = 1 both smoothly *and* topologically, so smooth searches can run over
  all 225, not only the topologically certified ones.

## Searches
- **Single band**: random diagrams (`K.backtrack(steps=5..40); K.simplify('basic')`), every
  twisted band at every crossing (families H/V, twists k ≤ kmax, both handednesses), keep results
  that are knots; accept J if `simplify('global')` gives 0 crossings (unknot — self-certifying) or
  SnapPy `identify()` maps J to a KnotInfo knot with smooth 4-genus 0 (verify afterwards).
- **Ribbon-Möbius (two bands)**: K → J (non-orientable band) → 2-component unlink (orientable band
  on J). Two discs + two bands give χ = 0, non-orientable, one boundary, i.e. a smooth Möbius band.
  This reaches unnamed J's above 13 crossings that KnotInfo lookups miss. Filter J first by the
  cheap necessary conditions for sliceness (signature 0, determinant a perfect square) — most J
  fail, which keeps the expensive ribbon check rare. Dedupe J by (crossings, hyperbolic volume).
- Unlink certificate: component count before simplifying, then 0 crossings after `simplify('global')`.
- Ribbon searches directly on candidate J's (band to 2-component unlink) are a separate, cheap check.

## Invariants without Sage
- `Link.signature()` / `determinant()` raise SageNotAvailable. Use the Seifert matrix instead:
  `V = np.array(L.seifert_matrix(), float); e = eigvalsh(V+V.T)`; signature = #pos − #neg
  (sign convention may flip; only "= 0" matters for filtering). Determinant: Bareiss elimination on
  the coloring matrix from the PD code, or |det(V+Vᵀ)|. Sanity: 3_1 → (±2, 3), 6_1 → (0, 9).
- **Rasmussen s** via khoca `InteractiveCalculator(coefficient_ring, frobenius_algebra)`:
  ℚ = (1,(-1,0)), 𝔽₂ = (2,(0,-1)), 𝔽₃ = (3,(0,-1)), 𝔽₅ = (5,(-1,0)). Read the two q-degrees on
  the "infinity" page; s = min + 1. Sanity: trefoil ±2, figure-8 0. Check several characteristics —
  s can be 0 over ℚ but the knot still not slice, and different characteristics can disagree.

## KnotInfo gotchas
- `knotinfo_data_complete.csv` (from `database_knotinfo`) is `|`-delimited and every field is
  doubled: real fields are the **even** indices, `line.split('|')[::2]` and `hdr[::2]` — always,
  not conditionally (a conditional de-doubling silently gave wrong values once).
- Names are zero-padded: SnapPy `K13n65` ↔ KnotInfo `13n_0065`; try padded and unpadded forms.
  Confirm a name map by matching Alexander polynomial and s, not by string alone.
- Coverage is ≤ 13 crossings; partners with 14+ crossings need computed invariants.
- `smooth_four_genus` can be an interval like `[0,1]` — that means open, and resolving it is
  a citable result in its own right.
