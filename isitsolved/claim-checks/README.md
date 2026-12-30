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
