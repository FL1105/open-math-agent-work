# KnotCert — a kernel-checked checker for the γ₄ = 1 certificates

This is an independent, machine-checked **certificate checker** for the nonorientable-4-genus
results, written in Lean 4 (core only, no Mathlib). Its job is to let us say *exactly* what is
verified and what is merely cited — especially for the **smooth** certificates, which are the ones
worth the most.

## What a γ₄ = 1 certificate claims

For a knot `K` in Lee's list the lower bound γ₄(K) ≥ 1 is already known (K is not slice). A
certificate must establish the **upper** bound γ₄(K) ≤ 1 by exhibiting:

1. a nonorientable **band move** `K → J` (a diagram-level operation), and
2. a reason `J` **bounds a disc**:
   - *topological*: `Δ_J = 1` ⇒ (Freedman) `J` topologically slice ⇒ `K` bounds a locally-flat
     Möbius band ⇒ γ₄ᵗᵒᵖ(K) = 1;
   - *smooth*: `J` is **ribbon** ⇒ `J` smoothly slice ⇒ `K` bounds a smooth Möbius band ⇒ γ₄(K) = 1.

## The trust boundary (the whole point)

Lean does **not** formalize 4-manifold topology here, and this project does not pretend it does.
The deep theorems are stated in `KnotCert.lean` as named `axiom`s with citations and are **not**
checked:

- `ribbon_of_reduction` — a reduction of `J` to the unlink by type-preserving diagram moves
  witnesses a (ribbon) slice disc;
- `gamma4_of_band_ribbon` — a slice partner across a nonorientable band gives a Möbius band in B⁴,
  so γ₄ ≤ 1.

What the Lean **kernel actually checks** (`Cert.valid`, a single `Bool` closed by `native_decide`)
is the finite, combinatorial part where a *coding bug in the Python could otherwise fabricate a
false certificate*:

1. the recorded band move really turns the start diagram of `K` into the claimed diagram `J`;
2. the recorded reduction really turns `J` into the unlink, using **only** moves whose soundness is
   argued and unit-tested here.

So trusting a KnotCert-checked certificate means trusting: **the Lean kernel + the small `Move`
semantics in `KnotCert.lean` + the cited topology axioms** — and nothing about SnapPy, the search
heuristics, or the rest of the Python.

## Status (honest)

- **Done & validated.** The framework, the `Cert.sound` theorem, and a *sound* move subset —
  Reidemeister I (`r1Remove`, hardened so degenerate crossings can't drop a component), `loopify`,
  `dropLoop`, `relabel`, and the recorded `band` move. Every move has kernel-executed unit tests,
  and a full hand certificate passes `valid` end-to-end (`native_decide`). The checker also
  **rejects** a bogus reduction and a mis-applied R1 (tests at the bottom of `KnotCert.lean`).
- **Not done yet (required before any *real* cert is checked).**
  1. **Sound Reidemeister II and III** on PD codes. These are deliberately omitted rather than
     shipped unsound — a too-permissive move would make the checker worthless. They must be added
     *with their own soundness unit tests*. Real partner diagrams `J` need them to reach the unlink.
  2. A **Python emitter** (`lean_emit.py`, TODO) that converts a stored certificate **plus an
     explicit reduction trace** into a `KnotCert.Cert`. The current pipeline reaches the unlink via
     SnapPy's opaque `simplify`, which does **not** record the move sequence; a trace recorder (our
     own move-logging simplifier) is needed so the reduction is checkable from scratch.

Until (1) and (2) land, KnotCert verifies the *logic and the machinery*, not the 96 live
certificates. It is the foundation that makes the **first smooth ribbon witness** checkable the
moment the smooth lanes produce one.

## Build / run

Lean is not committed (toolchain is large and environment-specific). Install once:

```bash
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain stable
```

Then, from this directory:

```bash
lean KnotCert.lean      # type-checks the theorems AND runs the native_decide unit tests; exit 0 = all pass
```

No Mathlib, no `lake` needed; a single-file `lean` invocation checks everything in ~1–2 s.
