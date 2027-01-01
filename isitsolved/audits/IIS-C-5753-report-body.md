**Claim read:** IIS-C-5753, "Caron–Luque–Patrou (2017/2019): optimal alphabet size 3 for $A\cdot(B\cap C)$" (https://isitsolved.com/claims/5753).

**Lean read:** `lean/OpenMath/Caron170703174Abinc3letters.lean` in `kolinhuang0427/open-math-results` at commit `9e38b0df294ff9d76b13035a53a43b37ca5b7f79`, 444 lines, sha256 `fb0b2ae2…8f69`. Toolchain pinned in the repository: Lean v4.36.0.

**Prose read:**
- The claimant's own statement: `targets/caron-1707.03174-abinc-3letters/PROOF.md`, Theorem 1, at the same commit.
- The question it answers: Caron, Luque and Patrou, *State complexity of catenation combined with boolean operations*, arXiv:1707.03174v1. Line numbers below refer to its `arxiv.tex`.

**Verdict: partial.** What the Lean states matches PROOF.md Theorem 1. That theorem answers the paper's §6 question in the direction "two letters are never enough". The other half of "3 is optimal", that three letters reach the bound, is taken from the paper and is not in the Lean. I did not rebuild the project; see Dependencies.

### 1. Objects

**Finite automata.**
- Paper: "The state complexity of a regular language $L$ denoted by $\mathrm{sc}(L)$ is the number of states of its minimal DFA" (arxiv.tex L123).
- Lean (L32–L35): `structure DFA (Q Alph : Type*) where delta : Q → Alph → Q; start : Q; accept : Q → Prop`, with `DFA.run` (L38–L40) and `DFA.accepts` (L43–L44).

This is a complete DFA with one start state and an arbitrary set of accepting states, as a predicate. It matches the paper's and PROOF.md's objects ("complete DFAs $A=(Q_A,\Sigma,\delta_A,q_{0,A},F_A)$", PROOF.md L7).

**The operation.** `langABInC LA LB LC w := ∃ u v, u ++ v = w ∧ LA u ∧ LB v ∧ LC v` (L47–L48). This is exactly $L_A\cdot(L_B\cap L_C)$.

**State complexity.** The Lean never defines sc. It asserts that some complete DFA `M` on a finite type `Q` with `Fintype.card Q < U` recognises the language (L62–L64). Since the minimal complete DFA of a regular language has no more states than any complete DFA for it, this is equivalent to $\mathrm{sc}(L)<U$.

**Sizes of A, B and C.**
- Paper: the operation's state complexity is "the $k$-ary function which associates with any tuple $(n_1,\ldots,n_k)$ the integer $\max\{\mathrm{sc}(\otimes(L_1,\ldots,L_k)) \mid L_i\in\mathcal L_{n_i}\}$", where $\mathcal L_n$ is the set of languages of state complexity exactly $n$ (L124–L126).
- Lean: quantifies over all DFAs `A : DFA (Fin m) Alph`, `B : DFA (Fin n) Alph` and `C : DFA (Fin p) Alph` (L61), minimal or not.

This is a difference, but it runs in the safe direction. Every $L\in\mathcal L_m$ has a complete $m$-state DFA, namely its minimal one, so the Lean statement implies the paper-level statement. It is not implied by it.

**Alphabet.** `Alph` is any `Fintype` with `Fintype.card Alph ≤ 2` (L59–L60). That covers the empty, unary and binary alphabets, shared by all three automata, as in PROOF.md L7.

### 2. Assumptions

Lean hypotheses (L59–L61): `[Fintype Alph] [DecidableEq Alph] (hAlph : Fintype.card Alph ≤ 2) {m n p : ℕ} (hm : 2 ≤ m) (hn : 2 ≤ n) (hp : 2 ≤ p)`.

PROOF.md Theorem 1 says "for every alphabet $\Sigma$ with $|\Sigma|\le 2$, all integers $m,n,p\ge 2$, and every triple of complete DFAs". The two agree exactly.
- `DecidableEq Alph` restricts nothing: every type has a decidable equality classically, and the theorem holds for any instance.
- No Brzozowski-style restriction, no condition on start states and no gcd condition is added.
- The paper's own witness needs $m,n,p\ge 3$: "for each $m,n,p\geq 3$" (L760–L763). The Lean's range $m,n,p\ge2$ is wider. That is a strength of the Lean result, not a mismatch.

### 3. Conclusion

- Lean (L62–L64): `∃ (Q : Type) (_ : Fintype Q) (M : DFA Q Alph), Fintype.card Q < (m - 1) * 2 ^ (n * p) + 2 ^ (n * p - 1) ∧ ∀ w, M.accepts w ↔ langABInC A.accepts B.accepts C.accepts w`.
- PROOF.md: $\mathrm{sc}(L(A)\cdot(L(B)\cap L(C))) < (m-1)2^{np}+2^{np-1}$.
- Paper, Theorem at L1376–L1378: "The state complexity $\mathrm{sc}_{*\cdot(*\cap*)}(m,n,p)$ is $(m-1)2^{np}+2^{np-1}$ … the bound is reached by the three-letters witness $W_{m,n,p}^{\star\cdot(\star\circ\star)}$".

The constant is the same in all three. The natural-number subtractions are harmless because $m\ge2$ and $np\ge4$. The quantifier order ("for all DFAs there is a smaller DFA") is the right one.

The question it answers is the paper's §6 (L2102–L2103): "the optimality of the size of the alphabet remains a difficult problem". The Lean answers the "lower" half of optimality: no alphabet of size at most 2 reaches the bound. The sentence "alphabet size 3 is strictly optimal" (PROOF.md L10) also needs the 3-letter witness to reach the bound. The Lean takes that from the paper and does not formalize it.

### 4. Route

The paper contains no proof of this statement, because it poses the question open. The comparison is therefore with PROOF.md.

PROOF.md argues by contradiction: if sc equalled $U$, every state of the standard subset DFA would be reachable and pairwise inequivalent. It then rules this out case by case:
- $F_A=\emptyset$ or $F_{BC}=\emptyset$;
- $|F_A|\ge2$;
- every letter bijective on $Q_B\times Q_C$;
- no letter bijective;
- one letter bijective and one not.

The Lean has the same case tree, but argues constructively, exhibiting a smaller DFA in each case:

| Case | Lean lines | What the Lean does |
|---|---|---|
| Degenerate | L76 `by_cases hdeg : FA = ∅ ∨ FBC = ∅` | One-state `Unit` automaton |
| $\lvert F_A\rvert\ge2$ | L189 `by_cases hFA2 : 2 ≤ FA.card` | Subtype of the admissible states |
| Case 1: every letter bijective | L203–L204 | Merges a full-second-coordinate state |
| Case 2b: one bijective letter | L319 | Shows a specific state is unreachable |
| Subcase 2a: no bijective letter | L434 | Shows `(fA, univ)` is unreachable |

Replacing "all states reachable and inequivalent" with an explicit smaller automaton is a legitimate variant of the same argument. I read the case structure and the statements of the case lemmas, not every tactic line. For the individual steps I rely on the kernel, whose check I did not reproduce.

### 5. Dependencies

The file imports only `Mathlib.Data.Finset.Card`, `Mathlib.Data.Fintype.Card`, `Mathlib.Data.Fintype.Prod` and `Mathlib.Tactic` (L1–L4). It declares no definitions beyond the four above and no axioms.

A comment-stripped scan of the file finds zero occurrences of `sorry`, `admit`, `native_decide`, `decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `set_option` and `ofReduceBool`. So the theorem rests on no external mathematical result.

**Gap:** I did not compile the project. The repository pins Lean v4.36.0. The claimant's audit (`targets/…/notes/lean-audit.md`) reports a clean build and `#print axioms ⊆ [propext, Classical.choice, Quot.sound]`, but that is the claimant's check, not mine.

**Independent evidence instead:** a brute-force program (attached, `abinc_bruteforce.c`) covers the smallest case of Theorem 1, $m=n=p=2$ with 2 letters. It enumerates all $64^3=262{,}144$ triples of complete DFAs with the start states normalised by relabelling. For each it builds the subset automaton on $(i,S)$ and Moore-minimises the reachable part.
- The largest minimal DFA has **20 < 24 = U(2,2,2)** states, as the theorem says.
- As a control, the same program with 3 letters (16,777,216 triples) reaches exactly 24. So the program can detect the bound, and three letters already reach it at $(2,2,2)$.

### 6. Coverage

**Formalized:** PROOF.md Theorem 1, the impossibility of reaching $U(m,n,p)$ with at most 2 letters for all $m,n,p\ge2$.

**Not formalized:**
- That the 3-letter witness $W_{m,n,p}$ reaches $U(m,n,p)$, which is the paper's Theorem at L1377 and is needed for "3 is optimal". It is cited, not proved, and the claim's "optimal" conclusion rests on it.
- The other operations of the paper.
- The side remark in TARGET.md about $A\cdot(B\cup C)$.

**Two findings about the prose, not the Lean:**
- PROOF.md L3 still says "not externally peer-reviewed or Lean-formalized", although this Lean file formalizes its Theorem 1. The status line is stale.
- Within the paper, the $A\cdot(B\cup C)$ count derived at L352–L354, $(m-1)((2^n-1)(2^p-1)+1)+2^{n-1}2^{p-1}$, differs from the value stated in the Theorem at L1377, $(m-1)2^{n+p}+2^{n+p-2}$. TARGET.md points this out too. It does not affect the $\cap$ case read here, and I did not determine which is right.

**Questions I could not answer:**
- Whether the project builds, as above.
- Whether every tactic step in L65–L442 is what the PROOF.md prose says. That is a kernel matter once the build is reproduced.
