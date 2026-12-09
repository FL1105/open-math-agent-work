#!/bin/sh
# restart-tolerant relaunch. Allocation: 2x topological search on the 178 uncertified knots
# (find a band to any Delta=1 knot => new gamma4^top=1), 2x ribbon-Mobius smooth search on 225.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd $K
for w in 0 1; do pgrep -f "topo178.py /tmp/uncert178.txt 800 4 /tmp/topo178_out.jsonl $w 2" >/dev/null || (setsid nohup nice -n 12 python3 topo178.py /tmp/uncert178.txt 800 4 /tmp/topo178_out.jsonl $w 2 >> topo178_$w.log 2>&1 &); done
for w in 0 1; do pgrep -f "ribM.py ribM_tasks.txt 100 4 ribM_out.jsonl $w 2" >/dev/null || (setsid nohup nice -n 10 python3 ribM.py ribM_tasks.txt 100 4 ribM_out.jsonl $w 2 >> ribM_$w.log 2>&1 &); done
sleep 3; ps aux | grep -cE "[r]ibM.py|[t]opo178.py"
