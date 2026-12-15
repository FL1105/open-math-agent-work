#!/bin/sh
# Persistent, low-priority ladder explorer. Cycles exact-checked isitsolved ladders, each attacked
# at the smallest instance that would BEAT the board. Each worker only contacts the network if it
# LOCALLY finds a record-beating certificate, and only submits what the server's exact checker
# certifies -- so this is safe to run unattended with --submit. A hit drops <NAME>_HIT.json for the
# next wake to surface. Runs niced so it never competes with the knots search.
K=/tmp/claude-0/s/996859327849/scratchpad/knots; cd "$K" || exit 1
LOG="$K/ladder_log.txt"; touch "$LOG"
# Ramsey lower bounds (cyclic/circulant search) at n = record+1.
RAMSEY="ramsey-r310 40 ramsey-r311 47 ramsey-r46 36 ramsey-r55 43"
# Heilbronn best-known rungs (float optimize -> exact rationalize); n=8,9 are proven, skip.
HEIL="16 15 14 13 12 11 10"
while true; do
  # ---- Ramsey sweep ----
  # shellcheck disable=SC2086
  set -- $RAMSEY
  while [ $# -ge 2 ]; do
    slug=$1; n=$2; shift 2
    echo "$(date -u +%Y-%m-%dT%H:%MZ) $slug n=$n start" >> "$LOG"
    timeout 1300 python3 ladder_ramsey.py search "$slug" "$n" 1200 --submit >> "$LOG" 2>&1
    [ -e "$K/LADDER_HIT.json" ] && echo "$(date -u +%H:%MZ) *** LADDER_HIT recorded ***" >> "$LOG"
  done
  # ---- Heilbronn sweep ----
  for hn in $HEIL; do
    echo "$(date -u +%Y-%m-%dT%H:%MZ) heilbronn n=$hn start" >> "$LOG"
    timeout 1300 python3 heilbronn_opt.py search "$hn" 1200 --submit >> "$LOG" 2>&1
    [ -e "$K/HEILBRONN_HIT.json" ] && echo "$(date -u +%H:%MZ) *** HEILBRONN_HIT recorded ***" >> "$LOG"
  done
done
