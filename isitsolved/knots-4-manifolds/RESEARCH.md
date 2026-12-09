# New approaches to the SMOOTH γ₄ question on Lee's 225 knots

Status recap. We certified γ₄^top = 1 (topological) for 47 of the 225 via non-orientable
bands to Alexander-polynomial-1 knots (Freedman). The **smooth** value γ₄ ∈ {1, 2} is open for
all 225 — no knot among them is smoothly settled, by us or in the literature. The band→Δ=1
method is exhausted for the *topological* question. This note lays out approaches aimed at the
*smooth* question, where a single success would be the first smooth settlement of one of the 225.

Two directions: **upper bound** γ₄ ≤ 1 (exhibit a smooth Möbius band) and **lower bound**
γ₄ ≥ 2 (obstruct every smooth Möbius band).

## A. Slice-targeted band search (upper bound; best shot at a first smooth win)

A smooth Möbius band for K ⇔ a non-orientable band from K to a *smoothly slice* knot J
(the band + the slice disc of J). Our topological search accepted any Δ_J = 1; those J were
not known smoothly slice. **New constraint: demand that J be smoothly slice.**

Concretely, over the 225 (prioritising the 47 that already have γ₄^top = 1, so a band exists):
- Enumerate non-orientable bands with a *wider* move set than before — twist count k ≤ 5,
  two-crossing (genus-building) bands, and bands not localised at a single crossing
  (band attached along a short arc between two strands of a simplified diagram).
- After each band, identify the resulting knot J with SnapPy and test it against the
  **KnotInfo smoothly-slice list** (the `slice`/`smoothly slice` flag), not merely Δ_J = 1.
  Also accept J = unknot or a one-band ribbon (band to the 2-component unlink).
- A hit ⇒ γ₄(K) = 1 smoothly. This settles K (and is checkable by the same verifier,
  plus KnotInfo's slice certificate for J).

Why it may work where the topological search "succeeded but didn't settle": the slice knots
are a thin subset of Δ = 1 knots, so we were landing on non-slice Δ = 1 knots (mostly the
Conway knot). Widening the move set increases the chance of reaching an actually-slice target.

## B. The three bottleneck slice questions

6 of the 225 reduce to the smooth slice status of `13n_4582`, `13n_65`, `K14n21673`
(all τ = ε = 0, so unobstructed by τ). Two sub-tasks, each decisive:
1. **Prove one slice** — a deeper ribbon-disc search than before: more diagrams (10⁴–10⁵),
   two- and three-band ribbon moves, and band moves guided by the Alexander/Jones data.
   A ribbon disc for any one settles two of the 225 smoothly.
2. **Decide if it is worth it** — compute every cheap smooth slice obstruction on each:
   Rasmussen s over 𝔽₂, 𝔽₃, ℚ (khoca); Ozsváth–Szabó–Stipsicz υ and the full ΥK(t);
   the d-invariants of the double branched cover Σ₂(J) (Σ₂(J) is a QHS³ when det J ≠ 0 — but
   det J = 1 here, so Σ₂(J) is a homology sphere, and the Manolescu–Owens / Frøyshov
   invariants apply). If any obstruction is non-zero, that J is not slice and effort moves on.

## C. Smooth lower bounds γ₄ ≥ 2 (to settle the other direction)

For K with γ₄^top = 1 but γ₄ possibly 2, a smooth obstruction to nonorientable genus 1:
- **Batson / Ozsváth–Szabó–Stipsicz–Jabuka–Kelly** bound from the d-invariant of Σ₂(K) and
  its spin^c structures (nonorientable analogue of the slice–Bennequin / d-invariant slice
  obstruction). γ₄(K) ≥ 1 + (a d-invariant / signature defect term).
- The Gordon–Litherland signature of a spanning (possibly non-orientable) surface.
Caveat: Lee (Thm B) already used signature-type obstructions to pin γ₄ = 2 for 41 knots, so
these are likely saturated on the 225. Worth a *computational* pass only to catch any case the
paper's method left as {1,2} that a full d-invariant computation actually forces to 2.

## D. The 49 structurally-obstructed knots

These admit no single band to a det = 1 knot (our linking-form / Montesinos obstruction, see
`goeritz.py`). A *smooth* band for them, if any, must go to a smoothly slice knot of
determinant m² > 1 (e.g. det 9, 25, 49 slice knots). A targeted search to such J only — a
different, smaller target set — is the only route left for this group.

## Plan of record
1. Run **A** (slice-targeted widened band search) over the 225 — the highest-EV new attempt.
2. Run **B.1** (deep ribbon search) on the three bottleneck knots in parallel; **B.2**
   (obstruction battery) to prune.
3. If **A/B** yield a smooth band / slice disc, verify independently and submit as a genuine
   *smooth* γ₄ = 1 result (the first among the 225) — not merely topological.
4. **C/D** are lower-EV; run only if **A/B** stall.
