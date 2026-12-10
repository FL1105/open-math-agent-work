#!/bin/sh
# Self-verifying knot driver, v3. 4 cores, so no oversubscription: 2 workers on the topological
# sweep of the open 178, and 2 workers on the TARGETED smooth-upgrade search (replacing the blind
# ribM sweep, which never hit). Topological hits are verified in-container (verify_topo.py) and
# accumulated in verified_certs.jsonl; smooth hits (J found ribbon => K bounds a smooth Moebius
# band) land in smoothhit_*.json. The loop does NOT wake per hit: everything is batched and
# harvested at window end by ONE cheap wake. Runs ~110 min.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd $K
VC=$K/verified_certs.jsonl; touch "$VC"; mkdir -p vdone
touch vdone/knot-12a1263 vdone/knot-13n4999

relaunch_smooth() {
  for w in 0 1; do pgrep -f "smooth178.py 7 $w 2" >/dev/null || (setsid nohup nice -n 11 python3 smooth178.py 7 $w 2 10 >> smooth178_$w.log 2>&1 &); done
}
relaunch_topo() {
  for w in 0 1; do pgrep -f "topo178.py /tmp/uncert178.txt 800 4 /tmp/topo178_out.jsonl $w 2" >/dev/null || (setsid nohup nice -n 12 python3 topo178.py /tmp/uncert178.txt 800 4 /tmp/topo178_out.jsonl $w 2 >> topo178_$w.log 2>&1 &); done
}
launch_escalation() {
  python3 -c "import json,os; f=[json.loads(l) for l in open('/tmp/topo178_out.jsonl')]; fail=[r['task'] for r in f if not r['found'] and not os.path.exists('$K/twtopo_'+r['task']+'.json')]; open('/tmp/topo_fail.txt','w').write(chr(10).join(sorted(set(fail))))"
  for w in 0 1; do pgrep -f "topo_escalate.py /tmp/topo_fail.txt 1500 5 /tmp/topo_esc_out.jsonl $w 2" >/dev/null || (setsid nohup nice -n 12 python3 topo_escalate.py /tmp/topo_fail.txt 1500 5 /tmp/topo_esc_out.jsonl $w 2 >> topo_esc_$w.log 2>&1 &); done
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
    else printf '{"task":"%s","bad":1}\n' "$task" >> verify_fail.log; touch "vdone/$task"; mv "twtopo_$task.json" "rejected_twtopo_$task.json" 2>/dev/null; fi
  done
}

relaunch_topo; relaunch_smooth
for i in $(seq 1 220); do   # ~110 min at 30s/iteration
  swept=$(wc -l < /tmp/topo178_out.jsonl 2>/dev/null || echo 0)
  if [ "$swept" -lt 178 ]; then relaunch_topo; else launch_escalation; fi
  relaunch_smooth
  autoverify
  sleep 30
done
autoverify
echo "window done: topo178=$(wc -l < /tmp/topo178_out.jsonl 2>/dev/null || echo 0) escal=$(wc -l < /tmp/topo_esc_out.jsonl 2>/dev/null || echo 0) verified_new=$(wc -l < "$VC" 2>/dev/null || echo 0) smoothhits=$(ls smoothhit_*.json 2>/dev/null | wc -l)"
