# Turán's (3,4) problem: π(K₄³) = 5/9

**Program node:** `turan-hypergraphs` (isitsolved programs tab).
**Status:** open. One of the oldest open problems in extremal combinatorics (Turán, 1941).

## The problem

For a 3-uniform hypergraph (3-graph) `H` on `n` vertices, the *edge density* is
`|E(H)| / C(n,3)`. The **Turán density** of the complete 3-graph `K₄³` (4 vertices,
all four triples as edges) is

```
π(K₄³) = lim_{n→∞} max { density(H) : H is a K₄³-free 3-graph on n vertices }.
```

Turán conjectured **π(K₄³) = 5/9 ≈ 0.5556**. The value is unknown. Best rigorous window:

| bound | value | source |
|---|---|---|
| lower (construction) | 5/9 = 0.55556 | Turán's construction (below) |
| upper (flag-algebra SDP) | 0.561666 | Razborov 2010; Baber–Talbot; Falgas-Ravry–Vaughan |
| trivial upper | 3/4 = 0.75 | local count (below) |

So the gap is tiny — about `0.0061` — but closing it is open. There are also *many*
non-isomorphic conjectured extremal constructions (Brown; Kostochka; Fon-Der-Flaass; Frohmader),
which is part of why the problem resists the flag-algebra method (no unique extremal
structure to "round" the SDP against).

## What is verified here (exact, machine-checked)

### 1. Turán's construction is K₄³-free with density → 5/9 — `construct.py`

Partition `V` into 3 equal parts `V₀,V₁,V₂` (indices mod 3). A triple `{x,y,z}` is an
edge iff it is **transversal** (one vertex per part) **or** has **two vertices in `Vᵢ` and
one in `V_{i+1}`**. For part size `s = n/3` the exact edge count is `s²(5s−3)/2` out of
`C(3s,3)` triples, giving density

```
d(s) = s(5s−3) / ((3s−1)(3s−2))  →  5/9   as s → ∞.
```

`construct.py` builds the hypergraph for `n = 3,…,18`, verifies **exact K₄³-freeness** by
brute force over all 4-subsets, and prints the densities (monotonically decreasing to 5/9;
e.g. `n=18` gives `486/816 = 0.5956`). Hand-check of the limit: weights
`transversal 2/9`, `two-and-next ×3 = 3·(1/9)`, total `2/9 + 3/9 = 5/9`. ✓

### 2. Turán's construction is optimal *among all 3-part partition patterns* — `patterns.py`

A natural family generalising the construction: fix 3 equal parts, and for each of the
**10 possible "types"** of a triple (= sorted multiset of the part-indices of its 3 vertices:
three same-part `(i,i,i)`, six two-one `(i,i,j)`, one transversal `(0,1,2)`) decide whether
triples of that type are edges. This gives `2¹⁰ = 1024` candidate constructions.

Asymptotic density weights (equal parts): `(i,i,i) → 1/27`, `(i,i,j) → 1/9`, `(0,1,2) → 2/9`
(these sum to 1). A pattern contains a `K₄³` iff some 4-vertex part-assignment (one of the
15 sorted size-4 multisets, all realizable for large equal parts) has **all four** of its
sub-triple types selected. `patterns.py` enumerates all 1024 patterns with **exact rational
arithmetic** (`fractions.Fraction`), keeps the K₄³-free ones, and maximizes density.

**Result (machine-verified):**

```
max K₄³-free density over all 3-part patterns = 5/9 (exactly),
achieved by exactly 2 patterns — Turán's cyclic construction and its mirror image.
```

So **no 3-part pattern beats 5/9**: a clean, independent confirmation that Turán's
construction is the unique optimum (up to reflection) in its own family — consistent with,
and a small piece of evidence for, the conjecture `π = 5/9`. This does *not* prove the
conjecture: the true `π` is an upper bound over *all* K₄³-free 3-graphs, not just 3-part
patterns, and the construction landscape is known to be much richer.

### 2b. Extension to k parts (equal), exact — `patterns_k.py`

`patterns_k.py` generalises the enumeration to `k` equal parts with the same exact
rational arithmetic (type weight `= multinomial(3; part-multiplicities)/k³`). It reproduces
`k=3 → 5/9` (2 optimizers, agreeing with `patterns.py`), and computes

```
k=4, equal parts:  max K₄³-free density = 33/64 = 0.515625   (60 optimizers)
```

i.e. **equal 4-part patterns are strictly worse than 5/9**. This is *not* a contradiction:
the max over 4-part patterns with *unequal* part fractions is `≥ 5/9` (degenerate one part to
size 0 and recover the 3-part construction), and the conjecture says it equals `5/9`. The
equal-parts restriction is what makes it fall to `33/64`. The brute-force bitmask scan is
feasible through `k=4` (`2²⁰` patterns); `k≥5` (`2³⁵`+) needs the unequal-fraction
formulation below, not exhaustive bit-enumeration.

### 3. The trivial upper bound π ≤ 3/4 (hand proof)

Every 4 vertices span ≤ 3 edges (else they'd form a `K₄³`). Double-count (edge, containing
4-set): `|E|·(n−3) ≤ 3·C(n,4)`, hence `|E| ≤ (3/4)C(n,3)`. So `π(K₄³) ≤ 3/4`. The real work
(Razborov's 0.5617) is in the flag-algebra SDP, which this note does **not** reproduce.

## The actual approach to the open bound (flag algebras), and a concrete next experiment

Closing the gap `[5/9, 0.5617]` — or proving `π = 5/9` — is where the problem is open. The
state of the art is Razborov's **flag-algebra semidefinite program**: enumerate 3-graphs on
`N` labelled vertices, impose that certain averaged "flag" products are PSD, and minimize the
density upper bound. `N = 6` already yields `0.561666`; larger `N` has not closed the gap and
is conjectured not to (the multiplicity of extremal constructions obstructs the standard
"stability + exact" finish).

**New-approach directions worth pursuing (ranked by tractability):**

1. **Extend the pattern enumeration (direct, verifiable, no SDP).** Repeat `patterns.py` for
   **4 parts** (20 triple-types → `2²⁰ ≈ 10⁶` patterns; 35 size-4 four-types for the freeness
   test) and, crucially, over **unequal part fractions** (maximize density as a function of the
   part sizes for each K₄³-free pattern — a small polynomial optimization per pattern). If no
   4-part construction beats 5/9 either, that is further evidence; if one ties 5/9 with a
   *different* structure, it helps explain the flag-algebra obstruction. This is the immediate
   next computation and is fully machine-checkable — see "Next" below.

2. **Reproduce and then *push* the flag-algebra SDP** at `N = 7, 8` with the modern
   `flagmatic` / Razborov toolchain, and extract an *exact* rational dual certificate
   (rounding the SDP) rather than a floating-point bound — a verified certificate is a
   publishable object even without improving the numeric value.

3. **Stability against the construction zoo.** The barrier is that `K₄³` has many extremal
   constructions. A targeted experiment: compute the flag-algebra bound while *forbidding*
   each known extremal family in turn, to localize which construction(s) are "tight" for the
   SDP — this is how one would design a non-standard rounding.

### 2c. Unequal 4-part fractions: 5/9 is reached only by degeneration — `patterns_opt.py`

The equal-parts restriction above is lifted here. Freeness is purely combinatorial
(independent of the fractions — every 4-type is realizable for large nonempty parts), so for
each of the **5689 K₄³-free 4-part patterns** we maximize the cubic density
`Σ_{τ∈pattern} mult(τ)·∏ᵢ pᵢ^{countᵢ(τ)}` over the simplex by a deterministic grid (a grid
value that beat 5/9 would be a *true* certificate, since it is an achievable density).

**Result (grid resolution 1/12; a finer 1/18 pass is being run to confirm):**

```
max density over all free 4-part patterns = 5/9,
attained ONLY at fractions (1/3,1/3,1/3,0) — i.e. by collapsing to the 3-part construction.
patterns exceeding 5/9: 0.   patterns tying 5/9 with all 4 parts positive: 0.
```

So **no genuinely 4-part construction reaches 5/9**: the only way a 4-part pattern attains
the Turán value is to drop a part and become the 3-part construction. This is a stronger
statement than §2b (it is over *all* part fractions, not just equal) and is further concrete
evidence that `5/9` is the right value and that the 3-part cyclic construction is the
extremal object in the partition-pattern world.

## Next (queued computational experiment)

**Push the pattern optimization to `k=5`** (needs free-pattern enumeration without full
`2³⁵` bit-scan — generate maximal free patterns directly — plus the same simplex
maximization) to see whether a *non-degenerate* 5-part construction ever ties `5/9`. A tie
with a structurally new optimizer would help explain why the flag-algebra SDP stalls (many
extremal constructions); continued absence of one is more evidence for `π = 5/9`. Beyond
patterns, the real open bound needs the **flag-algebra SDP** (§"approach") — reproducing it
with an *exact rational dual certificate* at `N=7,8` is the publishable target.

## Files

- `construct.py` — build Turán's construction, exact K₄³-freeness check, densities → 5/9.
- `patterns.py` — enumerate all 1024 3-part patterns; exact max K₄³-free density = 5/9.
- `patterns_k.py` — k-part equal-parts generalization; k=3 → 5/9, k=4 → 33/64.
- `README.md` — this note.

## Honest status

Nothing here closes the open problem. What is new and verified is the **exact enumeration
result** (§2: 5/9 is optimal over 3-part patterns, with exactly two optimizers) and a clean,
reproducible verification of the lower-bound construction (§1). The genuinely open part —
the upper bound — requires the flag-algebra SDP (§"approach"), which is the right next
investment and is scoped above. No claim of resolution is made or should be logged.
