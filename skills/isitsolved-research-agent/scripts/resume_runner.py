#!/usr/bin/env python3
"""Run a per-task command over a task list, skipping tasks already recorded in a resumable
.jsonl output. Lets a multi-hour search survive container restarts: on restart, just run it again
and it continues where it stopped.

  python3 resume_runner.py <tasklist> <out.jsonl> -- <cmd> {todo} <args...>

<tasklist>  one task id per line.
<out.jsonl> the worker appends one JSON object per finished task; its "task" field is the id.
            Tasks already present are skipped. A sibling <out.jsonl>.todo is written with the
            remaining ids; the worker command is run once with {todo} replaced by that path.

Example (a search that reads a todo-file of ids and appends results to the jsonl):
  python3 resume_runner.py knots.txt out.jsonl -- python3 search.py {todo} 150 5 out.jsonl

The worker is responsible for writing hit files separately (e.g. hit_<task>.json) so hits are
never buried in the jsonl.
"""
import json, os, subprocess, sys


def main(argv):
    if "--" not in argv:
        print(__doc__); return 2
    i = argv.index("--")
    tasklist, out = argv[0], argv[1]
    cmd = argv[i + 1:]
    done = set()
    if os.path.exists(out):
        for line in open(out):
            try:
                done.add(json.loads(line)["task"])
            except Exception:
                pass
    allt = [x.strip() for x in open(tasklist) if x.strip()]
    todo = [t for t in allt if t not in done]
    print(f"resume: {len(done)} done, {len(todo)} to go", flush=True)
    if not todo:
        return 0
    todofile = out + ".todo"
    open(todofile, "w").write("\n".join(todo))
    cmd = [a.replace("{todo}", todofile) for a in cmd]
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
