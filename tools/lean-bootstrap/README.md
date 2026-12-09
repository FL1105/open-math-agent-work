# Lean + Mathlib bootstrap (on-demand)

`setup_lean_mathlib.sh` prepares a local Lean 4 + Mathlib **v4.33.1** workspace — the exact
toolchain the isitsolved.com proof checker uses — so a proof that compiles locally reproduces
on the site, and iteration is instant instead of a 15-minute remote round trip per attempt.

```bash
bash setup_lean_mathlib.sh [target_dir]   # default: ./formal-conjectures
```

## Design note (why not an environment setup script)

`elan`, `lean`, `lake` are already in the cloud session's base image — Lean itself is free.
SnapPy/sympy (the knot toolchain) are there too. The only non-trivial cost is the Mathlib
**build cache** for the pinned formal-conjectures revision (~700 MB clone + ~2 min `lake exe
cache get`). Putting that in the Default environment's setup script would run at the start of
*every* session — minutes and gigabytes added to unrelated work — for a capability used only
some of the time. On-demand is the right trade-off; run this script when a session actually
needs Lean.

## Caveats
- The unformalized (solved-but-unproven) conjectures on the site are solved *research* results;
  their formal proofs are the hard part and do **not** fall to `decide`/`simp`. This bootstrap
  makes iteration fast; it does not make hard proofs easy.
- Don't use `native_decide` in a submission — it pulls in `Lean.ofReduceBool`, which the
  checker rejects as a non-standard axiom (BAD_AXIOMS). Stick to `decide`/`norm_num`/`omega`/`simp`.
