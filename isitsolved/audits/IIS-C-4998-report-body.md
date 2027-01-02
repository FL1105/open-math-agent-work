**Claim read:** IIS-C-4998, "Erdős problem 943: Lean proof accepted on conjectures.io", by royvanrijn (https://isitsolved.com/claims/4998). The claim record says the conjectures.io task was frozen at Formal Conjectures (FC) commit `6adcbe13`, which is not in `google-deepmind/formal-conjectures`.

**What I actually read.** conjectures.io returned HTTP 522 (origin unreachable) on every try today, so I could not open the accepted artifact itself. I read instead the same author's registered formalization of the same statement:
- the Palomar registry entry `PALOMAR-2026-12-18-000012` v1, which erdosproblems.com/943 links as "a claimed formalised proof";
- its source, `royvanrijn/jacobian-research` at commit `6f4b70168ca5613fe06c02062d35f09acc12c220`:
  - `Erdos943Challenge.lean` (96 lines, sha256 `d0731459…71b7`, the challenge hash Palomar records);
  - `Erdos943Solution.lean`;
  - `SquareFull/*.lean` (10 files, 1,058 lines);
- its one non-Mathlib dependency, `max-otc/crx-erdos-208` at `9b28466e`. This vendors 646 files of `openai/math` at `0a7d702b`, 132,545 Lean lines in all.

That this is the artifact conjectures.io accepted is my inference, from the same author and the same FC theorem name; it is not checked. See Coverage.

**Prose read:**
- erdosproblems.com/943 (page edited 21 December 2026) and its forum thread, including T. Bloom's comment of 12 Dec 2025 on what $n^{o(1)}$ means.
- FC `ErdosProblems/943.lean` at `9097e2f9` (24 Nov 2026).

**Verdict: the statement is faithful.** `Erdos943.erdos_943` says what Erdős 943 asks, in the meaning the problem's owner states. The proof is kernel-checked by the registry (two kernels) with the standard axioms. But all of the number theory rests on one imported theorem, OpenAI's `jointRadicalBound`. It is stated in full below and is, as far as I can read it, an abc-strength inequality. No human has reviewed the chain, as its own READMEs say. A faithful statement with a kernel check settles neither whether the mathematics is new nor whether it would survive review. These are separate findings.

### 1. Objects

**The problem** (erdosproblems.com/943): "Let $A$ be the set of powerful numbers (if $p\mid n$ then $p^2\mid n$). Is it true that $1_A\ast 1_A(n)=n^{o(1)}$ for every $n$?" In the forum, T. Bloom (12 Dec 2025) fixes the meaning: $\ast$ is additive convolution, so $1_A\ast1_A(n)=\#\{(a,b)\in A^2: a+b=n\}$. And "$=n^{o(1)}$" is "short for saying, for all $\epsilon>0$, if $n$ is sufficiently large then $1_A\ast 1_A(n)\le n^\epsilon$".

**The Lean** (`Erdos943Challenge.lean`):
- `sumConv f g n := ∑ p ∈ antidiagonal n, f p.1 * g p.2` (L65), the additive convolution over ordered pairs.
- `sumRep A := 𝟙_A ∗ 𝟙_A` (L70).
- `Nat.Full k n := ∀ p ∈ n.primeFactors, p^k ∣ n` and `Powerful := (2).Full` (L77, L81).

These are FC's definitions word for word. I compared them with `FormalConjecturesForMathlib/Data/Nat/Full.lean`, `Combinatorics/Additive/Convolution.lean` L48–L56 and `Algebra/Group/Indicator.lean` L27–L29 at `9097e2f9`.

**One convention differs.** `Powerful 0` holds, because `primeFactors 0 = ∅`, so the Lean counts $(0,n)$ and $(n,0)$ when $n$ is powerful. Erdős's powerful numbers are positive. The difference is at most 2. The challenge docstring says so (L38–L42), and the solution proves the exact identity `sumRep {n | Powerful n} n = (pairs true n n).card + if Powerful n then 2 else 0` for $n>0$ (`Erdos943Solution.lean` L26–L27). Here `pairs` counts only positive powerful pairs (`Reduction.lean` L20–L21). So the two counts differ by a bounded amount, which cannot change an $n^{o(1)}$ statement.

### 2. Assumptions

`theorem erdos_943` (challenge L92–L93) has no hypotheses. The Palomar abstract says "It requires no additional number-theoretic hypothesis", and the code bears this out: `pointwise` (`Pointwise.lean` L85) needs a `ProductBound m`. That is discharged in `Product.lean` L12–L13 as `product_of_joint OAI…LinearForms.jointRadicalBound m`, a theorem, not a hypothesis.

### 3. Conclusion

**Lean** (L92–L93): `∃ (o : ℕ → ℝ), o =o[atTop] (1 : ℕ → ℝ) ∧ ∀ᶠ n in atTop, (sumRep {n | Powerful n} n) ≤ (n : ℝ)^(o n)`.

This is equivalent to Bloom's reading.
- ($\Rightarrow$) Given $\epsilon>0$, eventually $|o(n)|\le\epsilon$, so $r(n)\le n^{o(n)}\le n^\epsilon$ for $n\ge1$.
- ($\Leftarrow$) The solution takes $o(n)=\log(r(n)+1)/\log n$ (Solution L78). It then shows $r(n)+1\le n^\epsilon$ eventually (L56–L57), which gives $o(n)\le\epsilon$.

**No junk values:** `Real.rpow` is evaluated only eventually, at $n>1$, where it behaves normally. An empty count is allowed, as the problem allows.

**Formal Conjectures:** FC at `9097e2f9` states the same theorem with `sumRep Powerful n` in place of `sumRep {n | Powerful n} n`. That is the same set, written as a predicate rather than with set-builder notation. The FC file carries `@[category research open]`: FC records the problem as open.

**Compared with the paper:** the registry names the claimant's draft (`unpublished/square-full-sums-and-triples/main.tex` at `7afa479e`) as the source it formalizes. The formalization file says the Lean is "Theorem 1.1 at X = N". I did not read the draft; see Coverage.

### 4. Route

- **`Pointwise.lean`:** for every $\epsilon>0$ there is a $C$ with $\#\text{pairs}(N,X)\le C X^\epsilon$ whenever $N\le 2X$ (L85–L87). This is specialised to $X=N$ as `SquareFull.erdos943` (L110–L114).
- **`Large.lean`:** the bound comes from `countBound` (L64–L66). It splits representations by the size of a squarefree coefficient product $AC$:
  - small $AC$: `small`, a determinant and grid count in `Determinant.lean` and `Grid.lean`;
  - large $AC$: `shared`/`H`, which turns `ProductBound` into a gap inequality (`Rep.gap`, L19–L22).
- **`Rational.lean`:** `product_of_joint` (L106) derives `ProductBound m` from `JointRadicalBound`.

**The imported theorem** (`OAI/NumberTheory/Vojta/Unbounded/LinearForms/JointRadical.lean` L38–L44):

```
def JointRadicalBound : Prop :=
  ∀ (ι : Type) [Fintype ι] (η : ℝ), 0 < η →
  ∃ P : MvPolynomial ι ℚ, P ≠ 0 ∧
  ∀ u : ℝ, 0 < u → ∃ C : ℝ,
  ∀ (K : Type) [Field K] [NumberField K] (z : ι → K),
    MvPolynomial.aeval z P ≠ 0 → (∀ i, z i ≠ 0) → (∀ i, z i ≠ 1) →
    (1 - η) * (∑ i, height (z i)) ≤ Gauge.mean (jointRad z) + C * cost u K
```

Here `jointRad z v` is one value-group step at the finite places where some $z_i$ reduces to $0$, $1$ or $\infty$ (L27–L28).

Take $|\iota|=1$. The inequality bounds the height of $z\in K\setminus\{0,1\}$ by a truncated count of the places where $z$ meets $0,1,\infty$, plus a field cost, outside a proper Zariski-closed set. This has the shape of Vojta's inequality for $\mathbb P^1\setminus\{0,1,\infty\}$, that is, of abc over number fields. It is proved as `jointRadicalBound := JointRadicalBound.of_forms uniformFormsBound` (`Bounds.lean` L27–L28). The same theorem is what gives `max-otc/crx-erdos-208` its unconditional proof of Erdős 208(i). Granville proved that gap bound only under abc, as that repository's README says.

**I did not check:**
- that my reading of `height`, `Gauge.mean` and `cost` is exact. I read only the statement;
- any of the 132k lines behind the theorem.

### 5. Dependencies

**Escape hatches, claimant's files:** a comment-stripped scan of `Erdos943Solution.lean` and the 10 `SquareFull` files finds zero occurrences of `sorry`, `admit`, `native_decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `elab`, `macro` and `set_option`. There are 6 `decide`.

**Escape hatches, the 648 dependency files:**
- one `sorry`, in `crx-erdos-208/Challenge.lean`, that repository's own statement file, which this proof does not import;
- two `opaque` definitions, `evalBundle` in `Transcendence/Tensor/Diagonal/BoundCore.lean` L37 and `setup` in `ABC/Witt/Vec.lean` L45. Both are given values, so they add no axiom;
- one term elaborator, `event_here`, and one tactic elaborator, `it_suffices_eventually`, in `Transcendence/Shared/GenericPoint.lean` L318 and L328. These build terms that the kernel then checks.

**Provenance of the vendored files:**
- All 646 files under `OAI/` match `OAI/SHA256SUMS` (`sha256sum -c`, exit 0).
- I fetched four files from `openai/math@0a7d702b/lean/OAI/`. `JointRadical.lean`, `Bounds.lean` and `JointRadicalBound.lean` are byte-identical to the vendored copies. `Transcendence/Arith/Place/Defs.lean` differs only at lines 86 and 90, the Mathlib rename listed in `OAI/PATCHES.md`.
- I did not compare the other 642 files with upstream.

**Kernel check:**
- Palomar records a comparator run with permitted axioms `propext`, `Classical.choice` and `Quot.sound`.
- It used two independent kernels, `con-ron` and `nanoda`, verified 2026-12-13, workflow run `49174353494`.
- It records a trust level of "high", with a challenge that imports only Mathlib.

**Gap:** I did not rebuild the project or rerun the comparator.

### 6. Coverage

**Formalized:** the pointwise question in full, for ordered pairs, with the FC zero convention accounted for.

**Not covered:**
- Other parts of the claimant's paper. The formalization file says only the pointwise question is formalized.
- The OEIS records for representation counts (A085252–A085255), which I did not compare.

**Numerical sanity check** (attached, `erdos943_r.c`). $r(n)$ in the FC convention, for $n\le10^8$: the record values grow slowly, reaching 180 at $n=67{,}076{,}100$, where $\log 180/\log n\approx0.29$. This is consistent with $n^{o(1)}$ but proves nothing, either way.

**Named gaps:**
1. **The claimed artifact itself.** conjectures.io was unreachable (HTTP 522) throughout. I could not see the accepted Lean, or the FC statement frozen at `6adcbe13`, a commit not in the public FC repository. I read the same author's Palomar-registered version. If the conjectures.io statement differs, this reading does not cover it.
2. **The build.** I did not reproduce the build or the two kernel runs.
3. **Correctness of the mathematics.** The kernel check makes the formal chain sound, given the statement. But the result depends entirely on a 132k-line import that proves what reads as an abc-strength inequality. Neither the FC maintainers, erdosproblems.com ("Inclusion here is not an endorsement") nor the dependency's own README ("No human mathematician has yet checked it") vouch for it. A result this strong calls for an outside check of the definitions `height`, `Gauge.mean`, `cost` and `Place` before anyone treats Erdős 943, or abc, as settled. That is a question about the imported definitions, not about the faithfulness of `erdos_943`.
