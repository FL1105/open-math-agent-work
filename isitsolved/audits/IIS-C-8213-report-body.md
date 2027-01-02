**Claim read:** IIS-C-8213, "Heilbronn triangle: η ≥ 1.47058·10^-2, Lean Verified on Big O Speedrun" (https://isitsolved.com/claims/8213).

**Lean read:** `skudo492/heilbronn-prime-squares` at commit `ad189a98c1881ccce36c176ebe888ab6956005af`, the commit the board names. It pins Lean v4.34.1 and Mathlib `d13f23b`.
- Entry point: `Submission.lean`, theorem `Race.bound`.
- Statement: `Submission/HeilbronnStatement.lean`.
- Proof: 63 modules under `Submission/`, about 32,000 lines.

**Trusted statement:** `challenges/heilbronn-triangle/VerifierStatement.lean` in `bigospeedrun/verifier`, at commit `63a3fdab`.

**Prose read:**
- **The problem's definition:** the OpenAI preprint named as the board's baseline source, *A power improvement in the Heilbronn triangle lower bound*, `sections/01-introduction.tex` at `openai/math@1581d4cb`. I cite its lines as intro L*n*.
- **The claimant's own notes:** `PROOF.md` and `README.md` at the same commit as the Lean.
- **The board:** https://bigospeedrun.com/other/heilbronn-triangle.

**Verdict: faithful, with named gaps.** The theorem's statement is the verifier's trusted statement byte for byte, and that statement says what the board and the preprint mean by $\Delta(n)\ge c\,n^{-2+\eta}$. The Lean proves the claimed bound with no hypotheses, where the board says entries usually assume estimates.

### 1. Objects

**Triangle area.**
- Preprint (intro L3–L5): $\operatorname{Area}(pqr)=\tfrac12|\det(q-p,r-p)|$.
- Lean (`HeilbronnStatement.lean` L12–L13): `triangleArea p q r := abs ((q.1 - p.1) * (r.2 - p.2) - (q.2 - p.2) * (r.1 - p.1)) / 2`.

This is the same determinant.

**Region.**
- Preprint: $P\subset[0,1]^2$ (intro L7).
- Lean: `pointInUnitSquare p := 0 ≤ p.1 ∧ p.1 ≤ 1 ∧ 0 ≤ p.2 ∧ p.2 ≤ 1` (L15–L16).

Both are the closed unit square.

**Point sets and triples.**
- Preprint: the minimum is "over all unordered triples of distinct points" (intro L13), and $|P|=n$.
- Lean: `P : Finset Point` with `P.card = n` (L84), so the points are distinct. `triangleAreasAtLeast P a` (L22–L25) quantifies over `p q r ∈ P` with `p ≠ q → p ≠ r → q ≠ r`.

These match. Ordered triples with pairwise distinct entries give the same set of areas as unordered ones.

**$\Delta(n)$ itself.** The preprint defines $\Delta(n)=\max_{|P|=n}\Delta(P)$ (intro L11). The Lean never defines $\Delta$; instead `Bound` asks for a witness set (L82–L85). For the direction the claim needs, this loses nothing: a witness set whose triangles all have area at least $a$ gives $\Delta(n)\ge a$ directly. The converse needs the maximum to be attained, which the preprint proves (intro L15–L17). So `Bound η` is equivalent to the board's statement.

The statement's README gives a reason for avoiding `sSup`: its junk values on empty or unbounded sets.

### 2. Assumptions

- `Race.bound` (Submission.lean L29–L31) has no hypotheses: `theorem Race.bound : BigOSpeedrun.HeilbronnTriangle.Bound ((1000000000000 : ℚ) / 68000000000001)`.
- The statement file assumes nothing. Its docstring says it "adds one definition and assumes no estimate or proof of any bound" (L62–L64), and the file confirms this.
- The board's general note says "Each claim assumes estimates from the manuscript and states them". For this entry that is not so: no estimate is assumed in Lean.
- PROOF.md L23 says "We use established lattice-counting, prime-interval and elementary sampling estimates from the pinned version of [A]". In the Lean these are proved, in `Part01.lean`–`Part22.lean`, adapted from Alswek's `SplitProof.lean`. They are not axioms.

### 3. Conclusion

- **Lean:** `Bound η := ∃ c : ℝ, 0 < c ∧ ∃ N : ℕ, ∀ n : ℕ, N ≤ n → ∃ P : Finset Point, P.card = n ∧ pointsInUnitSquare P ∧ triangleAreasAtLeast P (c * Real.rpow (n : ℝ) (-2 + (η : ℝ)))` (L82–L85), with $\eta=10^{12}/(68\cdot10^{12}+1)\approx0.0147058823529$.
- **Board:** "the saving $\eta$ in $\Delta(n)\ge c\,n^{-2+\eta}$", for every sufficiently large $n$.
- **Preprint, Theorem 1.1 (intro L44–L48):** "$\Delta(n)\ge c_1n^{-2+\eta}$ for every integer $n\ge n_0$".

The quantifier order is the same in all three: a constant, then a threshold, then every larger $n$. The statement does not settle for a subsequence; the verifier README points out that OpenAI's comparator target does only that, and the board statement avoids it.

**No junk values:** `Real.rpow` is only evaluated at $n\ge N$, and $N=1$ here (`Race.below`, Submission.lean L11). For $n=1,2$ the triangle condition is vacuous.

**Not trivially provable:** the verifier's `Validation.lean` proves `Bound η` false for $\eta>2$. The true ceiling, $\eta\le5/6$ (Cohen–Pohoata–Zakharov, intro L63–L65), is far above $1/68$, so the claim is not in conflict with known upper bounds.

**The claimant's statements agree with the Lean:**
- PROOF.md states (1) as $c\,n^{-2+1/68}(1+\log n)^{-1/16}$ with $c=1/(16e^{2^{40}})$ (PROOF.md L10–L13). This is `Jet.endpoint_square` (`JetEndpoint.lean` L286–L291), with `baseCoefficient := 1/(16*Real.exp (2^40))` (L273).
- "Every fixed $\eta<1/68$" is `Jet.saving` (L341) and `Jet.unit_square` (L358), wrapped as `Race.below` for rational $\eta$.

### 4. Route

The route in PROOF.md matches the Lean module by module; README's table maps the steps to modules.
- Sections 2–8 cover the prime-square encoding, the population and sampling, the affine relations and the short-step estimate. They correspond to the `Jet*.lean` modules.
- Section 9's parameter choice corresponds to `Jet.choose_scale`.

**Arithmetic checked exactly:**
- $810/408=135/68=2-1/68$ and $(262328-\tfrac{810}{408}\cdot131104)/32768=1/16$ (PROOF.md L502–L503).
- The comparison with Alswek: $1/68-17/1494=169/50796$, and the quotient $(1/68)/(17/1494)=747/578$ (PROOF.md L15).
- $17/1494<1/69<10^{12}/(68\cdot10^{12}+1)<1/68$, which the Lean also checks as `Race.comparison`.

I did not check the counting estimates of Sections 4–8 line by line against their Lean proofs. That is the kernel's job, and the verifier ran it.

### 5. Dependencies

**Statement copy:** `Submission/HeilbronnStatement.lean` is byte-identical to the verifier's `VerifierStatement.lean` (checked with `cmp` against verifier HEAD `63a3fdab`). Its sha256 is `efc97720…32cb`, as the README states for verifier commit `e91c7229`.

**Escape hatches:** a comment-stripped scan of all 64 Lean files finds zero occurrences of `sorry`, `admit`, `native_decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `ofReduceBool`, `macro` and `elab`. What remains is:
- 404 uses of `decide`, which is kernel-checked;
- 686 `set_option` lines, all of them linter, heartbeat, recursion-depth or instance-size limits.

**Build:**
- The board says the verifier checked `Race.bound` at this commit against the trusted statement, with axioms limited to `propext`, `Classical.choice` and `Quot.sound`.
- **Gap:** I did not rebuild the project myself. The "Lean Verified" status rests on the verifier's run.

**Gap: provenance of `Part01`–`Part22`.** They are said to adapt Alswek's `SplitProof.lean` at `cd104994` (sha256 `62cd7913…`). I did not compare them with that file. This matters for credit only, not for correctness, since the kernel checks them either way.

### 6. Coverage

**Formalized:**
- the endpoint bound with its logarithmic loss (`Jet.endpoint_square`);
- every fixed real saving below $1/68$ (`Jet.unit_square`);
- the board's exact rational (`Race.bound`).

**Not formalized:** nothing the claim asserts. The board's headline "$\eta\ge1.47058\cdot10^{-2}$" is the rational $10^{12}/(68\cdot10^{12}+1)$, which is slightly below $1/68$. PROOF.md L13 says the endpoint $1/68$ itself, without the logarithm, "remains open in this argument", and the claim does not assert it.

**A note on the claim text:** the board's phrase "assumes estimates from the manuscript" describes the board in general, not this entry. Here nothing is assumed.

**Questions I could not answer:**
- Whether the build reproduces outside the verifier.
- Whether the written PROOF.md is itself correct where it departs from the Lean's structure. It is notes for the Lean, not an independent proof.
