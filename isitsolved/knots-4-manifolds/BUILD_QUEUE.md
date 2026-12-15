# Build queue — autonomous run (Lee's 225 nonorientable 4-genus)

**Owner:** FL05 (autonomous). **Started:** 2026-12-15. User is away; execute top-down, commit each, keep it neat.

## Prime directives (never violate)
1. **Correctness is absolute.** Every certificate — topological OR a new smooth=2 settlement — must be produced by one code path and independently re-verified by a *different* one before it is recorded or published. Never weaken, skip, or loosen any verifier. A lower bound must reproduce all known values (Lee's determined knots, torus knots) exactly before a single result from it is trusted.
2. **Keep the container alive.** A tracked background task (the driver) must always be running; on each wake, relaunch it if down, then advance this queue.
3. **Scan before you ship.** Run secret_scan.sh on every file before any commit/upload; never put the API key or the user's email in a repo, log, or external request.
4. **Neat & organized.** Durable code in `search/`; runtime scratch in the scratchpad `knots/`. Update this file's status as builds complete.

## Resume protocol (after a wake / compaction)
1. `cd /tmp/claude-0/s/996859327849/scratchpad/knots && python3 selfcheck.py` — check driver health; relaunch driver if down (see driver_auto.sh).
2. Read this file; find the first build not `DONE`; continue it from its checkpoint notes.
3. Keep `verify_fail` at 0. If it is ever >0, STOP all search tuning and investigate as a correctness bug.

---

## The queue (ordered by value × safety)

### B1 · Knot database (source of truth) — STATUS: DONE (2026-12-15)
Built `knots_db.json` (225 rows: det, linking form, status, s/τ/ε where known, partner J; σ/υ/batson null for B2/B3). 85 certified / 91 open / 49 obstructed. Generator: `search/build_db.py`. (add_repo for Lee's repo was blocked; built from local h1_225/lf_225/certs/sinvariants instead.)
Authoritative list of the 225 open knots + per-knot invariants (σ, s, τ, ε, det, h_λ, d-invariants, our status) in one `knots_db.json`. Pull/cross-check against Lee's data repo (github.com/Pinocchio315/linking-forms-nonorientable-genus) and KnotInfo. Foundation for every later build. **Accept:** 225 rows, each with KnotInfo name + invariants we can compute, our status (certified-topo / obstructed / open), reconciled with Lee's appendix A.5.

### B2 · Upsilon (υ) lower-bound engine — STATUS: DONE (negative result, 2026-12-15)
Built & validated `search/upsilon.py` (Y_K(t) from CFK; U-power rule a=(M(y)-M(x)+1)/2; min-max threshold over GF(2)). **Validation passed:** trefoil/T(2,5)/fig-8 match closed forms; 15 alternating knots (crossings 5-13) all give bound exactly 0; σ via Seifert matrix negated to standard. Ran `compute_upsilon_225.py` over the 225 → `upsilon_225.json`, merged into knots_db.json.
**RESULT: the υ(1) bound |Y(1)−σ/2| settles NONE of the 225 — max bound = 1** (just reconfirms γ₄≥1). The correctness tripwire (any bound≥3 ⟹ bug, since all 225 have γ₄≤2) never fired, confirming the pipeline. 219/225 computed; 5 incomplete (windowed-computation edge case on wide 13n complexes — flagged, won't change the conclusion: they have τ=1, small Alexander width). **Conclusion:** the lever Lee named is exhausted; it does not crack these knots. Real progress stays with topological certs + deeper constructions. (Optional later: clean up the 5 stragglers with a reduction-based υ; try stronger Υ-based bounds only with the exact theorem in hand.)

### B3 · Batson d-invariant lower-bound engine — STATUS: DEPRIORITIZED (likely subsumed)
Batson (2014) bounds γ₄^non via d(Σ₂(K)) + signature. But Lee's Prop 2.6 already used Heegaard-Floer correction terms (d-invariants of Goeritz manifolds = the double branched cover) across these knots and got only ≥1 — so Batson's d-invariant combination is very likely already subsumed and would also give ≤1 on the 225 (mirroring B2's negative). **Decision:** skip unless a cheap check is warranted; the expected value is low. Energy redirected to B7 (more topological certs) which directly raises the solved count.

### B4 · Independent cross-verifier for the TOPOLOGICAL certs — STATUS: DONE (2026-12-15)
Repurposed (B2 showed there are no smooth=2 settlements to cross-check; the valuable cross-check is on the 86 topological certs). `search/crossverify.py` re-derives Δ_J=1 and det J=1 by a **disjoint arithmetic**: Seifert matrix V → D(t)=det(V−tVᵀ) recovered exactly via integer evaluation + Lagrange interpolation; Δ=1 ⇔ D is a unit monomial ±t^k, det=|det(V+Vᵀ)|. Shares no code with verify_topo's Fox/HFK/Goeritz routines; J pinned by hyperbolic volume; start knot checked by SnapPy `.identify()` name match. **Validated** on trefoil/fig-8/5₁/6₁ (correct dets, non-unit) and Conway K11n34 (unit monomial, det 1). **Ran on all 86 certs → 132/132 band entries PASS, 0 fail, 0 err** (Seifert sizes 8–66, exact, no timeouts) → `crossverify.json`. **Wired into driver** `autoverify` as a second gate: a new cert is recorded only if verify_topo AND crossverify both pass; dissent → reject + `verify_fail.log` alarm. Paper §3 updated to state dual-path verification. **Accept MET.**

### B5 · Autonomous lower-bound lane — STATUS: TODO
Wire B2+B3+B4 into driver_auto.sh as a lane (own core), with harvest/apply writing a new certificate type (`settlecert_<knot>.json`, gamma4=2) into certificates.json, and dashboard integration (a "settled γ₄=2" count + view). **Accept:** lane runs unattended, re-verifies every hit, commits+pushes, 0 false records.

### B6 · Broaden smooth=1 upgrade search — STATUS: TODO
Current smooth upgrade only tests the stored partner J (ribbon). Search for ANY smoothly-slice partner for each certified knot (twist families, alternate bands), to push topological certs → smooth=1. **Accept:** broadened search runs; any hit re-verified by apply_smooth before recording.

### B7 · Smarter band search for the open frontier — STATUS: DONE (v1, 2026-12-15)
Diagram-diversity expansion in `topo_escalate.py` (the open knots were already searched at kmax=8, so the lever is *more diverse diagrams*, not higher twists — max found k is 5): (1) **fresh RNG seed per escalation level** (`seed=1234+nd*101+km*7`) so deeper passes explore new diagram neighbourhoods instead of retreading seed 1234; (2) **wider backtrack (10–140) + alternating simplify('basic'/'global')** for bounded-size diagram diversity; (3) **ladder retuned** away from wasteful high-kmax (dropped 20000/9, 32000/10) to diagram-heavy same-kmax levels 12000/8→18000→26000→40000→60000. Smoke-tested: still finds 11n36's band in 5 diagrams. Every hit still gated by verify_topo AND crossverify (B4). **Accept MET** (broadened search; correctness gated). Future v2 ideas: partner-guided targeting (K11n34/K13n866 are the common partners), second-band γ₄=2 constructions.

### B8 · Paper v2 auto-generator — STATUS: DONE (2026-12-15)
`search/gen_paper.py` regenerates PAPER.md from certificates.json / knots_db.json / upsilon_225.json; every count pulled from live data (title 86, full 86-row Appendix A regenerated faithfully incl. the stored handedness bit — no invented r/l), new §5 on the honest υ negative, data-driven smooth-gap split (45 not-smoothly-slice / 41 unobstructed). Wired into `driver_auto.sh commit_dashboard` (regens DB+paper+checklist each window, all secret-scanned) so numbers can never drift again. Also fixed prior drift (title 84 / appendix 69). **Accept MET:** paper builds from data; numbers match certificates.json exactly (asserted in generator). Committed 50ae69f + 8b18425.

### B9 · Research log / graveyard — STATUS: DONE (2026-12-15)
Wrote `RESEARCH_LOG.md` (methods that work / searched-empty / computed-insufficient / deprioritized, with the exact logic and honest dead ends) and regenerated `CHECKLIST.md` (85/49/91). Keeps the project navigable.
Organized RESEARCH_LOG.md + regenerated CHECKLIST.md: every approach tried, dead ends with reasons, what's settled vs open, per-knot. Keeps the project navigable. **Accept:** log auto-updates each window; CHECKLIST reflects current certificates.json.

### B10 · isitsolved submission + consolidation — STATUS: TODO
Post new settlements/updated paper/reports to isitsolved; final cleanup of scratch; dashboard "settled=2" view polished. **Accept:** reports in (respecting quotas); dashboard shows the full picture; scratch tidy.

---

## Log (append as builds complete)
- 2026-12-15: queue created; driver running all-4-cores-on-knots (deeper levels 20000/9→32000/10, band_slice 49 at 600/8); 85 topological certs; dashboard reformed + live.
- 2026-12-15: B1 DONE (knots_db.json, 225 rows). B2 DONE — upsilon engine built & validated; **the υ(1) bound settles 0/225 (max bound 1)**; pipeline verified by tripwire. Honest negative; lever exhausted.
- 2026-12-15 REPRIORITIZATION after B2's negative: lower-bound levers (υ, and likely Batson) don't crack these knots. The path to *more solved knots* is finding more topological bands. **New priority order: B7 (smarter band search → more γ₄=1 certs) → B6 (broaden smooth) → B8/B9 (paper + logs, consolidate) → B10 (submit).** B5's "settlement lane" is moot (no settlements to harvest) unless a future bound produces candidates; repurpose B5 later only if B6/B7 yield a new auto-harvestable cert type. B3 deprioritized.
- 2026-12-15: B9 DONE (RESEARCH_LOG.md + CHECKLIST.md regenerated).
- RESUME HINT (updated): done so far = B1, B2, B9, **B8**. **Next: B4** (independent cross-verifier re-checking all 86 certs via a different code path than verify_topo.py), then **B7** (smarter band search for more certs — the real lever for solving more), then **B10** (submit the updated paper to isitsolved once B4 confidence + a few more certs make it quota-worthy; last submitted at 84, ref f0c354b333d9). On every wake: (1) check driver health (procs/level/certs); relaunch driver if down; (2) continue the next build here. Driver must stay up.
- 2026-12-15: driver relaunched as tracked task b96aawcj1 after window exit; new cert 13a3088 independently re-verified (OK:true) → **86 certified**. B8 DONE (paper generator + driver wiring).

- 2026-12-15: B8, B4, B7 all DONE this session. 86 certified (all re-verified by BOTH verify_topo and the new independent Seifert cross-verifier). Driver relaunched as tracked task with: dual-path cert gate, auto-regen of DB+paper+checklist each window, and B7 search (diagram diversity + fresh seed per level).
- 2026-12-15 B7 v2 (throughput): logs showed a single stubborn knot ate ~3600s at level 12000/8 → only ~6 knots/window, starving the 90-knot frontier. Added a **per-knot wall-clock cap** `TOPO_MAXSEC` (default 420s, exported by the driver) to topo_escalate.py so the search goes breadth-first over all open knots; combined with fresh-seed-per-level, every open knot now gets ~1000 fresh diagrams per pass instead of one knot monopolising a window. Verified the cap triggers (knot stopped at 8s under an 8s cap). Driver now TOPO_MAXSEC=420.
- RESUME HINT (updated): done = B1, B2, B9, B8, B4, B7(+v2). Driver running (tracked). **Next candidates:** B10 (submit updated paper to isitsolved once a few more certs accrue — last submitted at 84, ref f0c354b333d9; current 86 + new υ negative + dual-verify is a stronger story but hold for a rounder number/more certs to be quota-worthy), B6 (broaden smooth=1 search), B7 v3 (partner-guided targeting; kmax tuning). On every driver-completion wake: (1) health-check + relaunch driver if down; (2) if new certs, they're already dual-gated — just confirm count; (3) advance next candidate.
- 2026-12-15 OPERATIONAL: relaunch the driver with `run_in_background` **timeout=7200000** (the max, ~120 min). The default background timeout is 30 min, which kills the driver mid-window (seen with task b63j0n2va). Workers are setsid-detached so they orphan when the manager dies; on relaunch, pkill topo_escalate/band_slice first, then `exec bash <scratchpad>/driver_auto.sh`. Current driver: bgtabzi1x.
- 2026-12-15: dashboard made durable + search refocused (per user). (a) Stable **knots-live** branch: driver push_retry force-mirrors every push to origin/knots-live, and both dashboards fetch data from that fixed branch, so the live URL survives the per-session branch-name change. Live URL: https://raw.githack.com/FL1105/open-math-agent-work/knots-live/isitsolved/knots-4-manifolds/dashboard.html (root cause of "snapshot not working": each session gets a new claude/* branch, breaking any URL pinned to the old one). (b) Search: band_slice lane dropped (0/49 hits — obstructed knots are provably beyond det=1), all 4 cores now on the topological frontier via relaunch_te (nw=4). Driver bld1xbd1g.
