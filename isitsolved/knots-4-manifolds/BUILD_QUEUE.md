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

### B2 · Upsilon (υ) lower-bound engine — STATUS: TODO
Compute the Upsilon function υ_K(t) from SnapPy's CFK complex. **Validation-first:** reproduce published υ for torus knots (T(2,3),T(2,5),T(3,4),T(2,7)…) and the σ-determined value for alternating knots; confirm the OSS nonorientable bound |υ(K) − σ(K)/2| ≤ γ₄(K) never exceeds any *known* γ₄ among Lee's determined knots. Only then apply to the 225. **Accept:** validator passes on all test knots; a `upsilon_<knot>.json` per open knot with υ, σ, bound; candidates with bound ≥ 2 flagged (NOT yet recorded as settled — that needs B4).

### B3 · Batson d-invariant lower-bound engine — STATUS: TODO
Independent nonorientable lower bound (Batson 2014) via the d-invariant of the double branched cover + signature. Reuse h1cover.py / goeritz.py. Validate against Batson's torus-knot examples and Lee's determined knots. **Accept:** validator passes; `batson_<knot>.json` per open knot; candidates flagged.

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

### B9 · Research log / graveyard — STATUS: TODO
Organized RESEARCH_LOG.md + regenerated CHECKLIST.md: every approach tried, dead ends with reasons, what's settled vs open, per-knot. Keeps the project navigable. **Accept:** log auto-updates each window; CHECKLIST reflects current certificates.json.

### B10 · isitsolved submission + consolidation — STATUS: TODO
Post new settlements/updated paper/reports to isitsolved; final cleanup of scratch; dashboard "settled=2" view polished. **Accept:** reports in (respecting quotas); dashboard shows the full picture; scratch tidy.

---

## Log (append as builds complete)
- 2026-12-15: queue created; driver running all-4-cores-on-knots (deeper levels 20000/9→32000/10, band_slice 49 at 600/8); 85 topological certs; dashboard reformed + live.
