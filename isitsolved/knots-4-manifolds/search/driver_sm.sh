#!/bin/sh
# Smooth-focus driver. The topological sweep+escalation over the 178 open knots is exhausted,
# so all 4 cores now go to the targeted smooth-upgrade search (the current high-value frontier:
# one ribbon disk on a shared partner J upgrades every knot sharing it to a smooth gamma_4=1).
# 4 smooth178 workers (nw=4). Keeps autoverify for any late topological hit. ~110 min window.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd $K
VC=$K/verified_certs.jsonl; touch "$VC"; mkdir -p vdone

relaunch_smooth() {
  for w in 0 1 2 3; do pgrep -f "smooth178.py 7 $w 4" >/dev/null || (setsid nohup nice -n 10 python3 smooth178.py 7 $w 4 12 >> smooth178b_$w.log 2>&1 &); done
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

relaunch_smooth
for i in $(seq 1 220); do
  relaunch_smooth
  autoverify
  # stop early if every distinct-J representative is resolved (hit or exhausted)
  reps=$(python3 -c "import smooth178;print(len(smooth178.representatives()))" 2>/dev/null || echo 99)
  res=$(ls smoothdone_* 2>/dev/null | wc -l; ls smoothhit_*.json 2>/dev/null | wc -l)
  sleep 30
done
autoverify
echo "smooth window done: smoothhits=$(ls smoothhit_*.json 2>/dev/null | wc -l) smoothdone=$(ls smoothdone_* 2>/dev/null | wc -l) verified=$(wc -l < "$VC" 2>/dev/null || echo 0)"
