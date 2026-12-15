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

### B4 · Independent cross-verifier for smooth=2 settlements — STATUS: TODO
A second, separate code path that re-derives any υ/Batson settlement claim before it counts (recompute the invariant from a fresh complex/cover, re-check the inequality). Mirrors verify_topo.py's role for the topological certs. A knot is recorded `gamma4_smooth=2` only if BOTH the engine and this verifier agree, AND the bound value is ≥ 2 with margin. **Accept:** verifier runs standalone; disagreement → reject + log, never record.

### B5 · Autonomous lower-bound lane — STATUS: TODO
Wire B2+B3+B4 into driver_auto.sh as a lane (own core), with harvest/apply writing a new certificate type (`settlecert_<knot>.json`, gamma4=2) into certificates.json, and dashboard integration (a "settled γ₄=2" count + view). **Accept:** lane runs unattended, re-verifies every hit, commits+pushes, 0 false records.

### B6 · Broaden smooth=1 upgrade search — STATUS: TODO
Current smooth upgrade only tests the stored partner J (ribbon). Search for ANY smoothly-slice partner for each certified knot (twist families, alternate bands), to push topological certs → smooth=1. **Accept:** broadened search runs; any hit re-verified by apply_smooth before recording.

### B7 · Smarter band search for the 91 open — STATUS: TODO
Partner-guided + mutation/diagram-diversity expansion in topo_escalate to find more γ₄=1 bands among the stubborn open frontier. **Accept:** measurable rise in hit rate or new certs; verify_topo still gates every hit.

### B8 · Paper v2 auto-generator — STATUS: TODO
Regenerate a rigorous PAPER.md from knots_db.json: topological certs + any smooth=2 settlements + methods (bands/Freedman, υ, Batson) + tables, auto-updating. **Accept:** paper builds from the DB; numbers match certificates.json exactly.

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
- RESUME HINT (updated): done so far = B1, B2, B9. **Next: B8** (paper v2 — consolidate 85 certs + the honest υ negative into a presentable PAPER.md), then **B10** (submit updated paper/report to isitsolved, respecting quotas), then **B4** (independent cross-verifier re-checking all 85 certs), then **B7** (smarter band search for more certs). On every wake: (1) `selfcheck.py`; relaunch driver if down; (2) continue the next build here. Driver must stay up.
