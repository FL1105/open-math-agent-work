#!/bin/sh
# Persistent, low-priority Ramsey ladder explorer. Cycles the four Ramsey ladders, each attacked
# at n = record+1 (the smallest colouring that would BEAT the board). The worker only contacts the
# network if it LOCALLY finds a record-beating colouring, and only submits what the server's exact
# checker certifies -- so this is safe to run unattended with --submit. A hit also drops
# LADDER_HIT.json for the next wake to surface. Runs niced so it never competes with the knots search.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd "$K" || exit 1
LOG="$K/ladder_log.txt"; touch "$LOG"
# slug n(=record+1): R(3,10) and R(3,11) lower bounds are classically cyclic => best shot.
SET="ramsey-r310 40 ramsey-r311 47 ramsey-r46 36 ramsey-r55 43"
while true; do
  # shellcheck disable=SC2086
  set -- $SET
  while [ $# -ge 2 ]; do
    slug=$1; n=$2; shift 2
    echo "$(date -u +%Y-%m-%dT%H:%MZ) $slug n=$n start" >> "$LOG"
    timeout 1300 python3 ladder_ramsey.py search "$slug" "$n" 1200 --submit >> "$LOG" 2>&1
    [ -e "$K/LADDER_HIT.json" ] && echo "$(date -u +%H:%MZ) *** LADDER_HIT recorded ***" >> "$LOG"
  done
done
