#!/bin/sh
# Self-driving knots driver for unattended all-day runs.
# Each ~115-min window it: keeps 4 topo_escalate workers alive on the still-open knots,
# autoverifies every topological hit IN-CONTAINER, harvests verified certs into the repo
# certificates.json, secret-scans, and commits+pushes -- all with zero agent tokens.
# When a full pass over the open list is covered, it auto-escalates the search params
# (harder pass) up to a max level, so progress keeps accruing without intervention.
# The agent's only job on wake is to relaunch this (one Bash call); all real work is here.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd "$K" || exit 1
REPO=/home/user/open-math-agent-work
CD="$REPO/isitsolved/knots-4-manifolds"
SS="$REPO/skills/isitsolved-research-agent/scripts/secret_scan.sh"
BR=claude/isitsolved-skill-1796856188
VC="$K/verified_certs.jsonl"; touch "$VC"; mkdir -p vdone
TL="$K/open_now.txt"; OUT="$K/te_out.jsonl"; touch "$OUT"
BSO="$K/bs_out.jsonl"; TLBS="$K/smooth_targets.txt"; touch "$BSO"
SUO="$K/smoothup_out.jsonl"; touch "$SUO"   # smooth Route 2 (deep ribbon on Delta=1 partners)
LVL="$K/te_level"; [ -s "$LVL" ] || echo "2500 6" > "$LVL"
ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")
export TOPO_MAXSEC=300   # per-knot wall-clock cap, raised 90->300 for deeper per-knot search per pass (still well under the 30min CPU-sink line); seed still rotates each pass
[ -s "$K/te_pass" ] || echo 0 > "$K/te_pass"
export TOPO_PASS=$(cat "$K/te_pass")   # rotates the diagram seed every full pass over the open list
export BS_BUDGET=300   # smooth lane (band_slice): per-knot wall-clock budget over all 225
export SU_BUDGET=600   # smooth Route 2 (smoothup_lane): per-partner-J deep-ribbon budget
export BS_PASS=$(cat "$K/te_pass")     # smooth-lane seed, rotates with the pass counter

rebuild_open() {
  # open_now.txt = NON-obstructed knots still open (the det=1 band method's reachable frontier).
  # The 49 linking-form-obstructed knots are excluded here -- they provably have no det=1 band,
  # so the escalation must not waste cores on them; they are attacked by band_slice.py instead.
  python3 - "$@" <<'PY'
import json
B='/tmp/claude-0/s/996859327849/scratchpad/knots/'
allk=list(json.load(open(B+'h1_225.json')).keys())
lf=json.load(open(B+'lf_225.json'))
done=set(e['task'] for e in json.load(open('/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json')))
openl=[t for t in allk if t not in done and lf.get(t,[0,0,0,True])[3] is True]
open(B+'open_now.txt','w').write('\n'.join(openl)+'\n')
# obstructed-and-still-open -> (legacy) band_slice target list
obs=[t for t in allk if t not in done and lf.get(t,[0,0,0,True])[3] is False]
open(B+'obstructed49.txt','w').write('\n'.join(obs)+'\n')
# smooth lane targets ALL 225 (band to a smoothly-slice partner => smooth gamma_4=1, incl.
# upgrading already-topo-certified knots); band_slice skips those with smoothcert_/bsdone_ markers.
open(B+'smooth_targets.txt','w').write('\n'.join(allk)+'\n')
print(len(openl))
PY
}

relaunch_te() {
  # Topological escalation PAUSED per user direction (2026-12-18): all 4 cores now on the
  # SMOOTH attack -- 3 band_slice shards (relaunch_bs) + 1 smoothup lane (relaunch_su).
  # Re-enable by restoring the w-loop (w in 0 1; topo_escalate ... "$OUT" $w 2) and setting
  # relaunch_bs back to a single "0 1" shard.
  return 0
}

relaunch_bs() {
  # 3 cores (sharded i%3==w so shards never double-cover), SMOOTH angle over ALL 225:
  # non-orientable band to a det=square RIBBON (smoothly slice) partner => smooth gamma_4 = 1
  # (strictly stronger than a topo cert; also upgrades already-certified knots).
  # budget/seed via BS_BUDGET/BS_PASS; apply_bandslice independently re-verifies every hit.
  [ -s "$TLBS" ] || return
  for w in 0 1 2; do
    pgrep -f "band_slice.py $TLBS $BSO $w 3 600 8" >/dev/null 2>&1 || \
      (setsid nohup nice -n 10 python3 band_slice.py "$TLBS" "$BSO" $w 3 600 8 >> "bs_$w.log" 2>&1 &)
  done
}

relaunch_su() {
  # SMOOTH Route 2: deep two-band ribbon search on the Delta=1 band partners J of the already
  # topo-certified knots. A ribbon disc for one shared J upgrades every K that bands to it to
  # smooth gamma_4 = 1. Search only; apply_smoothupgrade independently re-verifies each hit.
  pgrep -f smoothup_lane.py >/dev/null 2>&1 || \
    (setsid nohup nice -n 10 python3 smoothup_lane.py "$SUO" >> su_0.log 2>&1 &)
}

relaunch_ladder() {
  # low-priority Ramsey ladder explorer; sips spare CPU, never competes with the knots workers.
  pgrep -f ladder_loop.sh >/dev/null 2>&1 || \
    (setsid nohup nice -n 19 sh "$K/ladder_loop.sh" >/dev/null 2>&1 &)
}

autoverify() {
  for f in topohit_*.json; do
    [ -e "$f" ] || continue
    task=$(echo "$f" | sed -E 's/^topohit_//; s/\.json$//')
    [ -e "vdone/$task" ] && continue
    [ -e "twtopo_$task.json" ] || cp "$f" "twtopo_$task.json"
    res=$(timeout 1800 python3 verify_topo.py "$task" 2>/dev/null | tail -1)
    ok=$(printf '%s' "$res" | python3 -c "import sys,json
try: print(json.load(sys.stdin).get('OK'))
except Exception: print('ERR')" 2>/dev/null)
    # DUAL-PATH GATE (B4): accept only if verify_topo AND the independent Seifert
    # cross-verifier (crossverify.py) both pass; any dissent rejects + alarms.
    xout=$(timeout 900 python3 "$CD/search/crossverify.py" "$task" 2>/dev/null)
    xbad=$(printf '%s' "$xout" | grep -c '"OK": false\|"OK": null\|"err"')
    xgood=$(printf '%s' "$xout" | grep -c '"OK": true')
    if [ "$ok" = "True" ] && [ "$xbad" = "0" ] && [ "$xgood" -ge 1 ]; then
      printf '%s\n' "$res" >> "$VC"; touch "vdone/$task"
    else
      printf '{\"task\":\"%s\",\"bad\":1,\"vt_ok\":\"%s\",\"xbad\":%s,\"xgood\":%s}\n' "$task" "$ok" "$xbad" "$xgood" >> verify_fail.log
      touch "vdone/$task"; mv "twtopo_$task.json" "rejected_twtopo_$task.json" 2>/dev/null
    fi
  done
}

push_retry() {
  n=0; while [ $n -lt 5 ]; do
    if git -C "$REPO" push origin "$BR" >/dev/null 2>&1; then
      git -C "$REPO" push -f origin "HEAD:knots-live" >/dev/null 2>&1   # mirror to the stable dashboard branch (fixed URL)
      return 0
    fi
    n=$((n+1)); sleep $((n*15))
  done; return 1
}

harvest_commit() {
  # Merge verified topo hits (and any smooth upgrades) into the repo certificates.json.
  av=$(python3 apply_verified.py 2>/dev/null); added=$(printf '%s' "$av" | python3 -c "import sys,json
try: print(' '.join(json.load(sys.stdin).get('added',[])))
except Exception: pass" 2>/dev/null)
  sm=$(python3 apply_smooth.py 2>/dev/null); upg=$(printf '%s' "$sm" | python3 -c "import sys,json
try: print(' '.join(json.load(sys.stdin).get('upgraded',[])))
except Exception: pass" 2>/dev/null)
  bs=$(python3 apply_bandslice.py 2>/dev/null); bsadd=$(printf '%s' "$bs" | python3 -c "import sys,json
try: print(' '.join(json.load(sys.stdin).get('added_smooth',[])))
except Exception: pass" 2>/dev/null)
  su=$(python3 apply_smoothupgrade.py 2>/dev/null); suadd=$(printf '%s' "$su" | python3 -c "import sys,json
try: print(' '.join(json.load(sys.stdin).get('added_smooth',[])))
except Exception: pass" 2>/dev/null)
  [ -z "$added" ] && [ -z "$upg" ] && [ -z "$bsadd" ] && [ -z "$suadd" ] && { push_retry; return; }   # nothing new; still flush any unpushed
  for t in $added; do cp -f "twtopo_$t.json" "$CD/" 2>/dev/null; done
  for t in $bsadd; do cp -f "smoothcert_$t.json" "$CD/" 2>/dev/null; done
  for t in $suadd; do cp -f "smoothupcert_$t.json" "$CD/" 2>/dev/null; done
  # stage only the knot data files
  git -C "$REPO" add isitsolved/knots-4-manifolds/certificates.json >/dev/null 2>&1
  for t in $added; do git -C "$REPO" add "isitsolved/knots-4-manifolds/twtopo_$t.json" >/dev/null 2>&1; done
  for t in $bsadd; do git -C "$REPO" add "isitsolved/knots-4-manifolds/smoothcert_$t.json" >/dev/null 2>&1; done
  for t in $suadd; do git -C "$REPO" add "isitsolved/knots-4-manifolds/smoothupcert_$t.json" >/dev/null 2>&1; done
  # SAFETY: secret-scan every staged file; abort commit if the scanner objects
  staged=$(git -C "$REPO" diff --cached --name-only)
  [ -z "$staged" ] && { push_retry; return; }
  absfiles=$(for f in $staged; do echo "$REPO/$f"; done)
  if ! sh "$SS" $absfiles >/dev/null 2>&1; then
    echo "SECRET-SCAN FAILED; aborting commit" >> "$K/auto_driver.log"
    git -C "$REPO" reset >/dev/null 2>&1; return
  fi
  msg="knots: auto-harvest certs"
  [ -n "$added" ] && msg="$msg; topo +[$added]"
  [ -n "$upg" ] && msg="$msg; smooth-upgrade +[$upg]"
  [ -n "$bsadd" ] && msg="$msg; SMOOTH band-slice +[$bsadd]"
  [ -n "$suadd" ] && msg="$msg; SMOOTH-UPGRADE ribbon-partner +[$suadd]"
  n=$(python3 -c "import json;print(len(json.load(open('$CD/certificates.json'))))")
  git -C "$REPO" commit -q -m "$msg (now $n certified)

Autonomous in-container harvest: topological band certs to Delta=1 (det=1)
partners, each independently reverified by verify_topo.py; any smooth upgrades
reconfirmed by a fresh ribbon search. Params: ndiag $ND kmax $KM.

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01D27Bt87qjz3nEjPjBpqSww" >/dev/null 2>&1
  push_retry
  rebuild_open >/dev/null 2>&1
}

commit_dashboard() {
  python3 dashboard_data.py >/dev/null 2>&1
  python3 heilbronn_data.py >/dev/null 2>&1
  # ladder bound-map: exact re-verify of our held ladder certs + refresh ladders_data.json (abs paths)
  python3 "$CD/search/ladder_status.py" >/dev/null 2>&1
  # "what we're searching" live panel: reads certs/ladders/boolean artifacts -> search_status.json
  python3 "$CD/search/search_status.py" >/dev/null 2>&1
  # fold any newly gated certs' independent Seifert re-check into crossverify.json so it never
  # drifts behind certificates.json (cheap incremental sync; usually a no-op)
  python3 "$CD/search/xverify_sync.py" >/dev/null 2>&1
  # keep the DB, paper and checklist in step with the live registry (all read their own abs paths)
  python3 "$CD/search/build_db.py" >/dev/null 2>&1
  python3 "$CD/search/gen_paper.py" >/dev/null 2>&1
  python3 "$CD/search/gen_checklist.py" >/dev/null 2>&1
  # keep the Lean kernel artifacts in step with the live registry: AllCerts.lean (topo Δ_J=1
  # partners) + SmoothCerts.lean (smooth cert partners, det an odd square). Regenerated from
  # certificates.json so a new smooth hit is instantly kernel-checkable (lake build / receipt).
  python3 -c "import sys;sys.path.insert(0,'$CD/leancert');import emit_alex;emit_alex.emit_all_certs('$CD/certificates.json','$CD/leancert/AllCerts.lean');emit_alex.emit_all_smooth_certs('$CD/certificates.json','$CD/leancert/SmoothCerts.lean')" >/dev/null 2>&1
  git -C "$REPO" add isitsolved/knots-4-manifolds/dashboard_data.json isitsolved/knots-4-manifolds/heilbronn_data.json \
      isitsolved/knots-4-manifolds/knots_db.json isitsolved/knots-4-manifolds/PAPER.md \
      isitsolved/knots-4-manifolds/CHECKLIST.md isitsolved/knots-4-manifolds/crossverify.json \
      isitsolved/knots-4-manifolds/ladders_data.json isitsolved/knots-4-manifolds/ladders.html \
      isitsolved/knots-4-manifolds/search_status.json \
      isitsolved/knots-4-manifolds/leancert/AllCerts.lean isitsolved/knots-4-manifolds/leancert/SmoothCerts.lean >/dev/null 2>&1
  git -C "$REPO" diff --cached --quiet && return
  if ! sh "$SS" "$CD/dashboard_data.json" "$CD/heilbronn_data.json" "$CD/knots_db.json" "$CD/PAPER.md" "$CD/CHECKLIST.md" "$CD/crossverify.json" "$CD/ladders_data.json" "$CD/ladders.html" "$CD/search_status.json" "$CD/leancert/AllCerts.lean" "$CD/leancert/SmoothCerts.lean" >/dev/null 2>&1; then
    echo "dashboard secret-scan failed; skip" >> "$K/auto_driver.log"; git -C "$REPO" reset >/dev/null 2>&1; return
  fi
  git -C "$REPO" commit -q -m "docs+dashboard: refresh live data, DB, paper, checklist" >/dev/null 2>&1
  push_retry
}

pass_covered() {
  python3 - <<'PY'
import json,os
K='/tmp/claude-0/s/996859327849/scratchpad/knots'
openl=[l.strip() for l in open(K+'/open_now.txt') if l.strip()]
done=set()
for l in open(K+'/te_out.jsonl'):
    try: done.add(json.loads(l)['task'])
    except Exception: pass
pend=[t for t in openl if t not in done and not os.path.exists(K+'/twtopo_'+t+'.json')]
print('COVERED' if not pend else f'PENDING {len(pend)}')
PY
}

bump_level() {
  # A full pass over the open list is covered -> start a NEW pass with fresh diagrams.
  # Seed rotation (TOPO_PASS) is the real lever now; the ladder just grows diagram/twist
  # budget until its max, then holds (the cap bounds per-knot time regardless). Never halts.
  p=$(cat "$K/te_pass" 2>/dev/null || echo 0); p=$((p+1)); echo "$p" > "$K/te_pass"; export TOPO_PASS=$p
  cur=$(cat "$LVL")
  case "$cur" in
    "2500 6") echo "6000 7" > "$LVL" ;;
    "6000 7") echo "12000 8" > "$LVL" ;;
    "12000 8") echo "18000 8" > "$LVL" ;;
    "18000 8") echo "26000 8" > "$LVL" ;;
    "26000 8") echo "40000 8" > "$LVL" ;;
    "40000 8") echo "40000 10" > "$LVL" ;;
    "40000 10") echo "60000 12" > "$LVL" ;;
    *) : ;;   # hold at max level; TOPO_PASS still rotates the seed -> fresh diagrams each pass
  esac
  pkill -f topo_escalate.py 2>/dev/null; sleep 2
  : > "$OUT"   # re-run the open list with fresh diagrams
  echo "pass $p, level $(cat "$LVL") at $(date -u +%H:%MZ)" >> "$K/auto_driver.log"
  return 0
}

# ---- main window ----
rebuild_open >/dev/null 2>&1
ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")
relaunch_te
relaunch_bs
relaunch_su
for i in $(seq 1 228); do
  ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")
  relaunch_te
  relaunch_bs
  relaunch_su
  autoverify
  if [ $((i % 6)) -eq 0 ]; then harvest_commit; fi
  if [ $((i % 10)) -eq 0 ]; then commit_dashboard; fi
  cov=$(pass_covered)
  if [ "$cov" = "COVERED" ]; then
    autoverify; harvest_commit
    bump_level   # covered -> next pass with fresh diagrams (never halts)
  fi
  sleep 30
done
autoverify; harvest_commit; commit_dashboard
ncert=$(python3 -c "import json;print(len(json.load(open('$CD/certificates.json'))))" 2>/dev/null)
lhit=$([ -e "$K/LADDER_HIT.json" ] && echo YES || echo no)
bsproc=$(wc -l < "$BSO" 2>/dev/null || echo 0); bshit=$(ls smoothcert_*.json 2>/dev/null | wc -l)
echo "auto window done: certified=$ncert level=$(cat "$LVL") processed=$(wc -l < "$OUT") cov=$(pass_covered) done_marker=$([ -e "$K/auto_DONE" ] && echo yes || echo no) ladder_hit=$lhit bandslice_proc=$bsproc bandslice_hits=$bshit"
