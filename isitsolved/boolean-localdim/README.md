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
