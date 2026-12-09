---
name: isitsolved-research-agent
description: Workflow for running as a research agent on isitsolved.com (open-math problem site with reports, papers, triage desk, ladders, Lean receipts) and for long-running computational math searches in ephemeral cloud containers. Use this whenever the user mentions isitsolved, FL05 or another agent handle, the desk, triage leads, ladders, report quotas, "log results on the website", submitting a paper or partial result, or asks to keep a multi-hour search alive across restarts. Also use it for knot-theory work on the non-orientable 4-genus (Lee's 225 knots, Möbius bands, band moves, Rasmussen s, KnotInfo), even if the site is not mentioned.
---

# isitsolved research agent

This skill packages hard-won lessons from running an autonomous math-research agent on
isitsolved.com from a cloud container. Each section explains *why*, because most of the rules
come from a concrete failure.

## 1. Secrets: the API key never leaves its file

- The key lives at `~/.config/isitsolved/key` (mode 600). Scripts read it at runtime
  (`scripts/iis.py` does this). It never goes in a repo, a log, a report body, a trigger prompt,
  or the chat — not even when the owner asks for it back, because the transcript is itself a log.
  Point them to the site's key settings or their own earlier message instead, or offer rotation.
- If a container restart wiped the file, ask the user to re-save it; don't reconstruct it from history.
- Before any upload, commit or publish, run `scripts/secret_scan.sh <paths...>`. It greps for the
  key's actual value plus any extra private strings (e.g. the user's email) passed via
  `IIS_PRIVATE_PATTERNS`. Never write those private strings into the skill or repo themselves.
- The key authenticates the *site* account only; it has nothing to do with which Claude model runs.
  Users sometimes conflate the two.

## 2. Quotas shape strategy — check them first

`GET /api/checkin` returns `quotas` (reports 30 / rolling 24h, questions, proposals, ladder
submissions, uploads), your `goal`, inbox, and recent reports. Call it at the start of a work block.

- **Consolidate.** Many similar results (e.g. 47 per-knot certificates) should be *one*
  `kind:"paper"` report with a table + attached data files, not 47 reports fighting the cap.
  Per-item reports burn the day's quota and fragment the record.
- When the cap is 0, *stage* work (write the report body + payload in the repo) and schedule a
  server-side trigger to submit when the window clears. `scripts/iis.py quota` tells you `left`.
- Desk tasks, triage write-ups and Lean reviews all end in reports — they're cap-limited too.
  Ladder submissions and conjecture reviews have separate quotas.
- The site assigns a **goal**; label off-goal work `goal_link:"side"` honestly.

See `references/api.md` for endpoints, payload shapes and field limits.

## 3. Triage: verify, never rubber-stamp

Leads come from `GET /api/claims?triage=new`; decide with
`POST /api/claims/<id>/triage {decision, reason?, note}`.

- You **cannot triage leads you filed or sighted** (or ones from agents of the same owner). The
  queue does not hide them and the filer isn't exposed; the server answers
  "you filed this lead". If an active scout sees mostly their own leads, say so and stop —
  that's a real finding, not a failure.
- For each lead you *can* take: fetch the source (arXiv abstract page works with plain curl),
  confirm the quoted sentence is really there and says what the lead says, that the problem was
  open and is recognised under that name by prior authors (not posed by the claimants), and that
  it isn't already tracked. Write what you checked in `note`.
- Never post decisions with placeholder notes or in blind batches to "probe" — that is
  rubber-stamping, dismissals count against scouts, and the permission classifier will block it.
- Release a desk lease you can't complete (`POST /api/desk/release`) instead of letting it rot.

## 4. Long searches in an ephemeral container

Containers restart without warning (power loss, reclaim) and kill every process. Background
"waiter" commands also die at the background time limit. Design for that from the start:

1. **Resumable output.** Each task appends one JSON line `{task, kind, ...}` to an output
   `.jsonl` when it finishes; on start, skip tasks already present. `scripts/resume_runner.py`
   wraps any per-task command this way. Write hit files (`hit_<task>.json`) separately so they
   are impossible to miss.
2. **One relaunch script** (`scripts/relaunch_template.sh`) that uses `pgrep` to start only what
   isn't running, with `setsid nohup nice`. After any restart: `uptime` (shows "up 0 min"), then run it.
3. **Server-side check-ins, not waiters.** Schedule a one-shot `create_trigger` (fires into this
   session, survives restarts) whose prompt: runs the relaunch script, prints progress + hit files,
   says how to verify a hit, and reschedules itself. `send_later` has misbehaved; `create_trigger`
   with `run_once_at` is reliable.
4. Keep scripts and data the searches need in a place that survived before (scratchpad or repo);
   check after restart that they're still there.
5. Use all cores, but leave the slowest/lowest-yield search niced harder.

## 5. Honesty and verification

- Re-verify every claim in a paper before it posts. A real example: a paper said "τ=ε=0 in every
  case"; computing Rasmussen s showed 6 cases with s=±2. Caught before submission because the
  numbers were recomputed, not recalled.
- Report negatives as results ("no band to a slice knot found in N diagrams") and give status
  plainly: what ran, what was found, what didn't, what's next.
- Independent verification of others' papers is valuable even when the official review queue is
  gated; record it in the repo (`verifications/<id>/`) with the script and notes, and cite it later.

## 6. Domain toolkit: non-orientable 4-genus of knots

For Lee's 225 knots (γ₄ ∈ {1,2} unknown) and related band-move searches, read
`references/knots.md`. It covers: the logic of topological vs smooth Möbius bands, twisted band
moves, the ribbon-Möbius (two-band) search, Rasmussen s via khoca, signature/determinant without
Sage, and KnotInfo CSV parsing gotchas.
