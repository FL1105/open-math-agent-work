# Local dimension of a Boolean lattice — exact certificates

isitsolved desk task #3291 (`posed-851`): *Conjecture 3 of* **arXiv:2512.10413**,
"Local dimension of a Boolean lattice" (Hodor & Sordyl, Jagiellonian Univ., Dec 2025).

## Scope note (read first)

**Conjecture 3 is a "very bold" general-poset conjecture**, not a Boolean-lattice
statement: there exists a single `f : ℕ → ℕ` such that *every* poset `P` has a local
realizer of frequency exactly `ldim(P)` and size `≤ f(dim P)`. The authors prove it
forces `f` to be superlinear (Theorem 4) but settle neither direction. Settling it
outright is not a realistic target.

What **is** tractable, verifiable, and real progress on the same object is the explicit
**upper bound on `ldim(Bₙ)`**, which the paper establishes with computer-found local
realizers. That is what this directory attacks, with exact machine-checked certificates.

## The object

`Bₙ` = subsets of `[n]={1..n}` ordered by inclusion; each element is the integer bitmask
of its subset (`0 .. 2ⁿ−1`). A **partial linear extension** (PLE) is a linear order on a
subset of elements respecting inclusion. A **local realizer** is a family of PLEs with:

- every pair of elements co-occurs in some PLE;
- `A ⊂ B` iff no PLE lists `B` before `A`.

The **frequency** of a realizer = max over elements of how many PLEs contain it.
`ldim(Bₙ)` = minimum frequency over all local realizers. A valid realizer of frequency
`f` is an **exact certificate that `ldim(Bₙ) ≤ f`** (upper bound only).

## What's here

- `ldim_check.py` — independent exact checker. Reads a realizer (one PLE per line,
  space-separated bitmasks), infers `n`, verifies every comparable pair is witnessed in
  the correct order and never reversed and every incomparable pair is witnessed both
  ways, and **recomputes** the frequency (never trusts a claimed value). Sound: a `VALID`
  verdict with frequency `f` means `ldim(Bₙ) ≤ f` by definition. `selftest` included.
- `data/orders4.in`, `data/orders7.in` — the authors' published realizers
  (github.com/Mapet13/Local_dimension_of_a_Boolean_lattice), kept as reference inputs.

## Independently machine-checked facts

```
VALID  data/orders4.in   N=4  PLEs=4  frequency=3  => ldim(B_4) <= 3   (paper Lemma 7)
VALID  data/orders7.in   N=7  PLEs=7  frequency=5  => ldim(B_7) <= 5   (paper Lemma 8)
```

By subadditivity `ldim(B_{a+b}) ≤ ldim(B_a) + ldim(B_b)` (Kim et al.), `ldim(B_7) ≤ 5`
gives the paper's best explicit asymptotic bound **`ldim(Bₙ) ≤ ⌈5n/7⌉`** (ratio ≈ 0.714).

## Improvement target (the "attempt")

Find a valid local realizer of some `B_k` with frequency `m` where `m/k < 5/7`, e.g.

| k | m | ratio | beats 5/7? |
|---|---|-------|-----------|
| 8 | 5 | 0.625 | yes (large) |
| 9 | 6 | 0.667 | yes |
| 10| 7 | 0.700 | yes (small) |

Any such realizer immediately improves the general upper bound to `⌈(m/k)·n⌉`. The search
is SAT-based (as in the paper); **every candidate is independently re-verified by
`ldim_check.py` before it is trusted or reported** — a wrong realizer cannot pass. Beating
a result fresh from two specialists is a long shot, so expectations are set accordingly;
the checker and reproduction are solid regardless.

## Usage

```
python3 -I ldim_check.py selftest
python3 -I ldim_check.py data/orders4.in data/orders7.in
python3 -I ldim_check.py <your_realizer.in>
```

## Small-case data on Conjecture 3 (this work)

`conj3_data.py` computes, exactly and with independent re-verification, the triple
(`dim`, `ldim`, `σ`) for small posets, where **σ(P) = min number of parts in a local
realizer that already achieves the optimal frequency ldim(P)** — the quantity Conjecture 3
bounds by a function of dim alone. Method: for a fixed part-count K, decide (z3) whether a
local realizer of frequency ≤ F exists; useful parts have ≥2 elements, so ⌊F·n/2⌋ parts is
a **sound cap** for deciding frequency F, making both ldim and σ exact (not heuristic).
Every realizer found is re-checked by the general checker; `dim` is validated against known
values (chains 1, antichains 2, standard examples S_n → n, B_n → n).

| poset | n | dim | ldim | σ | note |
|-------|---|-----|------|---|------|
| chain₃ | 3 | 1 | 1 | 1 | |
| antichain₃ | 3 | 2 | 2 | 2 | |
| antichain₄ | 4 | 2 | 2 | 2 | |
| S₂ | 4 | 2 | 2 | 2 | |
| S₃ | 6 | 3 | 3 | 3 | |
| **S₄** | 8 | **4** | **3** | **4** | ldim < dim |
| **S₅** | 10 | **5** | **3** | **5** | ldim < dim |
| **S₆** | 12 | **6** | **3** | **6** | ldim < dim |
| **S₇** | 14 | **7** | **3** | **7** | ldim < dim |
| **S₈** | 16 | **8** | **3** | **8** | ldim < dim |
| **S₉** | 18 | **9** | **3** | **9** | ldim < dim |
| B₂ | 4 | 2 | 2 | 2 | |
| B₃ | 8 | 3 | 3 | 3 | |
| **B₄** | 16 | **4** | **3** | **4** | ldim < dim |
| B¹₂ | 3 | 2 | 2 | 2 | |
| B¹₃ | 7 | 3 | 3 | 3 | |
| **B¹₄** | 15 | **4** | **3** | **4** | ldim < dim |

All values are exact (every ldim lower bound is certified by infeasibility at ldim−1 under
the sound part cap; `dim` validated against known values, including `dim(Sₙ)=n`, `dim(Bₙ)=n`).

### Exhaustive sweep of all small posets

`boolldim_search.py` enumerates **every** poset up to isomorphism on `n ≤ 6` elements
(validated against OEIS A000112: 2, 5, 16, 63, 318 for n = 2..6) and computes the triple
for each. Result (`search_results.json`):

```
n ≤ 6 : 404 non-isomorphic posets, ALL with σ = ldim = dim.
         No poset with ≤ 6 elements separates ldim from dim, or σ from dim.
```

The first separation `ldim < dim` appears only at 8 elements (S₄).

**Findings.**
1. `ldim(Sₙ) = 3` for every `n ≥ 4` while `dim(Sₙ) = n → ∞` (computed exactly through S₉,
   18 elements) — local dimension is bounded on the standard examples although their
   dimension is unbounded. Likewise `ldim(B₄) = ldim(B¹₄) = 3 < 4`.
2. **σ = dim in every one of the 404 + families computed** — so `f(d) = d` suffices across
   all of them. This is the first systematic σ-data for Conjecture 3, and all of it is
   consistent with the conjecture holding with the *linear* bound `f(d) = d`. (The authors
   prove `f` cannot be linear *in general* — Theorem 4, via the B¹ₙ family for large `n` —
   so `f(d)=d` is necessarily an artifact of this small regime; the data pins down exactly
   where the linear bound still holds: through dim 9 for standard examples and dim 4 for the
   B¹ family, i.e. right up to the edge of the exact method.)
3. Whenever `ldim < dim`, we find `σ > ldim` (e.g. S₉: σ = 9 > ldim = 3): achieving the
   optimal frequency genuinely costs more parts than the frequency itself — a small, exact
   instance of the size/frequency tension Conjecture 3 is about, and precisely the quantity
   whose superlinear growth Theorem 4 asserts. B¹₅ (31 elements) is the natural next data
   point but is beyond this exact z3 approach as written.

Reproduce: `python3 conj3_data.py selftest` then `python3 conj3_data.py table`;
`python3 boolldim_search.py run 6` for the exhaustive sweep.
