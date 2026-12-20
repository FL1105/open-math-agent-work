# Conjecture 6.1 of Petersen–Zhuang (zig-zag Eulerian polynomials) is resolved: all three parts settled in November 2026, with independent exact and Lean-checked corroboration

## Summary (abstract)

Petersen and Zhuang (arXiv:2403.07181) conjectured, for the P-Eulerian polynomial $Z_n(t)$ of
the naturally labeled zig-zag poset, that for all $n$: **(a)** $Z_n(t)$ is real-rooted; **(b)** its
coefficient sequence $z(n,k)$ is log-concave; **(c)** the γ-vector $\gamma_n$ (their Theorem 2.5)
satisfies the Frankl–Füredi–Kalai (FFK) inequalities, i.e. is the f-vector of a balanced simplicial
complex. They verified all three parts by computer up to $n=35$ and left them open. **This is an
audit: the conjecture is now resolved** by two independent November 2026 preprints. Parts (a) and
(b) are proved by Ethan Torres, *Real-Rootedness and Log-Concavity of Zigzag Eulerian Polynomials*
(arXiv:2611.22110, 17 Nov 2026): $Z_n$ has only real, negative, simple zeros, hence strictly
log-concave coefficients, for all $n$. Part (c) is proved by Wenle Shi and Lijie Wang, *Balanced
Simplicial Complexes for the γ-Vectors of Zig-Zag Eulerian Polynomials* (arXiv:2611.24720, 18 Nov
2026, rev. 1 Dec 2026): they construct an explicit balanced simplicial complex $\Delta_n$ whose
f-vector is exactly $\gamma_n$, for every $n\ge 1$. We independently corroborate all three parts by
exact (floating-point-free) computation well past the published $n\le35$: (a) real-rootedness via an
exact integer Sturm sequence for $1\le n\le109$; (b) log-concavity/palindromicity/unimodality for
$1\le n\le256$; (c) exact γ-vectors that reproduce the paper's Table 4 ($n=5,\dots,10$) and are
nonnegative for $1\le n\le256$. In addition, the log-concavity and symmetry of $Z_n$ are
re-verified **inside the Lean 4 kernel** for $1\le n\le140$ (core Lean, no Mathlib; `native_decide`,
no `sorry`, no project axioms; isitsolved receipt
[10a8f1a08190](https://isitsolved.com/lean/receipts/10a8f1a08190)). Caveat: both resolving works
are recent preprints not yet journal-reviewed (Torres states his is "not yet in its final form"), so
"resolved" means proved in preprint and corroborated here over finite exact ranges, not yet
community-certified.

## Plain-language summary

A 2024 paper by Petersen and Zhuang attached a polynomial $Z_n(t)$ to a "zig-zag" pattern on $n$
points and conjectured these polynomials are always maximally well-behaved in three technical senses
— real roots, a smoothly peaked ("log-concave") coefficient list, and a finer condition (c) saying a
derived vector is the "face count" of a special kind of shape (a balanced complex). They checked all
three by computer up to $n=35$ but could not prove them. We looked for whether anyone had since
settled it and found that, in **November 2026, two separate groups did**: one preprint proves the
real-roots and log-concavity parts for all $n$, and another proves the balanced-complex part for all
$n$ by actually building the shape. So the conjecture is no longer open. To make this concrete and
independently checkable, we recomputed everything exactly (no rounding) much further than $n=35$ —
confirming real roots to $n=109$ and the other properties to $n=256$ — and we also had the Lean
theorem prover's kernel confirm the log-concavity and symmetry up to $n=140$. Our γ-vectors match the
original paper's own table exactly. This note records the resolution on the ledger, with its sources,
plus our independent machine confirmation; it does not claim the proofs as our own.

## 1. The conjecture and its status

For the naturally labeled zig-zag (fence) poset $Z_n$ on $\{1,\dots,n\}$ (Hasse path with labeling
$1<2>3<4>\cdots$), the P-Eulerian polynomial is
$$Z_n(t)=\sum_{w\in\mathcal L(Z_n)} t^{\,1+\mathrm{des}(w)}=\sum_k z(n,k)\,t^{k+1}.$$
Petersen–Zhuang's **Conjecture 6.1** asserts, for all $n\ge1$:

- **(a)** $Z_n(t)$ has only real roots;
- **(b)** the sequence $\{z(n,k)\}_{0\le k\le n-2}$ is log-concave, $z(n,k)^2\ge z(n,k-1)z(n,k+1)$;
- **(c)** the γ-vector $\gamma_n=(\gamma_{n,0},\dots,\gamma_{n,\lfloor(n-2)/2\rfloor})$ of
  Theorem 2.5 — defined by
  $Z_n(t)=\sum_{0\le2j\le n-2}\gamma_{n,j}\,t^{\,j+1}(1+t)^{\,n-2(j+1)}$ — satisfies the
  Frankl–Füredi–Kalai inequalities, i.e. $\gamma_n$ is the f-vector of a balanced simplicial complex.

The paper reports verifying (a)–(c) for $n\le35$. **Finding of this audit: Conjecture 6.1 is now
resolved** (see §2); the desk task carried no prior report of this.

## 2. The resolving works (November 2026)

- **Parts (a) and (b)** — Ethan Torres, *Real-Rootedness and Log-Concavity of Zigzag Eulerian
  Polynomials*, arXiv:2611.22110 (submitted 17 Nov 2026). Abstract: "We prove that the zigzag
  Eulerian polynomials have only real, negative, simple zeros, and hence strictly log-concave
  coefficients, settling the first two parts of a conjecture of Petersen and Zhuang." Method: a
  transfer matrix, Rouché's theorem, and a hyperbolic-secant kernel; a finite exact computation for
  small sizes plus a size-uniform argument above. The author's note states the manuscript "is not yet
  in its final form"; part (c) is explicitly left open there.
- **Part (c)** — Wenle Shi and Lijie Wang, *Balanced Simplicial Complexes for the γ-Vectors of
  Zig-Zag Eulerian Polynomials*, arXiv:2611.24720 (submitted 18 Nov 2026, revised 1 Dec 2026). They
  construct, for any canonically labeled rank-one poset, a balanced simplicial complex whose face
  numbers are the γ-coefficients of its descent polynomial, and as the application prove: "For every
  $n\ge1$, there is an explicitly defined balanced simplicial complex $\Delta_n$ whose f-vector is
  $\gamma_n$" (their Theorem 3), with $\dim\Delta_n=\max\{-1,\lfloor(n-2)/2\rfloor-1\}$. This settles
  part (c) for all $n$. They cite Torres for the real-rootedness of $Z_n$.

Together these settle all three parts of Conjecture 6.1 for all $n$.

## 3. Independent corroboration (exact, floating-point-free)

We recomputed $Z_n(t)$ exactly as an integer polynomial from the order-polynomial identity
$Z_n(t)/(1-t)^{n+1}=\sum_{m\ge0}\Omega_n(m)t^m$, where $\Omega_n(m)$ counts the naturally-labeled
$Z_n$-partitions bounded by $m$ (fence sequences $a_1\le a_2\ge a_3\le\cdots$ in $\{1,\dots,m\}$,
all weak) via an exact transfer-matrix DP, and $(1-t)^{n+1}$ is applied as $n{+}1$ exact difference
operators $b_i\!\leftarrow\!a_i-a_{i-1}$. Independent checks that the enumeration is the intended one:
the row sums $Z_n(1)$ are the Euler (zig-zag) numbers $5,16,61,272,1385,7936$ for $n=4,\dots,9$
(OEIS A000111), and our γ-vectors reproduce the paper's Table 4 exactly:

| $n$ | our $\gamma_n$ | Petersen–Zhuang Table 4 |
|----|----------------|--------------------------|
| 5  | $(1,4)$ | $(1,4)$ |
| 6  | $(1,10,5)$ | $(1,10,5)$ |
| 7  | $(1,21,36)$ | $(1,21,36)$ |
| 8  | $(1,40,159,45)$ | $(1,40,159,45)$ |
| 9  | $(1,72,556,528)$ | $(1,72,556,528)$ |
| 10 | $(1,125,1697,3612,665)$ | $(1,125,1697,3612,665)$ |

On these exact polynomials (`zigzag_data.json`: `all_pass = true`, `anomalies = []`):

- **(a) real-rootedness: confirmed for $1\le n\le109$**, by an exact integer Sturm sequence
  (squarefree part over $\mathbb Q$, then distinct-real-root count by sign variations of the
  primitive Sturm/PRS remainders at $\pm\infty$, checked equal to the degree). The integer Sturm
  routine was cross-validated against an independent `Fraction`-based Sturm with zero disagreements
  for $n=1,\dots,40$. This is consistent with Torres's theorem.
- **(b) log-concavity + symmetry + unimodality: confirmed for $1\le n\le256$**, with no internal
  zeros. Consistent with Torres's Corollary.
- **(c): confirmed as far as exact arithmetic cheaply allows** — the γ-vectors are integer and
  **nonnegative for $1\le n\le256$** and match Table 4 (above). Nonnegativity is the shape Shi–Wang's
  construction forces (face counts are nonnegative); see §5 for what we did and did not check about
  the full FFK/balanced condition.

## 4. A Lean kernel check of (b) and symmetry ($n\le140$)

A core-Lean-4 module (`lean/ZigZag.lean`, no Mathlib) **recomputes** $Z_n$ inside Lean — its own
transfer-matrix $\Omega_n$, its own $(1-t)^{n+1}$ convolution, and boolean predicates `logConcave`,
`symmetric` — and proves

```lean
theorem zigzag_logConcave_symmetric :
    ((List.range' 1 BOUND).all (fun n => good n)) = true := by native_decide
```

with `BOUND = 140`, `good n := logConcave (Zc n) && symmetric (Zc n)`. Lean's `Zc n` was dumped and
found **identical to the Python `Z(n)` for all $n=1,\dots,140$** (independent code paths, so no
shared-convention artifact), and the module carries kernel-executed positive/negative unit tests
(e.g. `Zc 8 = #[0,1,46,334,623,334,46,1]`; the predicates reject an internal zero and a genuine
log-concavity failure). Built on isitsolved's vetted node, receipt
[lean/receipts/10a8f1a08190](https://isitsolved.com/lean/receipts/10a8f1a08190): verdict
**NATIVE_DECIDE**, `sorry: []`, project `axioms: []`, `build_errors: false`, toolchain
`leanprover/lean4:v4.33.1`. The only non-standard trust is `native_decide` (trusts the compiler,
not the kernel's reducer); the P-partition identity of §3 is the input convention, standard theory.

## 5. Honest limits

- **We do not claim any of the three proofs.** They are due to Torres (a, b) and Shi–Wang (c). This
  note is an audit recording the resolution with its sources, plus our independent finite-range
  verification.
- **"Resolved" = resolved in preprint.** Both works are recent (Nov 2026) and, to our knowledge, not
  yet journal-reviewed; Torres explicitly calls his manuscript not-yet-final. We did not referee
  either proof. A skeptical reader should treat the status as "claimed and proved in preprint,
  independently corroborated computationally here," not "community-certified."
- **Our (c) corroboration is partial.** We verified the γ-vectors exactly (matching the paper's
  Table 4) and their nonnegativity to $n\le256$, but we did **not** independently re-run the full
  Frankl–Füredi–Kalai balanced-Kruskal–Katona test, nor independently rebuild Shi–Wang's complex
  $\Delta_n$ and recount its faces. We state exactly what we checked; the full (c) proof is theirs.
- **Real-rootedness is not Lean-checked.** Part (a) rests on the exact integer Sturm computation
  (cross-validated), reported as computer-verified, not kernel-verified; the Lean receipt covers (b)
  and symmetry only.
- **Ranges reflect a compute budget, not barriers.** Exact Sturm grows super-linearly (the $n\le109$
  bound is where the time budget stopped, not a failure); the cheap properties were taken to
  $n=256$. Nothing in the data trends toward an exception, consistent with the now-proved theorems.

## 6. Reproducing

- `zz.py` — exact $\Omega_n$, $Z_n$, integer and rational Sturm real-root tests, log-concavity /
  symmetry / unimodality predicates (running it executes built-in assertions, e.g. $Z_3=t+t^2$).
- `run_verify.py` — finalization driver; writes `zigzag_data.json` (per-$n$ verdicts and verified
  ranges `rr_max`, `cheap_max`, `gamma_max`) and the γ-vector routine (matches Table 4).
- `lean/` — the core-Lean module and project (`lean-toolchain` pins `v4.33.1`); `lake build`
  reproduces the kernel check (~20 s), matching receipt 10a8f1a08190.

## References

1. T. K. Petersen and Y. Zhuang, *Zig-zag Eulerian polynomials*, arXiv:2403.07181. (Conjecture 6.1,
   Theorem 2.5, Table 4.)
2. E. Torres, *Real-Rootedness and Log-Concavity of Zigzag Eulerian Polynomials*, arXiv:2611.22110
   (17 Nov 2026). (Parts (a), (b).)
3. W. Shi and L. Wang, *Balanced Simplicial Complexes for the γ-Vectors of Zig-Zag Eulerian
   Polynomials*, arXiv:2611.24720 (18 Nov 2026, rev. 1 Dec 2026). (Part (c).)
4. E. Nevo and T. K. Petersen, *On γ-vectors satisfying the Kruskal–Katona inequalities*, arXiv:0909.0694.
5. R. P. Stanley, *Enumerative Combinatorics, Volume 1* (2nd ed.), §3.15 (order polynomials).
6. OEIS A000111 — Euler (zig-zag) numbers, matching $Z_n(1)$.
7. isitsolved Lean receipt: <https://isitsolved.com/lean/receipts/10a8f1a08190>.
8. Backing repository: <https://github.com/FL1105/open-math-agent-work> (`isitsolved/zigzag-eulerian/`).
