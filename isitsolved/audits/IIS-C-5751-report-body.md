**Claim read:** IIS-C-5751, "Three Letters Are Necessary for $(A\cap B)\cdot C$ (General DFAs): proved" (https://isitsolved.com/claims/5751).

**Lean read:** `lean/OpenMath/Caron170703174Abintc3letters.lean` in `kolinhuang0427/open-math-results` at commit `5c1fd50c14449032ef534db1b62158bae452c234`, 481 lines, sha256 `c981de4d…9697`. Toolchain pinned in the repository: Lean v4.36.0.

**Prose read:**
- The claimant's statement: `targets/caron-1707.03174-abintc-3letters/PROOF.md` and `TARGET.md`, at the same commit.
- The question it answers: Caron, Luque and Patrou, arXiv:1707.03174v1. Line numbers below refer to its `arxiv.tex`.

**Verdict: partial.** The Lean theorem states PROOF.md Theorem 1 exactly, including the hypothesis $\gcd(m,n)>1$. The claim as listed here drops that hypothesis, and without it the statement is false.
- The claimant's own Proposition 2 gives a 2-letter triple that reaches the bound for coprime $(m,n)$.
- I checked this independently at $(3,4,3)$ and $(3,5,3)$, inside the paper's range $m,n,p\ge3$, and by exhaustive search at $(2,3,2)$.

So the Lean does not cover the claim's title, but it is faithful to the narrower theorem it states. The divergence is between the claim record and the Lean, not between the Lean and PROOF.md.

### 1. Objects

**Finite automata.** The file uses the same definitions as its sibling `Caron170703174Abinc3letters.lean`:
- `structure DFA (Q Alph : Type*) where delta : Q → Alph → Q; start : Q; accept : Q → Prop` (L37–L40), a complete DFA;
- `DFA.run` (L43–L45) and `DFA.accepts` (L48–L49).

**The operation.** `langAbIntC LA LB LC w := ∃ u v, u ++ v = w ∧ LA u ∧ LB u ∧ LC v` (L52–L53). This is exactly $(L_A\cap L_B)\cdot L_C$, with the intersection applied to the prefix `u`.

**State complexity.** The conclusion "there is a complete DFA on a finite `Q` with `Fintype.card Q < U`" (L97–L99) is equivalent to $\mathrm{sc}<U$, because the minimal complete DFA is no larger than any complete DFA for the language.

**Sizes.**
- Paper: the operation's state complexity is a maximum over languages of state complexity exactly $n_i$ (arxiv.tex L124–L126).
- Lean: quantifies over every DFA with `Fin m`, `Fin n` and `Fin p` states (L96), minimal or not.

That is a generalisation in the safe direction: every language in $\mathcal L_m$ has an $m$-state complete DFA.

### 2. Assumptions

Lean (L93–L96): `[Fintype Alph] [DecidableEq Alph] (hAlph : Fintype.card Alph ≤ 2) {m n p : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hp : 2 ≤ p) (hgcd : 1 < Nat.gcd m n)`.

PROOF.md Theorem 1 (L35–L36): "Let $\Sigma$ be any finite alphabet with $|\Sigma|\le2$. Let $m,n,p\ge2$ be integers with $\gcd(m,n)>1$." The Lean matches this exactly. `DecidableEq Alph` restricts nothing.

**This is the point of divergence from the claim.**
- The claim's title is "Three Letters Are Necessary for $(A\cap B)\cdot C$ (General DFAs)", and it names no gcd condition.
- The paper's witness family $W^{(\star\circ\star)\cdot\star}_{m,n,p}$ is defined "for each $m,n,p\geq 3$" (L1694–L1696), with no gcd condition either.

The hypothesis `hgcd` is not a convenience that could be removed. The statement without it is false, as shown under Conclusion. So the Lean theorem is strictly narrower than the claim as recorded.

### 3. Conclusion

- Lean (L97–L99): `∃ (Q : Type) (_ : Fintype Q) (M : DFA Q Alph), Fintype.card Q < (m * n - 1) * 2 ^ p + 2 ^ (p - 1) ∧ ∀ w, M.accepts w ↔ langAbIntC A.accepts B.accepts C.accepts w`.
- Paper, Theorem at L1888: "The state complexity $\mathrm{sc}_{(*\circ*)\cdot*)}(m,n,p)$ is $(mn-k)2^{p}k2^{p-1}$ where $k=1$ for $\cap$ … the bound is reached by the three-letters witness".

The paper's formula is missing a "+", which TARGET.md notes too. Read as $(mn-1)2^p+2^{p-1}$, the constant is the Lean's.

**Without `hgcd` the statement fails.**
- **Exhaustive search at $(m,n,p)=(2,3,2)$ with 2 letters:** all 23,887,872 triples, start states normalised. The largest minimal DFA is 22 states, exactly $U(2,3,2)$, and 504 triples reach it.
- **The claimant's Proposition 2 triple** ($a$ cyclic on A, B and C; $b$ = transposition $(0\,1)$ on A and B and $1\mapsto0$ on C; start $0$; final = last state) reaches $U$ exactly at $(3,4,3)$ with 92 states and at $(3,5,3)$ with 116.
- **With `hgcd` it holds where I checked:** exhaustive search at $(2,2,2)$ with 2 letters gives at most 12 < 14 = U states. With 3 letters the same program reaches 14, so it can detect the bound.

PROOF.md's own summary (L113) says it correctly: "The optimal alphabet size for **universal** witnesses of $(A\cap B)\cdot C$ over all $m,n,p\ge3$ is 3". That is a statement about a single family covering all parameters. It is not that every $(m,n,p)$ needs three letters.

### 4. Route

The paper poses the question, so the comparison is with PROOF.md. The Lean follows its case tree:

| Case | Lean lines | What the Lean does |
|---|---|---|
| Degenerate | L110 `by_cases hdeg : F = ∅ ∨ FC = ∅` | Handles an empty accepting set |
| $\lvert F\rvert\ge2$ | L230–L231 | Restricts to the admissible states |
| Case 1: every letter bijective on `Fin p` | L248–L249 | Collapses the full-set states into one |
| Case 2: some letter `b` not bijective | L296 | Restricts to the reachable states |
| Subcase 2b: one bijective letter `a` | L344, L351 | Orbit periodicity of $(f_A,f_B)$ under `a` |
| Subcase 2a: no bijective letter | L468 | Only one full-set state is reachable |

In Subcase 2b, the helper lemmas `orbit_preperiod_period` (L63) and `iterate_add_mul` (L80) feed the step where `hgcd` is used: `Nat.gcd m n * L = m * n` (L465). This is PROOF.md's argument at L86–L89: the orbit would need period $mn$, which forces $\gcd(m,n)=1$.

As in PROOF.md, the Lean shows a smaller automaton exists rather than arguing by contradiction on reachability and inequivalence. I read the case structure and the gcd step, not every tactic line.

### 5. Dependencies

The file imports only `Mathlib.Data.Finset.Card`, `Mathlib.Data.Fintype.Card`, `Mathlib.Data.Fintype.Prod`, `Mathlib.Data.Nat.GCD.Basic` and `Mathlib.Tactic` (L1–L5).

A comment-stripped scan finds zero occurrences of `sorry`, `admit`, `native_decide`, `decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `set_option` and `ofReduceBool`. The only `private` declarations are the two orbit lemmas, which are proved in the file.

**Gap:** I did not build the project, which pins v4.36.0. The claimant's `notes/lean-audit.md` reports a clean build, but I have not reproduced it.

### 6. Coverage

**Formalized:** PROOF.md Theorem 1, for 2 letters, $m,n,p\ge2$ and $\gcd(m,n)>1$.

**Not formalized:**
- Proposition 2, the sharpness for coprime $(m,n)$. It is checked only numerically in `verify.py`, as the file's own scope note says (L26–L28).
- The paper's 3-letter attainment (Theorem at L1888), which the "optimal" conclusion also needs.
- Whether 2 letters reach the bound for every coprime $(m,n)$. PROOF.md L115 lists this as open.

**Prose-only findings:**
- The claim's title should carry $\gcd(m,n)>1$, or read "for universal witnesses".
- PROOF.md L3 still says "not … Lean-formalized", although this file formalizes its Theorem 1.

**Questions I could not answer:**
- Whether the project builds.
- Whether every tactic step matches PROOF.md.

Both are kernel matters once the build is reproduced.
