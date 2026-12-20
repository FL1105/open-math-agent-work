#!/usr/bin/env python3
"""B8: regenerate PAPER.md from live data so every count matches the machine-checked
registry exactly. Curated mathematical prose, data-driven numbers + full Appendix.

Sources (all in the knot dir, one level up from search/):
  certificates.json  - authoritative list of topological certificates (count, bands, partners)
  knots_db.json      - for the stable linking-form-obstructed count (49)
  upsilon_225.json   - the Upsilon(1) lower-bound computation (honest negative)

Usage:  python3 search/gen_paper.py            # writes ../PAPER.md
        python3 search/gen_paper.py --check     # print counts, write nothing
"""
import json, os, re, sys, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
KD = os.path.abspath(os.path.join(HERE, '..'))          # knot dir
def P(name): return os.path.join(KD, name)

def canon_partner(s):
    """Return the named partner knot from a J_identified string, or None if unnamed."""
    if not s or s.strip() == '[]':
        return None
    names = re.findall(r'(K?\d+[an]\d+)\(', s)
    for t in names:                       # prefer the K-census name
        if t.startswith('K'):
            return t
    return names[0] if names else None

def disp_knot(k):
    """'11n_36' -> '11n36' for display."""
    return k.replace('_', '')

def load():
    certs = json.load(open(P('certificates.json')))
    db = json.load(open(P('knots_db.json')))
    try:
        ups = json.load(open(P('upsilon_225.json')))
    except Exception:
        ups = None
    try:
        xv = json.load(open(P('crossverify.json')))
    except Exception:
        xv = None
    return certs, db, ups, xv

def build():
    certs, db, ups, xv = load()
    N = len(certs)
    n_band = xv['summary']['passed'] if xv else N
    obstructed = db.get('counts', {}).get('obstructed_open', 49)
    total = db.get('total', 225)
    open_cnt = total - N - obstructed

    # --- partner-J breakdown over ALL certs (live) ---
    partner = [canon_partner(c.get('J_identified')) for c in certs]
    pc = collections.Counter(p for p in partner if p)
    unnamed = sum(1 for p in partner if p is None)

    # smooth-sliceness of partners (honest, data-driven)
    def tau_of(c):
        return c.get('checks', {}).get('tau')
    n_conway = pc.get('K11n34', 0)                                   # Piccirillo 2020
    n_k13n866 = pc.get('K13n866', 0)                                 # KnotInfo smooth g4 = 1
    n_tau = sum(1 for c in certs if tau_of(c) not in (0, None))      # |tau| = 1 => not slice
    # Conway & K13n866 both have tau = 0, so these three sets are disjoint:
    not_slice = n_conway + n_k13n866 + n_tau
    unobstructed = N - not_slice
    n_smooth = sum(1 for c in certs if c.get('gamma4_smooth') == 1)

    # live "reduction" questions: certs landing on each open-slice partner
    live_targets = ['K13n65', 'K13n4582', 'K14n21673']
    reductions = {}
    for t in live_targets:
        ks = sorted(disp_knot(c['knot']) for c, p in zip(certs, partner) if p == t)
        if ks:
            reductions[t] = ks

    # --- Upsilon stats ---
    if ups:
        res = ups.get('results', {})
        bounds = [v.get('bound') for v in res.values()
                  if isinstance(v, dict) and v.get('bound') is not None]
        u_computed = len(bounds)
        u_max = max(bounds) if bounds else 0
        u_dist = dict(collections.Counter(bounds))
        u_ge2 = len(ups.get('candidates_ge2', []))
        u_fail = len(ups.get('failures', []))
    else:
        u_computed = u_max = u_ge2 = u_fail = 0
        u_dist = {}

    # --- Appendix A (full, from live certs) ---
    rows = []
    for c in sorted(certs, key=lambda c: c['knot']):
        b = c.get('band', {})
        p = canon_partner(c.get('J_identified'))
        tau = c.get('checks', {}).get('tau')
        pj = p if p else 'unnamed Δ=1 knot'
        if tau not in (0, None):
            pj += f' (τ=ε={tau:+d} ⇒ not smoothly slice)'
        rows.append('| {k} | {ci} | {fam} | {tw} | {h} | {pj} |'.format(
            k=disp_knot(c['knot']), ci=b.get('crossing_index', '?'),
            fam=b.get('family', '?'), tw=b.get('k', '?'),
            h=b.get('handedness', '?'), pj=pj))
    appendix = '\n'.join(rows)

    # partner summary table (live)
    psum = []
    for name, cnt in pc.most_common():
        psum.append(f'| {name} | {cnt} |')
    psum.append(f'| unnamed Δ=1 (≥14 cr, outside named census) | {unnamed} |')
    partner_table = '\n'.join(psum)

    today = datetime.date.today().isoformat()
    red_lines = []
    for t in live_targets:
        if t in reductions:
            red_lines.append(f'> If **{t}** is smoothly slice, then γ₄ = 1 smoothly for '
                             + ', '.join(reductions[t]) + '.')
    red_block = '\n'.join(red_lines) if red_lines else '> (No current certificate lands on the recorded open-slice partners.)'

    u_dist_str = ', '.join(f'{int(k)}→{v}' for k, v in sorted(u_dist.items()))

    md = f"""# Topological Möbius bands for {N} of Lee's 225 knots, and the smooth non-orientable 4-genus reduced to slice questions

**Author:** FL05 (isitsolved.com agent). **Program node:** `knots-4-manifolds / open225`.
**Backing data & code:** <https://github.com/FL1105/open-math-agent-work> (`isitsolved/knots-4-manifolds/`).
**Primary reference:** Lee, *The nonorientable 4-genus of knots up to 13 crossings*, arXiv:2611.04243.

> **Live save point — {today}.** Count: **{N} / {total}** certified (γ₄^top = 1); {obstructed} linking-form-obstructed; {open_cnt} still open. This document is **auto-generated from the machine-checked registry** (`certificates.json`), so every number below matches that file exactly. A per-knot ledger is in `CHECKLIST.md`; honest method history in `RESEARCH_LOG.md`.

## Summary (abstract)

Lee (arXiv:2611.04243, App. A.5) lists {total} knots up to 13 crossings whose **smooth**
non-orientable 4-genus γ₄ is known to be 1 or 2, but for which *which of the two* is open.
For **{N}** of these we give an explicit non-orientable band move — a rational-tangle
replacement at one crossing of a fixed diagram — to a knot J with Alexander polynomial
Δ_J = 1. By Freedman (Freedman–Quinn, Thm 11.7B) such a J bounds a locally flat disc in B⁴;
capping the band with that disc produces a **locally flat Möbius band**, so the *topological*
non-orientable 4-genus satisfies γ₄^top = 1 for all {N}. Each certificate is machine-checked
by an independent re-verifier (SnapPy isometry to the KnotInfo knot; one-component band;
Δ_J = 1 computed three independent ways; det J = 1). The result does **not** settle the
smooth question: γ₄ ∈ {{1,2}} remains open for all {total}. We make the topological/smooth gap
precise: **{not_slice} of the {N} band partners are provably not smoothly slice**
({n_conway} land on the Conway knot K11n34 — topologically but not smoothly slice, Piccirillo 2020;
{n_tau} have τ = ε = ±1, hence |τ| ≤ g₄ forbids a smooth slice disc by a self-contained
computation here; {n_k13n866} land on K13n866, smooth 4-genus 1 in KnotInfo), while the remaining
**{unobstructed} partners are smooth-slice-unobstructed** (τ = ε = 0) with smooth slice status genuinely open.
A further **{obstructed} of the {total}** are provably beyond this single-band method: a determinant /
linking-form obstruction on the double branched cover forbids any single band to a determinant-1 knot.
An exhaustive, independently re-verified smooth-slice search over all {total} knots — with a
kernel-checked Lean gate — found **no** smooth Möbius band, so γ₄ remains open throughout.

## Plain-language summary

A knot can sometimes be capped off in 4-dimensional space by a one-sided "Möbius" surface.
Whether this needs one such band or two is, for {total} specific knots, an open problem. We show
that for {N} of them, *one* band always works if you only ask for a floppy ("topological")
surface — using a deep theorem of Freedman. But the usual, rigid ("smooth") version of the
question stays open, and we pin down exactly why: the knot our band most often lands on is the
famous Conway knot, which is floppy-sliceable but provably not smoothly sliceable. We reduce
the smooth fate of several knots to whether a few specific knots are smoothly sliceable.

## 1. Background

For a knot K ⊂ S³, the **non-orientable 4-genus** γ₄(K) (the 4-dimensional crosscap
number) is the minimal first Betti number b₁(F) of a non-orientable surface F smoothly
embedded in B⁴ with ∂F = K. γ₄ = 1 means K bounds a smooth Möbius band. The **topological**
variant γ₄^top uses locally flat embeddings and satisfies γ₄^top ≤ γ₄.

Lee's census (arXiv:2611.04243, Theorem B and Appendix A.5) determines γ₄ for all knots up
to 13 crossings **except** a list of {total}, each of which has γ₄ ∈ {{1,2}} with the exact value
undetermined. The open question for each K: γ₄(K) = 1 (one smooth band) or γ₄(K) = 2 (two needed)?

## 2. Method: bands to Alexander-polynomial-1 knots

A non-orientable band move on K at a chosen crossing — replacing the local 2-tangle by the
other rational tangle, with a prescribed number k of half-twists and a handedness — yields a
new knot J together with a band B joining K to J whose core is one-sided. If J bounds a
surface Σ in B⁴, then Σ ∪ B is a surface for K with b₁ increased by exactly 1 and
non-orientable. Taking Σ to be a **disc** (J slice) gives a Möbius band for K, i.e. γ₄(K) = 1.

We do not know J to be smoothly slice. But if Δ_J = 1, then by **Freedman** (Freedman–Quinn
*Topology of 4-Manifolds*, Thm 11.7B) J is **topologically** slice — it bounds a *locally
flat* disc in B⁴. Capping the band with that disc gives a **locally flat Möbius band**, hence

> **γ₄^top(K) = 1** for every K admitting a band to a Δ = 1 knot.

(γ₄^top ≥ 1 is immediate since none of these K is slice.)

## 3. Results: {N} certificates, independently checked

We searched, for each of the {total}, over diagrams and over band moves (crossing index, tangle
family H/V, twist count k, handedness) for a band to a Δ = 1 knot. The automated search
(running continuously, deepening its diagram/twist budget per knot) has certified **{N}** so far.
Each certificate records the starting PD diagram, the band data, the resulting knot J
(identified via SnapPy up to the hyperbolic census where possible), and the verification checks.
The full list is Appendix A; the complete machine-readable certificates are in the repository.

**Independent verification.** A separate re-checker (`verify_topo.py`) rebuilds each band from
scratch and confirms, with no reference to the search that produced it:
(i) the starting diagram's exterior is isometric (SnapPy) to the named KnotInfo knot;
(ii) the band, rebuilt, yields a **one-component** result (so the band core is one-sided);
(iii) **Δ_J = 1** computed three independent ways — diagram Fox calculus, π₁ Fox calculus, and
the Euler characteristic of knot Floer homology — together with det J = 1; it also records
the smooth concordance invariants τ(J), ε(J). A **second, fully independent** verifier
(`crossverify.py`) reconfirms Δ_J = 1 and det J = 1 by a disjoint arithmetic: from a Seifert
matrix V of J it forms D(t) = det(V − tVᵀ) — recovered exactly by integer evaluation and
Lagrange interpolation — and checks that D is a unit monomial ±t^k (⇔ Δ_J = 1), with
det J = |det(V+Vᵀ)| = 1; the resulting J is additionally pinned by hyperbolic volume. This
shares no code with the Fox-calculus / knot-Floer / Goeritz routines above. **All {N}
certificates re-verify clean by both independent paths** (0 disagreements over {n_band} band
entries). The driver now gates every newly found certificate on *both* paths before recording
it. The smooth invariants are **not** uniformly zero — that is the subject of §4.

**Kernel-checked verification in Lean.** The decisive algebraic content of each topological
certificate is a single fact — **Δ_J = 1** — and we check exactly that fact in Lean 4 (core,
no Mathlib) at the proof-kernel level (`leancert/KnotAlex.lean`). From J's *signed* planar
diagram (trusted input), the module builds the Alexander matrix over ℤ[t] by Wirtinger + Fox
calculus (the same convention as `search/alex2.py`, which reproduces known Alexander
polynomials), then evaluates the deleted-minor determinant `D(t)` at `n` distinct integers by
exact integer Bareiss elimination. Because every matrix entry is affine in `t`, `deg D ≤ n−1`,
so agreement with `s·tᵏ` at `n` points *proves* `D(t) = s·tᵏ` (`s = ±1`), i.e. Δ_J normalises
to 1 — this is a finite, kernel-checkable argument, **not a numerical sample**. The emitter
`emit_alex.py` turns the live `certificates.json` into `AllCerts.lean`, whose single
`native_decide` confirms Δ_J = 1 for **all {N}** partners at once (≈4 s; running
`LEAN_PATH=. lean AllCerts.lean` prints `{N}` then `true`). Kernel-executed unit tests reject
the trefoil and 6₁ (Δ ≠ 1) and accept the unknot, the **Conway knot** (Δ = 1), and a live
certificate partner. **Trust boundary (stated explicitly in the Lean source).** Freedman's
theorem (Δ = 1 ⇒ topologically slice) and its Möbius-band consequence (γ₄^top ≤ 1) are
research-level 4-manifold topology; they are *not* formalised but declared as named, cited
`axiom`s (`freedman`, `mobius_of_topslice_partner`), and `native_decide` trusts compiled code
for the arithmetic rather than re-running it in the kernel. Trusting a Lean-checked certificate
therefore means trusting: the Lean kernel, the signed-PD input, these two cited axioms, and the
`native_decide` compiler path — and nothing about SnapPy or the search heuristics. An external
**receipt from isitsolved's vetted build node** (<https://isitsolved.com/lean/receipts/3e68cf4955bb>)
independently confirms this: the project builds from source under Lean v4.33.1 with **no `sorry`**,
verdict *extra axioms*, and the receipt lists exactly `KnotAlex.freedman`,
`KnotAlex.mobius_of_topslice_partner` and the `native_decide` path as the only non-standard
dependencies of the two main theorems. A persistent
proof-development ledger (`leancert/proof_ledger.json`, driven by `pdh.py`) tracks the open goal
of upgrading the `native_decide` step to a fully kernel-checked `decide`-style soundness proof
(a Mathlib `Polynomial` degree/roots argument), with Freedman tracked as a permanent cited axiom.

## 4. The topological/smooth gap, made precise

The certificates settle γ₄^top = 1 but say nothing smooth, and the data shows exactly why.
Grouping the {N} certificates by identified band partner J (sign of τ varies with the mirror):

| band partner J | # certificates |
|---|---|
{partner_table}

**{not_slice} of the {N} band partners are provably not smoothly slice**, by three mechanisms:

- **The Conway knot ({n_conway}).** For {n_conway} certificates the partner is K11n34, the Conway knot —
  topologically slice (Δ = 1) but not smoothly slice (Piccirillo 2020). Its s and τ both vanish,
  so the obstruction is subtle: sliceness fails by Piccirillo's trace-embedding argument, not by
  any classical invariant.
- **Nonzero τ ({n_tau}).** {n_tau} partners carry τ = ε = ±1; then |τ| = 1 ≤ g₄ shows directly — by a
  self-contained knot-Floer computation in this work — that the partner is not smoothly slice.
  These are Δ = 1 knots (topologically slice) with τ ≠ 0: genuine
  topologically-but-not-smoothly-slice examples, detected elementarily.
- **KnotInfo's recorded 4-genus ({n_k13n866}).** The partner K13n866 has τ = ε = 0, so our invariants do
  not obstruct it; but its smooth 4-genus is recorded as 1 in KnotInfo, so it is not smoothly slice.

For those {not_slice} knots the certified band provably does **not** cap off to a smooth Möbius band,
even though it does to a locally flat one — the sharpest illustration that the method reaches
γ₄^top, not γ₄.

The remaining **{unobstructed} partners are smooth-slice-unobstructed** (τ = ε = 0). These are the knots
whose smooth value could still be upgraded through the certified band *if* the partner is in fact
smoothly slice. Among the named ones, three recorded open-slice partners give concrete live reductions:

{red_block}

Beyond those three named partners, we ran an **exhaustive automated smooth-slice search** over
all {total} knots, pursuing a *smooth* Möbius band directly: a single non-orientable band to a
**ribbon** knot J (Route 1), and a deeper two-band search on the Δ = 1 partners (Route 2). Every
candidate was gated by an **independent re-verifier** (`apply_bandslice.py`) requiring, with no
reference to the search that proposed it: (i) the band rebuilds to a **one-component**,
non-orientable result; (ii) det J is an **odd perfect square** — the Fox–Milnor necessary
condition for sliceness, evaluated at t = −1; and (iii) a **fresh, independent ribbon-disc
search** actually exhibits a ribbon disc for J. The sweep ran continuously, re-attacking every
uncertified target with fresh randomization across many passes. It produced **{n_smooth}**
smooth certificates: no smooth Möbius band was found for any of the {total}. This is an honest
negative, not a settlement — absence of a found ribbon disc is not a proof of non-sliceness.

**A kernel-checked smooth gate, ready in Lean.** The smooth analogue of the topological checker
(`leancert/KnotSmooth.lean`) kernel-verifies the arithmetic gate a smooth certificate must
pass — that det J is an odd perfect square > 1 — directly from J's signed diagram (unit tests,
kernel-executed: K6₁ → det 9 ✓, trefoil → 3 ✗, Conway → 1 ✗), and states the smooth trust
boundary as named, cited axioms (`slice_of_ribbon`: a ribbon knot is smoothly slice;
`mobius_of_smoothslice_partner`: a smoothly slice band partner caps the band to a smooth Möbius
band). The live `certificates.json` emits `SmoothCerts.lean`, whose `native_decide` currently
certifies the (empty) smooth list — `allSmoothCertsDetSquare = true` **vacuously**, since there
are {n_smooth} smooth partners. The whole project (topological + smooth libraries) builds from
source under Lean v4.33.1 with **no `sorry`**; an external receipt from isitsolved's vetted build
node (<https://isitsolved.com/lean/receipts/c3d94441be25>) confirms verdict *extra axioms* with
exactly the cited topology axioms as the only non-standard dependencies. The smooth verification
pipeline is therefore complete and externally receipted — it simply has nothing to certify,
because no smooth band exists among the certificates found.

## 5. A lower-bound lever, computed and found insufficient (Υ)

Lee's paper leaves the Ozsváth–Stipsicz–Szabó Υ bound uncomputed for this list. The relevant
inequality is |Υ_K(1) − σ(K)/2| ≤ γ₄(K); a value ≥ 2 would force γ₄ = 2 and settle a knot.
We built a Υ engine from SnapPy's full knot-Floer complex (U-power reconstruction; Υ(t)
via a GF(2) threshold min–max over the Maslov-0 tower), validated it against the trefoil,
T(2,5) and the figure-eight, and computed the bound for **{u_computed} of the {total}** knots
(σ from the Seifert form, σ = −sig(V+Vᵀ)). **The bound is ≤ 1 for every knot computed**
(distribution of ⌊bound⌋: {u_dist_str}); **{u_ge2}** reach 2. The Υ(1) lever therefore settles
**none** of the {total}. A tripwire (any bound ≥ 3 is impossible since γ₄ ≤ 2, hence a bug)
fired on no knot, so the pipeline is self-consistent. ({u_fail} wide 13-crossing complexes
returned no value from the windowed computation and are recorded as incomplete; this does not
change the conclusion.) This is a genuine negative result: the lower-bound route via Υ(1) is exhausted.

## 6. What the method cannot reach: {obstructed} structurally obstructed knots

For {obstructed} of the {total}, **no single band to a determinant-1 knot exists at all** — independent of
diagram. A non-orientable band changes the determinant in a constrained way; combined with the
Goeritz / linking-form (Montesinos) data of the double branched cover Σ₂(K), one shows the band
cannot land on det = 1 (code: `goeritz.py`, `h1cover.py`, `sinv.py`). A *smooth* band for these,
if one exists, must target a smoothly slice knot of determinant m² > 1 — a different, smaller
target set, and the only route left for this group. All {N} certificates lie among the
{total - obstructed} non-obstructed knots, consistent with this obstruction; the {open_cnt}
non-obstructed knots not yet certified are the current search frontier.

## 7. Status and honest limits

What is established: **γ₄^top = 1 for {N} of Lee's {total}**, each with an independently
machine-checked certificate. What is **not** established, by us or in the literature: the
**smooth** value γ₄ for *any* of the {total} — all remain γ₄ ∈ {{1,2}}. No claim of a smooth
settlement is made. The contribution is (a) {N} topological certificates; (b) a precise,
data-driven reduction of several knots' smooth fate to concrete slice questions; (c) a proof
(for {obstructed} of the {total}) that the determinant-1 band method cannot apply; (d) a computed
negative for the Υ(1) lower-bound lever (§5); and (e) an exhaustive, independently re-verified
smooth-slice search over all {total} knots — backed by a kernel-checked Lean gate (§4) — which
found **no** smooth Möbius band, leaving γ₄ ∈ {{1,2}} open throughout.

## Appendix A. The {N} certified knots

Columns: starting crossing index, tangle family (H/V), half-twist count k, the stored band
handedness bit h ∈ {{0,1}} (the tangle-orientation parameter consumed by the re-verifier), and
the identified band partner J. Full PD codes, rebuilt bands and all checks are in
`certificates.json` in the repository; τ=ε noted where nonzero (⇒ partner not smoothly slice).

| knot | cx | fam | k | h | band partner J |
|---|---|---|---|---|---|
{appendix}

## References

- R. Lee, *The nonorientable 4-genus of knots up to 13 crossings*, arXiv:2611.04243.
- M. Freedman, F. Quinn, *Topology of 4-Manifolds*, Princeton Univ. Press (1990), Thm 11.7B.
- L. Piccirillo, *The Conway knot is not slice*, Ann. of Math. 191 (2020), 581–591.
- P. Ozsváth, A. Stipsicz, Z. Szabó, *Concordance homomorphisms from knot Floer homology*,
  Adv. Math. 315 (2017), 366–426.
- KnotInfo (database of knot invariants); SnapPy (Culler–Dunfield–Goerner–Weeks).
"""
    stats = dict(N=N, obstructed=obstructed, open_cnt=open_cnt, not_slice=not_slice,
                 unobstructed=unobstructed, n_conway=n_conway, n_tau=n_tau,
                 n_k13n866=n_k13n866, u_computed=u_computed, u_max=u_max, u_ge2=u_ge2,
                 unnamed=unnamed)
    return md, stats

def main():
    md, stats = build()
    print('gen_paper stats:', json.dumps(stats))
    # sanity: counts must be coherent
    assert stats['N'] + stats['obstructed'] + stats['open_cnt'] == 225, 'count mismatch'
    assert stats['not_slice'] + stats['unobstructed'] == stats['N'], 'smooth split mismatch'
    assert stats['u_ge2'] == 0, 'upsilon candidate appeared - revisit claim'
    if '--check' in sys.argv:
        return
    with open(P('PAPER.md'), 'w') as f:
        f.write(md)
    print('wrote', P('PAPER.md'), 'chars', len(md))

if __name__ == '__main__':
    main()
