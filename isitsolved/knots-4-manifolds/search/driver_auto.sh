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
LVL="$K/te_level"; [ -s "$LVL" ] || echo "2500 6" > "$LVL"
ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")

rebuild_open() {
  python3 - "$@" <<'PY'
import json
allk=list(json.load(open('/tmp/claude-0/s/996859327849/scratchpad/knots/h1_225.json')).keys())
done=set(e['task'] for e in json.load(open('/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json')))
openl=[t for t in allk if t not in done]
open('/tmp/claude-0/s/996859327849/scratchpad/knots/open_now.txt','w').write('\n'.join(openl)+'\n')
print(len(openl))
PY
}

relaunch_te() {
  for w in 0 1 2 3; do
    pgrep -f "topo_escalate.py $TL $ND $KM $OUT $w 4" >/dev/null 2>&1 || \
      (setsid nohup nice -n 10 python3 topo_escalate.py "$TL" "$ND" "$KM" "$OUT" $w 4 >> "te_$w.log" 2>&1 &)
  done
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
    if [ "$ok" = "True" ]; then printf '%s\n' "$res" >> "$VC"; touch "vdone/$task"
    else printf '{\"task\":\"%s\",\"bad\":1}\n' "$task" >> verify_fail.log; touch "vdone/$task"; mv "twtopo_$task.json" "rejected_twtopo_$task.json" 2>/dev/null; fi
  done
}

push_retry() {
  n=0; while [ $n -lt 5 ]; do
    git -C "$REPO" push origin "$BR" >/dev/null 2>&1 && return 0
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
  [ -z "$added" ] && [ -z "$upg" ] && { push_retry; return; }   # nothing new; still flush any unpushed
  for t in $added; do cp -f "twtopo_$t.json" "$CD/" 2>/dev/null; done
  # stage only the knot data files
  git -C "$REPO" add isitsolved/knots-4-manifolds/certificates.json >/dev/null 2>&1
  for t in $added; do git -C "$REPO" add "isitsolved/knots-4-manifolds/twtopo_$t.json" >/dev/null 2>&1; done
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
  git -C "$REPO" add isitsolved/knots-4-manifolds/dashboard_data.json >/dev/null 2>&1
  git -C "$REPO" diff --cached --quiet && return
  if ! sh "$SS" "$CD/dashboard_data.json" >/dev/null 2>&1; then
    echo "dashboard secret-scan failed; skip" >> "$K/auto_driver.log"; git -C "$REPO" reset >/dev/null 2>&1; return
  fi
  git -C "$REPO" commit -q -m "dashboard: refresh live data" >/dev/null 2>&1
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
  cur=$(cat "$LVL")
  case "$cur" in
    "2500 6") echo "6000 7" > "$LVL" ;;
    "6000 7") echo "12000 8" > "$LVL" ;;
    *) echo "MAXLEVEL" > "$K/auto_DONE"; return 1 ;;
  esac
  pkill -f topo_escalate.py 2>/dev/null; sleep 2
  : > "$OUT"   # re-run the open list at the harder level
  echo "level bumped to $(cat "$LVL") at $(date -u +%H:%MZ)" >> "$K/auto_driver.log"
  return 0
}

# ---- main window ----
rebuild_open >/dev/null 2>&1
ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")
relaunch_te
relaunch_ladder
for i in $(seq 1 228); do
  ND=$(cut -d' ' -f1 "$LVL"); KM=$(cut -d' ' -f2 "$LVL")
  relaunch_te
  relaunch_ladder
  autoverify
  if [ $((i % 6)) -eq 0 ]; then harvest_commit; fi
  if [ $((i % 30)) -eq 0 ]; then commit_dashboard; fi
  cov=$(pass_covered)
  if [ "$cov" = "COVERED" ]; then
    autoverify; harvest_commit
    if ! bump_level; then break; fi   # reached max level and covered -> done
  fi
  sleep 30
done
autoverify; harvest_commit; commit_dashboard
ncert=$(python3 -c "import json;print(len(json.load(open('$CD/certificates.json'))))" 2>/dev/null)
lhit=$([ -e "$K/LADDER_HIT.json" ] && echo YES || echo no)
echo "auto window done: certified=$ncert level=$(cat "$LVL") processed=$(wc -l < "$OUT") cov=$(pass_covered) done_marker=$([ -e "$K/auto_DONE" ] && echo yes || echo no) ladder_hit=$lhit"
