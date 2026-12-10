#!/bin/sh
# Topological-escalation driver. The smooth-upgrade frontier is exhausted on all multi-member
# J-groups (21/4/4/2/2/2 knots: no ribbon disk found), so compute pivots to the deeper
# topological band search over the 167 still-open knots at higher params (ndiag 2500, kmax 6).
# 4 topo_escalate workers (nw=4) on open_now.txt. Autoverify each topo hit in-container. ~110 min.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd $K
VC=$K/verified_certs.jsonl; touch "$VC"; mkdir -p vdone
TL=$K/open_now.txt; OUT=$K/te_out.jsonl; touch "$OUT"

relaunch_te() {
  for w in 0 1 2 3; do pgrep -f "topo_escalate.py $TL 2500 6 $OUT $w 4" >/dev/null || (setsid nohup nice -n 10 python3 topo_escalate.py "$TL" 2500 6 "$OUT" $w 4 >> te_$w.log 2>&1 &); done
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

relaunch_te
for i in $(seq 1 220); do
  relaunch_te
  autoverify
  sleep 30
done
autoverify
echo "te window done: topohits=$(ls topohit_*.json 2>/dev/null | wc -l) processed=$(wc -l < "$OUT" 2>/dev/null || echo 0) verified=$(wc -l < "$VC" 2>/dev/null || echo 0)"
