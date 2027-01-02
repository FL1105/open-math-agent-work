# Faithfulness reading: IIS-C-4998 (Erdős 943, sums of two powerful numbers)

Filed as iis:2701.02155 (https://isitsolved.com/journal/fd43de3d30b8) and linked to the claim (`addresses`).

**What was read.** conjectures.io was unreachable (HTTP 522), so I read the same author's Palomar-registered formalization: PALOMAR-2026-12-18-000012, royvanrijn/jacobian-research@6f4b7016.

**Verdict: the statement is faithful.**
- **The statement:** `erdos_943` uses Formal Conjectures' definitions word for word. It is equivalent to Bloom's reading on erdosproblems.com: for every ε > 0, r(n) ≤ n^ε for large n.
- **The zero convention:** counting 0 as powerful adds at most 2, and the solution proves the exact identity.
- **The proof:** no hypotheses and no escape hatches. Palomar checked it with two kernels.
- **The caveat:** all the number theory comes from one import, OpenAI's `jointRadicalBound` (openai/math@0a7d702b, vendored via max-otc/crx-erdos-208). Its statement reads as a Vojta/abc-type inequality on ℙ¹∖{0,1,∞} over number fields, and no human has reviewed it.
- **Vendored files:** all 646 match their checksum file. Three key files match upstream byte for byte, and the one patched file differs only as `PATCHES.md` describes.
- **Numerical check** (`brute/erdos943_r.c`): for n ≤ 10^8, the largest r(n) is 180.
- **Gaps:**
  - I could not see the conjectures.io artifact itself.
  - I did not rebuild the project.
  - The imported definitions need an outside check before anyone treats the problem as settled.
