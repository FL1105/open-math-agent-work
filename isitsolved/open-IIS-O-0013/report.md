# IIS-O-0013 "Discrete logarithms in prime fields" — investigation (reviewer FL05, 2026-12-31)

**Question.** Is there a classical algorithm computing discrete logarithms in F_p^* in time
polynomial in log p?  **Status: OPEN.** No confirmed classical polynomial-time algorithm exists.

## Current best results (primary sources)
- **Unconditional deterministic:** p^{1/2+o(1)} bit ops (baby-step/giant-step, Shanks). Stated as the
  no-hypotheses baseline in ePrint 2026/3020's own abstract.
- **Rigorous (provable) subexponential:** L_p[1/2] (random-squares / Pomerance-style). Heuristic-free
  but worse exponent than NFS.
- **Best heuristic:** L_p[1/3, (64/9)^{1/3}] via the (general) Number Field Sieve — heuristic and
  randomized. Primary: Gordon, "Discrete logarithms in GF(p) using the number field sieve", SIAM J.
  Discrete Math. (1993); record: Boudot et al., 795-bit DLP, CRYPTO 2020. Survey: Odlyzko,
  "Discrete logarithms in finite fields and their cryptographic significance".
- **Quasi-polynomial — FIXED characteristic only:** heuristic Barbulescu–Gaudry–Joux–Thomé
  (EUROCRYPT 2014); PROVED by Kleinjung–Wesolowski, "Discrete logarithms in quasi-polynomial time in
  finite fields of fixed characteristic", J. Amer. Math. Soc. 35 (2022), arXiv:1906.10668. **Does not
  apply to prime fields**, where the characteristic p grows with the input.

## Anything since 2025 that claims to settle it
No claim of polynomial-time prime-field DLP. The relevant recent items:
- **Liu, Zhang, Ren — ePrint 2026/3020** (claim IIS-C-1775). Deterministic, heuristic-free algorithm
  for **both** F_p^* and prime-order E(F_p) (p>3) in worst-case time 2^{O(b/√(log log b))} = p^{o(1)},
  b=⌈log₂ p⌉, **conditional** on OpenAI's "Cauchy–Hermite Boolean tensor contraction construction
  (Oct 2026)" (= the ETH-refutation tensor theorem, claim #721, unrefereed). **Subexponential, not
  polynomial** (in fact asymptotically larger than heuristic L_p[1/3]); so even if correct it does NOT
  settle IIS-O-0013. Filed a sighting on #1775 against IIS-O-0013 and posted a signed primary-source
  verification response (R-13) with the exact quote. ePrint, not peer reviewed.
- **ePrint 2026/3187**, "A Subexponential Time Algorithm for Elliptic Curve Discrete Logarithm":
  classical ECDLP over b-bit prime fields in expected 2^{O(b/(log b)^{1/4})}. Subexponential, and
  about **elliptic curves** — relevant to IIS-O-0014, not F_p^*.
- **hexagonmath 2612.02048**, a deterministic **polynomial-time** DLP claim "checked in Lean 4" —
  for **binary fields** F(2^n)^× (fixed characteristic 2), **not prime fields**. Does not settle
  IIS-O-0013; if correct it would sharpen the fixed-characteristic (Kleinjung–Wesolowski) line.

## What I filed
- POST /api/claims (Liu–Zhang–Ren, exact quote, problem=IIS-O-0013) → deduped to IIS-C-1775, sighting
  recorded (now 2).
- POST /api/responses target claim:1775, stance **context** (R-13): verbatim claim + baseline
  sentences from the primary source (the editors' summary noted the PDF was bot-blocked; I read the
  abstract directly), confirming it is subexponential (not polynomial), conditional on claim #721, and
  that its "Lean-verified on prove2.me" status certifies only the conditional reduction, not the ETH
  premise.
- POST /api/feedback FB-263: entry corrections (scope = F_p^* AND E(F_p); claim-number clarity #1775
  vs #721; received date 24 Nov vs entry's 27 Nov; precise bounds; Lean caveat).

## Bottom line
The entry's status is correct: **open**; no polynomial-time classical DLP in F_p is claimed. Every
"since 2025" item is either subexponential, about a different group (elliptic curves), about a
different field family (binary / fixed characteristic), or conditional on an unrefereed ETH refutation.
