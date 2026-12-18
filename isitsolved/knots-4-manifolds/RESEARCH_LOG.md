# Research log — Lee's 225 nonorientable 4-genus

A curated record of what we are doing, what is settled, and what has been tried and did not work.
Companion to `BUILD_QUEUE.md` (the forward plan) and `CHECKLIST.md` (the per-knot ledger).
Authoritative machine data: `certificates.json`, `knots_db.json`, `upsilon_225.json`.

## The problem
Lee (arXiv:2611.04243) determined the nonorientable 4-genus γ₄ for all prime knots ≤13 crossings
except **225**, which sit in the range **[1, 2]** (smooth γ₄ undetermined). Of these, 224 have
linking-form Witt bound h_λ = 1. None is smoothly slice.

## What we contribute (and the exact logic)
**Topological upper bound via a band.** A nonorientable band from a knot K to a partner J with
Alexander polynomial Δ_J = 1 makes J *topologically slice* (Freedman), so K bounds a locally flat
Möbius band in B⁴ ⟹ **γ₄^top(K) = 1**. We search for such bands and **independently re-verify**
every hit (`verify_topo.py`, a separate code path) before it is recorded.

- **Certified: 85 / 225** (γ₄^top = 1). See CHECKLIST.md / certificates.json.
- Most share a few Δ=1 partners; the largest group bands to the **Conway knot 11n34**
  (topologically slice, but famously *not* smoothly slice — Piccirillo 2020).

## The three groups
| group | count | meaning |
|---|---:|---|
| certified | 85 | γ₄^top = 1 proven (topological Möbius band) |
| obstructed_open | 49 | linking-form metabolizer obstructs a band to ANY det-1 knot — our main method cannot reach these |
| open | 91 | frontier; the search is still looking for a band |

## Methods tried

### Works ✓
- **Band → Δ=1 partner → Freedman** (topological). The engine. 85 certs, each re-verified.
  Driver runs it continuously, escalating search depth `2500/6 → 6000/7 → 12000/8 → 20000/9 → 32000/10`.

### Searched hard, found nothing ✗
- **Smooth ribbon-upgrade of the stored partner J** (`smooth178.py`): for a certified K→J, if J is
  smoothly slice (ribbon) then K bounds a *smooth* Möbius band (γ₄ = 1 smoothly). **1,275 ribbon
  tests, 0 hits** — the partners are provably non-ribbon (Conway knot, etc.). Exhausted at current params.
- **Band_slice on the 49 obstructed** (ribbon partner via a different route): 0 hits at `300/6`;
  re-running deeper at `600/8` (long shot — same method).

### Computed, insufficient (honest negative) ✗
- **υ (upsilon) lower bound** `|Υ(1) − σ/2| ≤ γ₄` — the bound Lee explicitly left uncomputed.
  We built and **validated** a Υ_K(t) engine (`upsilon.py`): trefoil/T(2,5)/fig-8 match closed
  forms; 15 alternating knots (crossings 5–13) all give 0. Ran it over the 225 (`upsilon_225.json`):
  **max bound = 1 — it settles NONE of the open knots.** Correctness tripwire (any bound ≥ 3 is
  impossible since all 225 have γ₄ ≤ 2) never fired. 219/225 computed; 5 incomplete (windowed-
  computation edge case on wide 13n complexes). **Conclusion: this lever is exhausted** — which is
  exactly why Lee didn't use it.

### Deprioritized (likely subsumed)
- **Batson d-invariant bound**: Lee already used Heegaard-Floer correction terms (d-invariants of the
  double branched cover) across these knots and got only ≥1, so Batson's combination is very likely
  subsumed and would also give ≤1. Not pursued unless a cheap check is warranted.

## Current frontier / where progress will come from
With the standard lower-bound levers exhausted on these knots, **more *solved* knots will come from
finding more topological bands** — deeper and smarter band search on the 91 open (and, by luck, the
49 via the deeper ribbon pass). The autonomous driver pursues this at zero model-token cost.

## Dead-end honesty
These 225 are the residual *hard* cases precisely because every standard invariant is weak on them.
No claim of γ₄ = 2 for any of them is made here — that would require a lower bound we do not have.
Nothing is recorded as settled unless an independent verifier confirms it.

## 2026-12-15 — γ₄ = 2 confirmed a research wall (Lee's paper, read directly)

Read Lee et al., *Smooth and Topological Nonorientable Four-Genera of Low-Crossing Knots*
(arXiv:2611.04243) directly, to test whether the 49 linking-form-obstructed knots (or any of the
225) can be rigorously raised to γ₄ = 2. Findings that bound what is achievable:
- Their lower bound is the **linking-form Witt-level bound h_λ** (Thm 2.1: h_λ ≤ γ₄^top ≤ γ₄).
  **224 of the 225 have h_λ = 1** (§3.4); the last (13n3505) has smooth γ₄ = 1 in KnotInfo. So the
  linking-form bound is *fully computed and equals 1* for these — not a gap we can close by re-running it.
- Their **Donaldson / Goeritz definite-form obstruction** (Prop 2.7) is already applied in the paper
  and **settles none of the 225** ("definite checkerboard surfaces settle 64 non-alternating knots,
  none of them in the 225"). It does not bite for our knots either.
- The only stronger obstruction needs **d-invariant correction terms the authors state they "cannot
  compute"** for the relevant non-alternating knots — a genuine research wall, not an engineering gap.

**Consequence:** upgrading any of the 225 (the 49 obstructed included) to γ₄ = 2 is NOT available
from classical or computable Heegaard-Floer obstructions. Claiming it would be overclaiming. The only
realistic smooth route remains **direction A**: a non-orientable band to a smoothly-slice / ribbon
knot ⟹ γ₄ = 1 smoothly.

### Direction A made faster (lossless) — `band_slice.py`
Each det-square band candidate J is now pre-filtered by **signature σ(J) = 0** (a concordance
invariant, necessary for smooth sliceness) before the expensive ribbon search. Exact congruence
diagonalization (Sylvester), validated against known signatures (3_1, 5_1, 5_2, 8_19 nonzero; slice
4_1, 6_1, 9_46 zero). Lossless: a σ = 0 partner is always kept, and on any computation failure the
candidate is kept, so no genuine ribbon partner is ever skipped — only dead candidates are pruned.

### Verification integrity
`crossverify.json` had drifted to 86 while `certificates.json` held 88 (two newest certs not yet in
the aggregate). Re-ran the full independent Seifert-path re-verification over all 88: 134 band
entries, **0 failed, 0 errored**. Added `search/xverify_sync.py` (incremental) and wired it into the
driver so the cross-verification file stays in exact step with the certificate list every window.

_Last updated: 2026-12-15 by the autonomous run (count integrity + Lee-paper reading + band_slice σ-filter)._

## 2026-12-16 — Multi-method SMOOTH attack + topo breadth up (looping, bounded)
Direction shift (user priority): maximize the chance of a *smooth* gamma_4 = 1 (a genuinely new
result), attacked from multiple independent angles at once, while keeping every lane looping so
usage stays bounded. Topo lane is near its mathematical wall (93 certified; linking-form ceiling),
so compute is rebalanced toward smooth.

Driver (driver_auto.sh):
- Per-knot cap TOPO_MAXSEC 90 -> 300 (the real throttle: the old 90s truncated each knot's search;
  every recent attempt clustered at 90s). Topo ladder ceiling extended 40000/8 -> 40000/10 -> 60000/12.
- Core rebalance 3 topo + 1 smooth  ->  2 topo + 2 smooth (both smooth lanes loop; topo still loops
  with raised breadth).

Smooth lane A (band_slice.py): now attacks each det-square sigma=0 candidate J with BOTH the 1-band
(ribbon_twisted) AND the 2-band (ribbon_two) engine — previously only 1-band ran in the loop. Done
markers made per-pass (BS_PASS) so the lane re-attacks with fresh seeds each window instead of idling
after one sweep (it had effectively stopped after a single pass over all 225).

Smooth lane B (NEW, smoothup_lane.py + apply_smoothupgrade.py) — Route 2, the high-leverage angle:
every topo-certified K bounds a non-orientable band to a Delta=1 partner J (topologically slice by
Freedman). If such a J is also SMOOTHLY slice (ribbon), K bounds a smooth Moebius band => smooth
gamma_4(K)=1. The Delta=1 partners' smooth slice status is OPEN in KnotInfo (the "live candidates"),
so a deep two-band ribbon search is poured into them. Partners are grouped BY KNOT TYPE (name or
geometric signature), so one ribbon disc upgrades every K sharing that J at once; partners proven
not slice (Conway K11n34 and the other knotinfo_slice.json not_slice set) are skipped. Focus set:
48 groups covering 59 certified knots (the Conway-shared 22 and other proven-not-slice excluded).
Verification is INDEPENDENT and separate from the battle-tested apply_bandslice gate: rebuild the
band -> one-component J, then reconstruct a ribbon disc for J from fresh seeds (both engines). Only
then is the knot's certificate upgraded in place with gamma4_smooth=1. No existing verification is
weakened; search tuning cannot mis-certify because every hit is independently re-proven.
Validated: sh -n / py_compile all; no-op apply leaves certificates.json byte-identical; grouping and
not-slice skip confirmed; all 4 lanes relaunched and confirmed at ~99% CPU. No smooth cert claimed
yet — this is the search infrastructure to give one a real shot.

## 2026-12-17 — Lower-bound direction: Batson / Golla–Marengon γ₄≥2 lane (verified theory)

The pipeline is structurally one-sided: it only ever certifies γ₄^top=1 (Möbius-band upper
bounds). Any of Lee's 225 whose true nonorientable 4-genus is **2** can never receive such a
cert and sits "open" forever, also wasting topo-search CPU. The db confirms nonor_lower=1 for
all 225 and batson_bound never computed.

Verified the exact lower-bound theorems against the source PDFs (σ = Murasugi signature,
Batson's σ(right trefoil T(2,3)) = −2; same convention as the project's stored σ, which already
matches the OSS bound it computes):

- (1.1) Batson 2014 (arXiv:1204.1985, Thm 1):   γ₄(K) ≥ | σ(K)/2 − d(S³₋₁(K)) |
- (1.2) Ozsváth–Stipsicz–Szabó (IMRN 2017):      γ₄(K) ≥ | σ(K)/2 − υ(K) |   ← the project's existing upsilon_bound ✓
- (1.3) Golla–Marengon (arXiv:1607.08117, Thm 1.1): γ₄(K) ≥ | σ(K)/2 − φ(K) |,
        φ(K) = min_{m≥0} { m + 2·V_m(K̄) },  K̄ = mirror of K,  V_m = Ni–Wu/Rasmussen invariants.
  Identity: d(S³₋₁(K)) = 2·V₀(K̄), so (1.3) ≥ (1.1) ≥ nothing-from-σ-alone.

Caveat (GM Prop 6.2): for alternating / quasi-alternating / L-space knots all three bounds
COINCIDE with OSS (1.2). Since the project already computes (1.2) and it is 0 for every residual
knot (e.g. the high-|σ| open knots 12n764 σ=−6, 13n3307 σ=−4, 13a4147 σ=+4 all have υ=σ/2 exactly),
the ONLY knots that can gain are **non-alternating** ones where V_m(K̄) breaks the υ=σ/2 cancellation.
13a4147 is alternating → excluded; 12n764, 13n3307 and other n-knots are the real candidates.

Computational target: V_m(K̄) from CFK∞ of the mirror (same SnapPy complex upsilon.py already
extracts). V_m = −d(A_m^+)/2 where A_m^+ = C{max(i,j−m)≥0}; tower-bottom-grading method over F₂.
Integrity gate (NOT weakened): a γ₄=2 settlement (nonor_lower→2) requires the V_m module to pass a
selftest oracle (L-space torsion-coefficient formula + known V₀ of torus knots + mirror sanity),
plus independent re-verification, plus user sign-off before any site/db write — same standard as
the Υ code. Build in progress in search/batson_bound.py.

### Status update (same day): V_m validated, bound application BLOCKED on convention

- search/batson_bound.py: V_m(K) via CFK^inf (method A) is VALIDATED — `python3 batson_bound.py
  selftest` passes: V0 = 1,1,2 for T(2,3),T(2,5),T(2,7) (agreeing with the L-space torsion-coeff
  oracle), V0(mirror trefoil)=0, V0(fig-8)=0, V_m monotone decreasing to 0. This piece is trustworthy.
- BLOCKER: the Batson bound value |σ/2 − d(S³₋₁(K))| with d(S³₋₁(K))=2V0(Kbar) gives an IMPOSSIBLE
  value of 3 for the positive T(2,7) (which bounds a Möbius band ⇒ γ₄=1). The two surgery identities
  d(S³₊₁(K))=−2V0(K), d(S³₋₁(K))=2V0(Kbar) are verified on the trefoil (give 0,−2 correctly), yet the
  combined bound violates γ₄≥bound for one chirality of each T(2,n). So the σ-sign / chirality
  pairing in the inequality is not yet correctly reproduced. No γ₄=2 claim is made. bounds_for is
  marked UNVALIDATED.
- TO RESOLVE (next): compute d(S³₋₁) directly and independently (not via the V0 shortcut) for
  T(2,7) to find its true value; confirm the σ convention Batson uses vs the project's stored σ;
  then require a bound-level selftest (bound ≤ γ₄ for both chiralities of T(2,3/5/7/9) and a knot
  with known γ₄=2, e.g. from Jabuka–Kelly / Allen tables) BEFORE raising any nonor_lower to 2.
- Durable gain regardless: exact theorems recorded; a validated V_m/V0 computation now exists in-repo
  (reusable for τ/ν⁺/φ and smooth-slice obstructions too).

### 2026-12-18 — RESOLVED: the bug was `|·|`; GM/Batson settle NONE of the residuals (verified)

Convention pinned directly from the source PDFs (batson.txt / gm.txt):
- Batson Thm 1 and Golla–Marengon Thm 1.1 are **signed** inequalities, NOT absolute values:
  γ₄(K) ≥ σ(K)/2 − d(S³₋₁(K))  and  γ₄(K) ≥ σ(K)/2 − φ(K),  φ(K)=min_{m≥0}{m+2V_m(K̄)}.
  The earlier `|σ/2 − …|` was the error — it manufactured the impossible 3 for T(2,7).
- Correct use: since γ₄(K)=γ₄(K̄), apply the signed bound to both chiralities and take the max:
  γ₄(K) ≥ max( σ/2 − φ(K),  −σ/2 − φ(K̄) ),  φ(K̄)=min_m{m+2V_m(K)}.
- Sign is now locked by a bound-level selftest (`batson_bound.py selftest`, PASSES): for the
  positive torus knots T(2,3/5/7) the signed max is EXACTLY 0 (was 3 under the bug); fig-8 → 0.
  A flipped σ sign would give +1/+2/+3 and fail the assertions.

**Negative result (verified).** Swept the GM bound over every open knot using stored σ and
CFK-computed V_m of K and its mirror. The max-over-chirality signed bound is ≤ 0 for ALL of them —
non-alternating and alternating alike. HITS(gm≥2) = ∅. No knot is settled to γ₄=2 by Batson/GM.
Reason: a settlement needs |σ|≥4 AND the opposite chirality's φ to vanish; for every open knot
with |σ|∈{4,6} (12n764, 13n3307, 13a4147, 13n4385, 13n4818, 13n4888) the opposite-chirality φ
exactly consumes the σ/2 headroom (e.g. the σ=−6 knots have φ(K̄)=3 ⇒ term = 0). 13a4147
(alternating) gives 0, consistent with GM Prop 6.2 (= OSS there). 13n4104 has |σ|=2 ⇒ bound ≤ 1
by the triangle inequality irrespective of φ (the one truncation-error knot; cannot settle 2).

Consequences:
- The Batson/GM avenue to the γ₄=2 side is definitively closed for Lee's 225; any residual that is
  truly 2 needs a different obstruction (e.g. a stronger d-invariant / Γ-set argument, or the
  n-twisted double-branched-cover bounds). No knot may be pruned as "truly 2".
- search/batson_bound.py is now CORRECT and validated (signed max-over-chirality); kept as reusable
  infrastructure (V_m, V₀, φ, ν⁺ from CFK^∞). It still writes nothing; it only computes.
- No certificate, db field, or site record is changed by this finding (it settles nothing). The
  topological and smooth γ₄=1 search continues unchanged on all open knots.

### Improvement backlog (hourly scan, 2026-12-18) — ideas, not yet implemented
- [smooth, high value] band_slice near-miss logging: when a nonorientable band gives J with Δ_J=1
  but ribbon is unconfirmed, append J's PD + band data to smooth_nearmiss.jsonl. Lets a focused
  ribbon search (symmetric-union / fusion-number-1 presentations) target only those J. Pure logging,
  zero risk to verification. Worth doing next cycle if band_slice exposes the J candidate cleanly.
- [topo throughput] rank open knots by "closest miss" (best band genus / smallest |Δ_J|−1 reached so
  far) and bias compute toward near-certifiable knots instead of pure round-robin. Needs a small
  instrumentation field in topo_escalate output; search-only, no verification change.

### 2026-12-18 — Lean certificate checker (foundation) added under leancert/
User asked for a Lean-backed way to "100% know what's verified", especially for smooth bands.
Built KnotCert.lean (Lean 4 core, no Mathlib): a kernel-checked checker for the combinatorial core
of a γ₄=1 certificate — (1) the band move K→J is correct, (2) J reduces to the unlink via a recorded
trace of type-preserving diagram moves. The deep topology (Freedman; ribbon⇒slice⇒Möbius band) is
stated as explicit CITED axioms, not formalized — the trust base is {Lean kernel + the small Move
semantics + those axioms}, not SnapPy or the search. Sound move subset implemented and unit-tested
by native_decide (R1 hardened against component-dropping, loopify, dropLoop, relabel, band); a full
hand certificate passes `valid` end-to-end, and bogus/degenerate moves are rejected. NOT yet done:
sound Reidemeister II/III on PD (omitted rather than shipped unsound), and a Python trace-emitter —
both required before the 96 live certs or a real ribbon witness can be checked. See leancert/README.md.

### 2026-12-18 — Lean ALGEBRA track: Δ_J=1 machine-verified for all 96 live certs
Added leancert/KnotAlex.lean (core Lean 4, no Mathlib): computes the Alexander polynomial of a
knot from its signed PD (Wirtinger + Fox calculus, same convention as search/alex2.py) and checks
Δ=1 by a sound integer-only argument — D(t)=det(minor) has degree ≤ n−1, evaluate at n integer
points by exact Bareiss; matching s·t^k at n points proves D=s·t^k ⇒ Δ normalises to 1. Freedman +
Möbius-band step are cited axioms. Unit tests (native_decide): trefoil, 6_1 rejected; unknot,
Conway knot (Δ=1), and a real cert partner accepted. emit_alex.py generates AllCerts.lean from the
live certificates.json; one native_decide checks ALL 96 partners => length 96, all deltaIsOne=true
(~4 s). So the Lean kernel now independently confirms the algebraic core of every topological cert.
Remaining: sound R2/R3 + ribbon-trace emitter (for smooth certs), and an optional Mathlib layer to
*prove* the move/alexander meta-theorems rather than just check instances.

## 2026-12-18 — Ladder certificate loop + bound-progress map

Set up a ladder analogue of the knots loop: continuous exact re-verification of our held
ladder certificates plus a unified "bounds we're closing" visualization.

- **search/ladder_status.py** — each driver window it pulls authoritative standings from the
  board (`/api/ladders` + per-ladder entries), exactly re-verifies our held certificates in
  container, and emits `ladders_data.json` (baseline / current / goal / gap / progress + a small
  per-ladder history). Autocorrelation is re-squared exactly with FLINT (`2N·max(v∗v)/S²`,
  cached by cert sha256) and must reproduce our board value; c1 is confirmed accepted by the
  site's exact checker. Read + verify only — it never submits. `selftest` passes.
- **ladders.html** — map of all 15 tracked ladders. Two races we currently lead with exact,
  machine-checked certificates are shown with an interval bar (literature baseline → proven
  goal) and our verified marker + remaining gap + % closed; Ramsey R(5,5)/R(4,6)/R(3,10)/R(3,11)
  and the kissing number are shown as best-known vs proven bound; open constructions and
  bounties below. Served live from the `knots-live` branch (driver-refreshed each window),
  with an embedded offline fallback; also published as a claude.ai artifact snapshot.
- **driver_auto.sh** (repo + scratchpad in sync) — `commit_dashboard` now refreshes, secret-scans
  and commits `ladders_data.json` + `ladders.html` each window alongside the knots data.

Current standings (both FL05 #1, exactly verified):
- autocorrelation C₁ (min): **1.502743478425058** vs rival brbrk97 1.50274348624304; goal (certified
  lower bound, Kim–Pilanci) 1.2937. The gain over the Atris baseline is ~8.3e-9 of a 0.21 interval.
- Fourier 𝒞(1) (max): **1.1465108308** vs rival brbrk97 1.1465108170; goal (upper bound, CMQR 2024)
  1.14731 — ~2.3% of the baseline→upper gap closed.

Not expanded: heavy optimizers (autocorrelation L-BFGS, heilbronn basin-hopping) stay in the
existing niced `ladder_loop.sh`; heilbronn is a confirmed clean negative across n=10..16, so the
loop's value here is honest re-verification + the live map, not more restarts.

## 2026-12-18 — plateau idea (topological lane at 96, 8h flat at level 60000/12)
Single-band topological search is near its ceiling (49 knots provably single-band-obstructed).
Untried, testable direction: a **two-band topological lane** — the topological analogue of
smoothup_lane's deep two-band ribbon search. Instead of one nonorientable band to a Δ=1 partner,
search sequences of TWO band moves whose end knot J has Δ_J=1; Freedman still gives a locally flat
Möbius band for the original K (b₁ rises by 1 per nonorientable band, so parity/one-sidedness must
be tracked). This can reach plateau'd knots that no single band sends to a Δ=1 knot. Implement as a
search-only lane feeding the same independent re-verifier (verify_topo.py) — never a new axiom.
Not implemented this cycle (would need a one-core budget; cores currently better spent on the two
SMOOTH lanes, which alone can settle the actual desk-task question).
- (2026-12-18) All 4 cores now on smooth; with 3x band_slice budget, consider deeper per-target ribbon-partner search (raise band_slice ndiag/kmax) — test coverage-vs-depth before deploying, keep every hit independently re-verified.
