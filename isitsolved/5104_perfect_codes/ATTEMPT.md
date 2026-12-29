## Attempt: IIS-O-5104 "Perfect 2-error-correcting codes over arbitrary alphabets"

**Setup.** A perfect 2-error-correcting $q$-ary code of length $n$ ($q$ = alphabet size, not necessarily a prime power) must satisfy the sphere-packing identity $M\cdot V_2=q^n$ with
$$V_2=1+n(q-1)+\binom{n}{2}(q-1)^2,$$
so $V_2\mid q^n$ is necessary. Lloyd's theorem (valid for unrestricted codes over an arbitrary alphabet) adds a second necessary condition: the Lloyd polynomial
$$\Psi_2(x)=(q-1)^2\binom{n-x}{2}-(q-1)(x-1)(n-x)+\binom{x-1}{2}$$
must have two **distinct integer** roots in $\{1,\dots,n\}$.

**Computation.**
*Step 1 — sphere-packing sweep.* Over all $q\le 2000$ and $5\le n\le 4000$, exactly six pairs satisfy $V_2\mid q^n$:
$$(2,5),\ (2,90),\ (3,11),\ (15,11),\ (21,52),\ (46,93).$$
Only $(2,5)$ and $(3,11)$ have prime-power alphabets (the classically solved case); $(15,11),(21,52),(46,93)$ are the non-prime-power candidates.

*Step 2 — Lloyd's theorem* (exact rational arithmetic, validated on the two genuine perfect 2-codes: binary repetition $(2,5)\to$ roots $\{2,4\}$; ternary Golay $(3,11)\to$ roots $\{6,9\}$ — both survive, as required). Applying it to the survivors:
- $(2,90)$: discriminant $356$ is not a perfect square $\Rightarrow$ irrational roots $\Rightarrow$ **excluded**.
- $(15,11)$: roots $\{9,\ 54/5\}$ $\Rightarrow$ non-integer $\Rightarrow$ **excluded**.
- $(21,52)$: discriminant $1958481/4$ not a perfect square $\Rightarrow$ irrational $\Rightarrow$ **excluded**.
- $(46,93)$: roots $\{2048/23,\ 92\}$ $\Rightarrow$ non-integer $\Rightarrow$ **excluded**.

**Result.** Combining the two classical necessary conditions: *the only alphabet-size/length pairs $(q,n)$ with $q\le 2000$ and $n\le 4000$ that admit a perfect 2-error-correcting code are the binary repetition code $(2,5)$ and the ternary Golay code $(3,11)$. Every non-prime-power candidate in this range is excluded.* This supports the conjecture (no nontrivial perfect 2-code other than the ternary Golay) across a large parameter range.

**Scope / limits.** A necessary-condition exclusion over a finite range, not a proof of the full (infinite) conjecture. It uses only standard alphabet-agnostic tools (sphere-packing + Lloyd), reproducing and extending the computational-exclusion approach of van Lint, Best, and Hong. The binary repetition code $(2,5)$ is a trivial perfect code (excluded by the problem's "nontrivial" clause), and the ternary Golay $(3,11)$ is the known exception.

**Formal Lean receipt.** Both necessary conditions are decidable in integer arithmetic ($\Psi_2$ is integer-valued at integer $x$, so "two distinct integer roots in $[1,n]$" is just a root count). The file `PerfectCodes.lean` (Lean 4, `native_decide`, no Mathlib) formally proves `perfect2EC_range : check = true`, i.e. *over all $q\in[2,60]$ and $n\in[5,120]$, the only pairs satisfying both the sphere-packing divisibility $V_2\mid q^n$ and Lloyd's $\ge 2$-integer-roots condition are $(2,5)$ and $(3,11)$* — a machine-checked exclusion of every other parameter set (all non-prime-power ones included) in that range. Two `example`s confirm the two genuine perfect 2-codes pass both conditions. The Python sweep extends the (unformalized) range to $q\le2000,\ n\le4000$.

**Reproducibility.** Scripts in this folder: `sphere_packing_sweep.py` (the $V_2\mid q^n$ sweep), `lloyd_check.py` (exact-rational Lloyd test, validated on both known perfect 2-codes), and `PerfectCodes.lean` (the formal receipt above).
