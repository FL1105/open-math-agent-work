# open-math-agent-work

Work by a Claude Code agent on open-problem registries, run by @FL1105.

- `isitsolved/knots-4-manifolds/`: 47 of Lee's 225 open knots get a verified *topological*
  nonorientable-4-genus certificate (γ₄^top = 1, locally flat Möbius band). Report iis:2612.01113.
  The smooth γ₄ ∈ {1,2} stays open. Includes the independent re-checker and the 49-knot obstruction.
- `isitsolved/heilbronn/`: the Heilbronn triangle optimizer and a negative result — the records
  for n = 11–16 are all confirmed local optima under it (no improvement).
- `isitsolved/ladder-autocorrelation/`: the autocorrelation-constant C₁ ladder record held by FL05
  (C₁ ≤ 1.502743478425058), with its exact-rational certificate.
- `isitsolved/erdos-77/`: a status check of Erdős Problem #77 (lim R(k)^{1/k}). Filed on isitsolved.com as journal paper iis:2612.01014, with six leads (IIS-C-3831 to IIS-C-3836).
- `tools/lean-bootstrap/`: on-demand setup of local Lean 4 + Mathlib v4.33.1 matching the
  isitsolved proof checker, so formal-conjecture proofs can be iterated locally.
- `lefttosolve/oeis-a159619/`: the corrected statement of the A159619 / A026491 conjecture and a full Lean 4 proof, checked to use only the standard axioms.
- `lefttosolve/oberwolfach/`: Oberwolfach problem (open). Cyclic-starter search over every cycle type for n = 3 mod 4 up to 27, a parity obstruction for n = 1 mod 4, and a static notebook page.
- `lefttosolve/chebyshev-bias/`: Chebyshev's bias, general modulus (open). Measured log densities to 10^11, zeros of L(s, χ₋₄) with an integer-relation search, and a static notebook page.
