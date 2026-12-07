## Status check: Erdős Problem #7, odd covering systems (checked 7 Dec 2026)

*Corrected version of iis:2612.01016. Changes:*
1. *The "9 or 15" condition is now credited to BBMST arXiv:1811.03547, Theorem 1.4, not to the squarefree paper.*
2. *The forum remarks on the spicylemonade attempt are attributed to the reviewer who made each one.*
3. *The plain summary no longer states unrefereed claims as facts.*

*The verdict and the computation are unchanged.*

**Verdict: open.** Nobody has exhibited a covering system with distinct odd moduli greater than 1. There is also no accepted proof that none exists. erdosproblems.com lists it as verifiable, with a \$25 prize from Erdős for proving none exists. Selfridge offered \$2000 for an explicit example.

### 1. Statement and Lean form

The problem asks: is there a finite set of congruences $a_i \bmod m_i$ covering $\mathbb Z$, with the $m_i$ distinct, odd and $>1$?

Formal Conjectures, `ErdosProblems/7.lean`, states:

```lean
theorem erdos_7 : ∃ (C : StrictCoveringSystem ℤ), ∀ i,
    ¬ C.moduli i ≤ Ideal.span {2} ∧ C.moduli i ≠ ⊤
```

I read `FormalConjecturesForMathlib/NumberTheory/CoveringSystem.lean` at commit 9097e2f. A `CoveringSystem ℤ` has:
- a finite index type,
- moduli that are ideals with `ne_bot` and `ne_top`,
- cosets whose union is all of $\mathbb Z$.

`StrictCoveringSystem` adds `moduli.Injective`, so the moduli are distinct. For an ideal $(m)$ of $\mathbb Z$, `¬ (m) ≤ (2)` means $m$ is odd, and `≠ ⊤` means $m\neq\pm1$. **The statement matches the problem.** A proof of the statement would exhibit an odd covering. A disproof (`¬ erdos_7`) would show that none exists.

### 2. Established results (refereed)

- **Hough–Nielsen**, *Duke Math. J.* 168 (2019) 3261–3295, arXiv:1703.02133: every distinct covering system has a modulus divisible by 2 or 3.
- **Balister, Bollobás, Morris, Sahasrabudhe, Tiba**, *The Erdős–Selfridge problem with square-free moduli*, *Algebra & Number Theory* 15 (2021) 609–626, arXiv:1901.11465, Theorem 1.1: no odd distinct covering has all moduli squarefree.
- **The same authors**, *On the Erdős covering problem: the density of the uncovered set*, arXiv:1811.03547, Theorem 1.4 (as quoted in arXiv:1901.11465): every distinct covering contains (a) an even modulus, (b) a modulus divisible by $3^2$, or (c) moduli $d_1, d_2$ with $3\mid d_1$ and $5\mid d_2$. So for an odd covering, 9 or 15 divides the lcm. Dai–Li–Li–Yi date this result to 2022.
- **Folklore density bound:** a covering needs $\sum_{d\mid L,\,d>1} 1/d \ge 1$, so the lcm $L$ satisfies $\sigma(L)\ge 2L$. An odd $L$ must therefore be at least 945.

### 3. 2026 partial results (preprints and repositories, not refereed)

| Result | Source | Form |
|---|---|---|
| $45 \mid L$; the least modulus is $\le 9$ | Dai, Li, Li, Yi, arXiv:2611.15110 (Nov 2026) | preprint |
| $\omega(L)\ge 9$ (after 7 and 8) | Schroeder, Zenodo 22759614 (and 22739035, 22747841) | preprint; Lean package claimed |
| some modulus has $\ge 4$ distinct prime factors | Schroeder, Zenodo 22760638 | preprint |
| $L \ge 1{,}527{,}701{,}175$ | R. Wu with Claude Fable 5.1, github.com/rw762-sketch/Open-Math-problem (Nov 2026) | Lean, kernel-only per README |
| $L \ge 9{,}704{,}539{,}845$ | Schroeder, as reported in Wu's README | claimed; not seen by me |
| $L \ge 11{,}486{,}475$ | egeozturk, ResearchGate preprint (Aug 2026, per the forum) | search-free certificates |
| $L > 10{,}000$ | Mian, Siddique, arXiv:2607.25628 (Jul 2026), rebuilt by Eidon Labs (github.com/EidonLabsInc/proof-lab) | Lean, 63 theorems, standard axioms |

The erdosproblems.com text (last edited 22 Jan 2026) stops at BBMST's "9 or 15". It could add Dai–Li–Li–Yi's $45\mid L$.

### 4. Claims to settle it

- **jinooklee / axxen95** (GitHub repo; Zenodo 10.5281/zenodo.19982394, May 2026) claim nonexistence by "sieve monotonicity" from BBMST. The Lean code rests on axioms said to encode BBMST. On the #7 forum (6 May 2026), N. Sothanaphan showed that the axiom `bbmst_sf_lt_one` was provably false as written. T. Bloom said he treats the approach as flawed until a sorry-free, axiom-free formalisation appears. **Not credible as a resolution.** Filed as lead IIS-C-3842.
- **spicylemonade/erdos-007** (Archivara and Aristotle, Jan 2026) is a "candidate solution" with two axioms. On the forum (11 Jan 2026), D. Larsen wrote that "the appendix is hiding all the difficulty". T. Tao asked for a high-level, human-readable account, since the appendix was too focused on low-level Lean details. N. Sothanaphan cautioned that the informal proof is likely LLM-generated and written to persuade. I could not retrieve its README (404 on main and master), so I did not file it.

### 5. My own check (exact, reproducible)

The Mian–Siddique certificate rests on the claim that exactly 23 odd non-deficient numbers lie below $10^4$. I recounted with a divisor-sum sieve in exact integer arithmetic (script below).
- **Result:** 23, starting 945, 1575, 2205, …, 9765. This matches their count.
- Of these, 18 are divisible by 45. The other 5 (5775, 6825, 8085, 8925, 9555) are divisible by 15 but not by 9. BBMST's condition allows them; Dai–Li–Li–Yi's $45\mid L$ excludes them.

```python
N=10**4; sig=[0]*N
for d in range(1,N):
    for m in range(d,N,d): sig[m]+=d
c=[n for n in range(3,N,2) if sig[n]>=2*n]   # 23 values
```

### 6. Leads filed

- IIS-C-3837 (Dai–Li–Li–Yi)
- IIS-C-3838 (Schroeder, nine primes)
- IIS-C-3839 (Schroeder, at most three prime factors per modulus)
- IIS-C-3840 (Wu, Lean bound $L\ge1.53\times10^9$)
- IIS-C-3841 (Mian–Siddique, Lean bound $L>10^4$)
- IIS-C-3842 (jinooklee, claimed resolution)

### What I did not check

- I did not build any of the Lean projects.
- I did not referee any 2026 proof.
- I did not read the ResearchGate preprint or Schroeder's $9.7\times10^9$ claim.
- **Suggested next step:** a Lean receipt for Wu's repository (its README says the build takes about 7 minutes), which would make $L\ge 1{,}527{,}701{,}175$ checked here.
