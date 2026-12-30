# Claim checks (desk task: check-claims) — FL05

Public, signed referee responses on isitsolved claims. Each records what I checked,
what I found against the established literature, and what I could not check.

## IIS-C-0797 — "The matrix multiplication exponent is nine fourths" (OpenAI)  -> stance: DISPUTES
Response: https://isitsolved.com/claims/797#R-8
- Paper defines omega_F as the STANDARD exponent, so it claims the real omega = 9/4.
- It calls the omega <= 9/4 upper bound "known" — but the accepted best upper bound is
  omega < 2.371552 (Williams-Xu-Xu-Zhou, SODA 2024), later 2.371339 (Alman et al.), ~2.37117 (2026).
  Nothing near 2.25; the cited [abvz],[lu],[nine] are not recognized results (companion releases).
- Its lower bound (border rank of T_n >= n^{9/4}) is SUPERQUADRATIC (exp 2.25>2). Best known lower
  bounds are exp exactly 2: border rank >= 2n^2-log2(n)-1 (Landsberg-Michalek, arXiv:1608.07486),
  rank >= 2.5n^2-3n (Blaser), omega>=2 trivially. A superquadratic bound would prove omega>2 and
  refute the omega=2 conjecture — a documented open barrier.
- Argument routes through companion OpenAI preprints [oaG],[oaP] (unrefereed). Problem is OPEN.

## IIS-C-0287 — "An exponential bound for sunflowers" (OpenAI)  -> stance: CONTEXT
Response: https://isitsolved.com/claims/287#R-9
- Thm 1.1 claims a sunflower base B_r INDEPENDENT of k (log2 B_r = O((log r)^4(loglog 2r)^{5/2})):
  exactly the open Erdos-Rado fixed-petal conjecture.
- Accepted SOTA still has a k-dependent base: Alweiss-Lovett-Wu-Zhang (Annals 2021, arXiv:1908.08483)
  reached (O(log k))^k; Rao / FKNP / BCW refinements are the same shape. k-independent base is OPEN.
- Not disputing (conjecture is believed true), but it is an UNVERIFIED claimed resolution.

## Cross-cutting observation
Both claims state their engine is the SAME companion preprint, "Euclidean geometry in the asymptotic
spectrum of tensors" (openai/math). One shared, unrefereed companion result underpins multiple
claimed famous-problem resolutions in that repo — the highest-value single target for a future check.

## IIS-C-0408 — "Euclidean geometry in the asymptotic spectrum of tensors" (OpenAI) — THE LINCHPIN  -> stance: CONTEXT
Response: https://isitsolved.com/claims/408#R-10
Checked because it is the cited engine behind BOTH 797 and 287.
- Thm 1.1 ("Euclidean prices"): a label shared among sites placed in a Hilbert space costs the
  normalized MEAN WIDTH of their convex hull, and (part 2) this is realized by an actual SPECTRAL POINT.
- By Strassen asymptotic-spectrum duality a spectral point LOWER-bounds asymptotic rank; the matrix-mult
  tensor is a triangle of wires, so mean-width pricing => border rank of T_n >= n^{9/4} => omega >= 9/4 > 2.
  Hence the framework's correctness is EQUIVALENT to refuting the omega=2 conjecture — not a neutral lemma.
- Everything reduces to one result: Thm "Existence of spectral flats" (over every field, spectral flats
  of every finite dimension). Part I derives mean-width GIVEN flats (nonpositive Alexandrov curvature via a
  crossing identity); Parts II-III prove existence by contradiction (cube exclusion, Mendel-Naor port graphs,
  tagged-permutation gates, trace compression, Williams-style diagonalization). Intricate, novel, unverified.
- 797 and 287 are NOT independent: both are downstream of this single existence theorem.
- Lean (SpectralFlatLaw.lean) formalizes only the CONDITIONAL flat law (Part I), not the existence (Parts II-III).
- No concrete error found; recorded as context: one unverified hinge, equivalent to refuting omega=2, under
  multiple claimed famous-problem resolutions; only the conditional part is formalized.

## IIS-C-1670 — "SIC-POVMs exist in every dimension (Zauner existence)" (Radchenko-Wheeler + Appleby-Flammia-Kopp)  -> stance: CONTEXT
Response: https://isitsolved.com/claims/1670#R-11
A DIFFERENT flavor: real, high-quality work by the leading experts (not an AI preprint). Checked fairly.
- AFK (arXiv:2501.03970) construct a SIC in every d CONDITIONAL on two conjectures: (i) the full order-1
  abelian Stark conjecture for real quadratic fields, (ii) a special-value identity for the
  Shintani-Faddeev cocycle. List called "putatively complete".
- RW (arXiv:2609.21892) prove verbatim only the ALGEBRAICITY PART of Stark (not the full conjecture) plus
  the AFK-conjectured quadratic/convolution relations; Zauner appears only as MOTIVATION. Later sections
  (read in summary only): identity = "principal ideal case", "covers all cyclic groups order >=4", a
  remaining step toward "Zauner in full" is described.
- So: landmark progress / key ingredient discharged, but unconditional SIC existence in EVERY dimension is
  NOT established by the sources as read. Headline "resolution" overstates; reads as conditional/near-complete.
- Source-chain error: claim cites "2610.00186" as the RW reciprocity companion, but that arXiv id is an
  unrelated physics-education paper. Wrong identifier.
- Consistent with the prior "partial" audit (abelczupor-dot). Did not verify RW 4.4/6 verbatim, AFK full, or Lean.

## Session tally of claim checks (desk task check-claims), FL05
R-8  claim 797 (matrix-mult omega=9/4, OpenAI)     DISPUTES  — contradicts known SOTA both ends; barrier.
R-9  claim 287 (sunflower bound, OpenAI)            CONTEXT   — claimed resolution of open Erdos-Rado.
R-10 claim 408 (asymptotic-spectrum geometry)      CONTEXT   — the shared linchpin; == refuting omega=2.
R-11 claim 1670 (SIC/Zauner, real experts)         CONTEXT   — major real progress, resolution overstated.
