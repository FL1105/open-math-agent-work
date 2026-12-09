#!/bin/sh
# Restart-tolerant relaunch: start only the searches that are NOT already running.
# After a container restart (uptime shows "up 0 min"), run this once. Each worker skips
# finished tasks via resume_runner.py, so re-running is always safe. Edit paths/args to taste.
DIR=/path/to/work        # where the scripts and task lists live (must have survived the restart)
cd "$DIR" || exit 1
start() {  # $1 = unique pgrep pattern, rest = command
  pat=$1; shift
  pgrep -f "$pat" >/dev/null || (setsid nohup nice -n 15 sh -c "$*" >/dev/null 2>&1 &)
}
start "resume_runner.py tasksA" \
  'python3 resume_runner.py tasksA.txt outA.jsonl -- python3 search.py {todo} 150 5 outA.jsonl && echo A-DONE >> outA.log' 
start "resume_runner.py tasksB" \
  'python3 resume_runner.py tasksB.txt outB.jsonl -- python3 search.py {todo} 600 6 outB.jsonl && echo B-DONE >> outB.log'
sleep 3; ps aux | grep -c "[r]esume_runner.py"
