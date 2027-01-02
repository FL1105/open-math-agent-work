**Claim read:** IIS-C-7601, "Lean formalization of Bondarenko and Poliakova, Flags, faces and Kalai's 3^d conjecture" (https://isitsolved.com/claims/7601).

**Lean read:** `AxiomMath/FlagsAndFaces` at commit `de24e03b112f3e248e0d497367dd7865772bd445` (28 Dec 2026), Lean v4.35.0, Mathlib only.
- The challenge: `Challenge/FlagsAndFaces.lean` (definitions, 248 lines) and `Challenge/Basic.lean` (statements, 56 lines).
- The solution: `Solution/Basic.lean` and the `FlagsFaces/` library (about 10,000 lines).
- The comparator configuration: `Comparator/comparator.json`.

**Paper read:** A. Bondarenko and D. Poliakova, *Flags, faces and Kalai's $3^d$ conjecture*, arXiv:2612.40105v1 (24 Dec 2026). Line numbers below refer to its source `Flags_and_faces_v2.tex`.
- The repository says it formalizes "version 2". arXiv has only v1, whose source file is named `…_v2.tex`, so the two name the same text.
- For the two cited inputs I also read the abstracts of Kuperberg (arXiv:math/0610904), Winter (arXiv:2610.09990) and Berndtsson (arXiv:2008.00838).

**Verdict: faithful.** All eight statements match the paper, with the differences listed below; each difference is harmless or a strengthening.
- Theorem 1, Corollary 1, Propositions A–C, inequality (4) and the two volume-product inequalities the paper quotes.
- One gap is named: the comparator has not been run, as the repository itself says. I did not build the project either.

### 1. Objects

**Polytope** (`IsPolytope`, L109–L110): a nonempty convex hull of a finite set in any real vector space. The paper says "convex $d$-polytope", with $d=\dim P$. The Lean gets $d$ as `polytopeDim P := Module.finrank ℝ (vectorSpan ℝ P)` (L114–L115), the dimension of the affine hull. Allowing any vector space generalises the paper's setting, since the affine hull is finite-dimensional anyway.

**Faces** (`IsFace`, L119–L120): `F = ∅ ∨ F = P ∨ ∃ l : V →ₗ[ℝ] ℝ, F = {x | x ∈ P ∧ ∀ y ∈ P, l y ≤ l x}`, the empty face, $P$, or the maximisers of a linear functional. For polytopes every face is exposed, so this is the usual face lattice. The paper's faces are sets too; it uses $F=P\cap\operatorname{aff}F$ at L74.

**Counts.**
- $N(P)$ (`numFaces`, L123–L124) counts nonempty faces. Paper L56: "the number of nonempty faces of a $d$-polytope $P$, including $P$ itself".
- $\mathcal F(P)$ (`completeFlags`/`numFlags`, L128–L134) counts maps `Fin (d+1) → Set V` whose entries are nonempty faces of dimension $i$, strictly increasing, with last entry $P$. Paper L56: "the number of chains $F_0\subsetneq\cdots\subsetneq F_d=P$ with $\dim F_i=i$". These match.

**The objects of Sections 2–3**, defined on any bounded partial order with a rank function and applied to `Face P` with `faceRank`:
- **Rank:** `faceRank` is $\dim+1$, and $0$ for $\emptyset$ (L150–L151). Paper L175: $\operatorname{rk}X=\dim X+1$.
- **Complete flags of an interval:** `rankFlags a b` (L64–L67). Each step goes up one rank, and the sequence is held constant after its end, so each flag is one sequence.
- **Flag abundance:** `flagAbundance` $=\#\text{flags}/(\operatorname{rk}b-\operatorname{rk}a)!$ (L71–L72). Paper L185.
- **Mean abundance:** `meanAbundance i j`, the geometric mean over all complete flags of $u(C_i,C_j)$ (L83–L84). Paper L186, $F_{a,b}$.
- **Markings:** `markingOutputs` (L90–L93) and `meanOutputs` (L97–L98). Paper L224–L228. The Lean steps are shifted by one, and its docstring says so. $M$ keeps the paper's step numbers $1,\dots,r$, as in Proposition B's `M ⊆ Icc (k+1) (4k)`.
- **Weights:** `weightOutside` is $Z_J$, summed over the vertices of $[a,b]$ (covers of $a$ below $b$) not below $J$ (L76–L77). Paper L264.

**Polar** (`polarSet`, L155–L156): $\{y:\langle x,y\rangle\le1\ \forall x\in P\}$. **Volume:** Lebesgue measure on `EuclideanSpace ℝ (Fin d)`, compared in `ℝ≥0∞`.

### 2. Assumptions

Each statement carries the hypotheses the paper gives, and no others.
- Corollary 1 (`SymmetricFaceBound`, L171–L175): $1\le d$ and central symmetry about some centre $c$ (`∀ x ∈ P, 2•c − x ∈ P`). Paper L127: "Every centrally symmetric convex $d$-polytope $P$, $d\ge1$".
- Propositions A and B and inequality (4): `polytopeDim P + 1 = 4 * k`. Paper: "$r=4k$", with $r=d+1$.
- Proposition B: also `M ⊆ Icc (k+1) (4k)` and `M.card = 2k`. Paper L241: "$M$ consists of any $2k$ of the last $3k$ steps".
- Proposition C (`WeightedStepBound`, L203–L209): `A ≤ Y`, rank difference $m\ge2$, $w>0$ on the vertices of $[A,Y]$, and $1\le s\le m$. Paper L263 and L273.
- The two volume inequalities (L224–L238): $P\subseteq\mathbb R^d$ full-dimensional, $P=-P$, $d\ge1$. The paper applies them to "centrally symmetric" $P$ with polar $P^\circ$ (L133–L140). Fixing the centre at the origin is what makes $P^\circ$ meaningful, and the challenge docstring says so (L41–L42).

### 3. Conclusions

- **Theorem 1.**
  - Paper L88: $\frac{\mathcal F(P)}{d!}\le\frac{N(P)^4}{(6\sqrt3)^d}$.
  - Lean L166–L167: `(numFlags P : ℝ) / (polytopeDim P)! ≤ (numFaces P : ℝ)^4 / (6 * √3)^(polytopeDim P)`.
  - The Lean adds a first conjunct, that $P$ has finitely many faces (L165), which is a strengthening. It makes every `ncard` a true count; `ncard` of an infinite set is 0.
  - At $d=0$ both sides equal 1, and the inequality holds.
- **Corollary 1.**
  - Paper L129: $N(P)\ge(3\sqrt3\pi)^{d/4}>2.01^d$.
  - Lean L174–L175: both inequalities, with a real exponent $d/4$.
  - The strict one is tight: $2.01^4=16.32241$ against $3\sqrt3\pi=16.32419$. I checked it numerically.
- **Proposition A.** Paper L201–L202; Lean L182–L187. The multinomial $\binom{4k}{k,k,k,k}$ is `Nat.multinomial univ (fun _ : Fin 4 ↦ k)`. The four $F_{jk,(j+1)k}$ are `meanAbundance`. They match.
- **Proposition B.** Paper L241, $n(M)\ge F_{0,k}F_{k,2k}$; Lean L195–L197. They match.
- **Proposition C.** Paper L275, $\langle Z_B\rangle\ge\langle w_V\,u(A,H)/u(V,H)\rangle$ with $V=D_1$, $B=D_{m-1}$, $H=D_s$; Lean L207–L209, with `D 1`, `D (m-1)`, `D s`. They match.
- **Inequality (4).** Paper L252–L253, $D_{4k}=\binom{4k}{k,k,k,k}\binom{3k}{2k}^2$; Lean L216–L219. They match.
- **The volume-product bounds.**
  - Paper L136: $\operatorname{vol}(P)\operatorname{vol}(P^\circ)\ge\pi^d/d!$; Lean L227–L228.
  - Paper L140: $\le2^d\mathcal F(P)/(d!)^2$; Lean L237–L238.
  - **Are the quoted bounds right?** Winter's abstract states exactly the second. Kuperberg's abstract gives the Mahler bound $4^d/d!$ "up to a factor of $(\pi/4)^n\gamma_n$" with $\gamma_n\ge4/\pi$ … $\sqrt2$, hence $\ge1$. That implies the first, as the paper says ("implies", L134).

### 4. Route

**Theorem 1.** The paper deduces it from (4) by tensor powers. It applies (4) to $P^{\times n}\times\Delta_3$, uses the multiplicativity of $N$ and $\mathcal F/d!$, then Stirling: $D_{4k}^{1/4k}\to6\sqrt3$ (L345–L353). The library has a module for each step: `Product.lean` (502 lines), `FlagBound.lean` (`flagBound` at L210), and `FlagAbundance`, `Pulling`, `LeastVertex` and `FaceLattice` for Propositions A–C.

**Corollary 1.** This follows the paper's combination of the two volume bounds (L142–L146), in `Symmetric.lean` L132.

**One difference of route, openly stated.** The paper quotes Kuperberg's bound. The Lean *proves* it (`VolumeProduct/Lower.lean`), following Berndtsson, arXiv:2008.00838 (Theorem 2.1 and Remark 3), "and departs from the argument in Kuperberg's own paper" (Lower.lean L21–L22 and L157–L158). A different proof of the same inequality changes nothing about what is stated.

Winter's bound is also proved in the library (`Upper.lean` L81). Its module docstrings cite Winter's Section 2.

I read the module structure and the statements. I did not read the tactic proofs.

### 5. Dependencies

- `Challenge/*` imports only Mathlib (L3–L11).
- **Escape hatches:** a comment-stripped scan of `Solution/Basic.lean`, `FlagsFaces.lean` and all files under `FlagsFaces/` finds zero occurrences of `sorry`, `admit`, `native_decide`, `decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `elab`, `macro` and `set_option`.
- **Each challenge theorem is closed by a library theorem of the same name:** `Convex.flagBound`, …, `_root_.flagsAndFaces` (`Solution/Basic.lean` L18–L55).
- **Comparator configuration:** the nine theorem names, permitted axioms `propext`, `Quot.sound` and `Classical.choice`, and `enable_nanoda: true`.

**Gap:** the README says "This repository has not yet been verified with the comparator". The CI workflow (`.github/workflows/lean.yml`) runs a Lake build, not the comparator. I did not build it or run the comparator. So the axiom check, and the check that the solution's statements are the challenge's, are both unconfirmed.

### 6. Coverage

- **Formalized:** every numbered result of the paper (Theorem 1, Corollary 1, Propositions A, B and C, inequality (4)), plus the two quoted inequalities. The paper states no other results.
- **Not formalized:**
  - the remarks, all claims by the paper's own description: the exponent-3 and exponent-2 variants (L94 and L356–L360), and the $2.4^d$ bound from OpenAI's Mahler proof (L151–L153);
  - the low-dimensional observations of the introduction (L57–L81).

**On significance, a separate question from faithfulness.** Corollary 1 is a weak form of Kalai's $3^d$ conjecture, with base $2.01$, not $3$. That answers the Jerusalem question $N(P)\ge(2+\varepsilon)^d$ affirmatively (L115–L119). The claim is listed as a "resolution", and that is right only for that weak question, not for Kalai's conjecture. The claim's title does not overstate this.
