#!/usr/bin/env python3
"""Emit dashboard_data.json: a compact, public snapshot of the autonomous run for a live dashboard.
Runs in-container each window (free); the driver commits+pushes it, and the HTML dashboard fetches
it from raw.githubusercontent.com. Keeps a small progress-over-time history inside the file itself."""
import json, os, re, subprocess, time, collections

CD = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds"
KN = "/tmp/claude-0/s/996859327849/scratchpad/knots"
OUT = os.path.join(CD, "dashboard_data.json")
CJ = os.path.join(CD, "certificates.json")

def sh(*a):
    try: return subprocess.check_output(a, cwd=CD, stderr=subprocess.DEVNULL, timeout=20).decode()
    except Exception: return ""

def main():
    certs = json.load(open(CJ))
    n = len(certs)
    by_prefix = collections.Counter()
    by_te = collections.Counter()
    smooth = 0
    for e in certs:
        t = e["task"].replace("knot-", "")
        m = re.match(r"(\d+[an])", t)
        by_prefix[m.group(1) if m else "?"] += 1
        c = e.get("checks", {})
        by_te[f"({c.get('tau')},{c.get('eps')})"] += 1
        if e.get("gamma4_smooth") == 1: smooth += 1

    # escalation progress
    level = open(os.path.join(KN, "te_level")).read().strip() if os.path.exists(os.path.join(KN, "te_level")) else "?"
    processed = 0; hits = 0
    teo = os.path.join(KN, "te_out.jsonl")
    if os.path.exists(teo):
        for l in open(teo):
            try:
                j = json.loads(l); processed += 1
                if j.get("found"): hits += 1
            except Exception: pass
    open_remaining = 0
    ot = os.path.join(KN, "open_now.txt")
    if os.path.exists(ot):
        open_remaining = sum(1 for l in open(ot) if l.strip())

    # ladder activity (last few log lines; records hard-coded to match the worker)
    ladder_records = {"R(5,5)": 42, "R(4,6)": 35, "R(3,10)": 39, "R(3,11)": 46}
    ladder_tail = []
    ll = os.path.join(KN, "ladder_log.txt")
    if os.path.exists(ll):
        ladder_tail = [x.rstrip() for x in open(ll).read().splitlines()[-6:]]
    ladder_hit = os.path.exists(os.path.join(KN, "LADDER_HIT.json"))

    # recent commits
    log = sh("git", "log", "-10", "--format=%h\x1f%ct\x1f%s")
    commits = []
    for line in log.splitlines():
        parts = line.split("\x1f")
        if len(parts) == 3:
            commits.append({"h": parts[0], "t": int(parts[1]), "s": parts[2][:90]})

    # progress-over-time history (persisted in-file): append when count changes or >45min elapsed
    now = int(time.time())
    hist = []
    if os.path.exists(OUT):
        try: hist = json.load(open(OUT)).get("history", [])
        except Exception: hist = []
    if not hist or hist[-1]["n"] != n or now - hist[-1]["t"] >= 2700:
        hist.append({"t": now, "n": n})
    hist = hist[-400:]

    data = {
        "generated_at": now,
        "certified": n, "target": 225, "open_remaining": open_remaining,
        "smooth_upgrades": smooth,
        "by_prefix": dict(by_prefix),
        "by_tau_eps": dict(by_te),
        "escalation": {"level": level, "processed": processed, "hits_this_pass": hits},
        "ladder": {"records": ladder_records, "recent": ladder_tail, "hit": ladder_hit},
        "recent_commits": commits,
        "history": hist,
        "repo": "FL1105/open-math-agent-work",
    }
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps({"wrote": OUT, "certified": n, "history_points": len(hist)}))

if __name__ == "__main__":
    main()
