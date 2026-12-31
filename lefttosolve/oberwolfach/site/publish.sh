#!/bin/sh
# Rebuild the data file; commit and push only this project's data if it changed.
# usage: publish.sh [seconds]   (with a number, repeat at that interval until stopped)
set -e
cd "$(dirname "$0")/.."
while :; do
  python3 site/build.py
  if ! git diff --quiet -- results.jsonl entries.json; then
    git add results.jsonl entries.json site/data.js
    git commit -qm "oberwolfach: update results" -- results.jsonl entries.json site/data.js
    git push -q origin HEAD
  fi
  [ -n "$1" ] || break
  sleep "$1"
done
