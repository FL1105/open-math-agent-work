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

    # escalation progress + detailed live-queue view
    level = open(os.path.join(KN, "te_level")).read().strip() if os.path.exists(os.path.join(KN, "te_level")) else "?"
    teo = os.path.join(KN, "te_out.jsonl")
    ot = os.path.join(KN, "open_now.txt")
    open_list = [l.strip() for l in open(ot)] if os.path.exists(ot) else []
    open_list = [t for t in open_list if t]
    open_remaining = len(open_list)
    done = set(); recent = []
    if os.path.exists(teo):
        for l in open(teo):
            try:
                j = json.loads(l); done.add(j["task"])
                recent.append({"k": j["task"].replace("knot-", ""), "f": bool(j.get("found")), "s": j.get("sec")})
            except Exception: pass
    processed = len(done); hits = sum(1 for r in recent if r["f"])
    recent = recent[-26:][::-1]  # newest first
    def tw(t): return os.path.exists(os.path.join(KN, f"twtopo_{t}.json"))
    pending = [t for t in open_list if t not in done and not tw(t)]
    in_flight = []
    for w in range(4):
        for i, t in enumerate(open_list):
            if i % 4 == w and t not in done and not tw(t):
                in_flight.append(t.replace("knot-", "")); break
    pass_view = {
        "level": level, "total_open": len(open_list), "processed": processed, "found": hits,
        "in_flight": in_flight,
        "recent": recent,
        "pending_count": len(pending),
        "pending_sample": [t.replace("knot-", "") for t in pending[:48]],
    }

    # group breakdown (certified / obstructed-open / non-obstructed-open) + band-slice lane
    groups = {}
    bandslice = {}
    try:
        lf = json.load(open(os.path.join(KN, "lf_225.json")))
        allk = list(json.load(open(os.path.join(KN, "h1_225.json"))).keys())
        cset = set(e["task"] for e in certs)
        obs_open = [t for t in allk if t not in cset and lf.get(t, [0, 0, 0, True])[3] is False]
        nonobs_open = [t for t in allk if t not in cset and lf.get(t, [0, 0, 0, True])[3] is True]
        groups = {"certified": n, "obstructed_open": len(obs_open), "nonobstructed_open": len(nonobs_open)}
        bso = os.path.join(KN, "bs_out.jsonl")
        bproc = 0; bhit = 0
        if os.path.exists(bso):
            for l in open(bso):
                try:
                    j = json.loads(l); bproc += 1
                    if j.get("found"): bhit += 1
                except Exception: pass
        import glob as _g
        bandslice = {"targets": len(obs_open) + bhit, "processed": bproc, "hits": len(_g.glob(os.path.join(KN, "smoothcert_*.json"))),
                     "queue_sample": [t.replace("knot-", "") for t in obs_open[:40]]}
    except Exception:
        pass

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
        "pass": pass_view,
        "groups": groups,
        "bandslice": bandslice,
        "ladder": {"records": ladder_records, "recent": ladder_tail, "hit": ladder_hit},
        "recent_commits": commits,
        "history": hist,
        "repo": "FL1105/open-math-agent-work",
    }
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps({"wrote": OUT, "certified": n, "history_points": len(hist)}))

if __name__ == "__main__":
    main()
