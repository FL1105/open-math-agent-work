#!/usr/bin/env python3
"""In-container health digest for the periodic self-review loop. Read-only: it changes nothing,
it only surfaces a compact picture so the (infrequent) review wake can reason cheaply and decide
on at most one safe improvement. Persists a little history in selfcheck_state.json to detect
plateaus and progress deltas across reviews."""
import warnings; warnings.filterwarnings("ignore")
import json, os, re, time, glob, subprocess, shutil, collections

KN = "/tmp/claude-0/s/996859327849/scratchpad/knots"
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"
STATE = os.path.join(KN, "selfcheck_state.json")

def pgrep(pat):
    try: return len(subprocess.check_output(["pgrep", "-f", pat]).split())
    except Exception: return 0

def tails(globpat, n=400):
    out = []
    for f in glob.glob(os.path.join(KN, globpat)):
        try: out += open(f, errors="ignore").read().splitlines()[-n:]
        except Exception: pass
    return out

def main():
    now = int(time.time())
    certs = json.load(open(CJ))
    ncert = len(certs)

    procs = {"driver": pgrep("driver_auto.sh"), "escalation": pgrep("topo_escalate.py"),
             "bandslice": pgrep("band_slice.py"), "smoothup": pgrep("smoothup_lane.py"),
             "ladder": pgrep("ladder_loop.sh")}

    # escalation per-knot timing + outcomes this pass
    secs = []; found = 0; proc = 0
    if os.path.exists(os.path.join(KN, "te_out.jsonl")):
        for l in open(os.path.join(KN, "te_out.jsonl")):
            try:
                j = json.loads(l); proc += 1; secs.append(j.get("sec", 0))
                if j.get("found"): found += 1
            except Exception: pass
    secs.sort()
    timing = {}
    if secs:
        timing = {"n": len(secs), "median_s": secs[len(secs)//2], "max_s": secs[-1],
                  "over_1800s": sum(1 for s in secs if s > 1800)}

    level = open(os.path.join(KN, "te_level")).read().strip() if os.path.exists(os.path.join(KN, "te_level")) else "?"
    open_now = sum(1 for l in open(os.path.join(KN, "open_now.txt"))) if os.path.exists(os.path.join(KN, "open_now.txt")) else 0

    # correctness signals (should be ~0): verification rejects
    vfail = len(tails("verify_fail.log", 10000))
    bsreject = len(tails("bandslice_reject.log", 10000))

    # error signals in worker logs
    logtail = tails("te_*.log") + tails("bs_*.log") + tails("auto_driver.log")
    errs = sum(1 for ln in logtail if re.search(r"error|traceback|exception", ln, re.I))

    # disk
    du = 0
    for f in glob.glob(os.path.join(KN, "*")):
        try: du += os.path.getsize(f)
        except Exception: pass
    total, used, free = shutil.disk_usage(KN)
    markers = {"vdone": len(glob.glob(os.path.join(KN, "vdone/*"))),
               "smoothdone": len(glob.glob(os.path.join(KN, "smoothdone_*"))),
               "bsdone": len(glob.glob(os.path.join(KN, "bsdone_*")))}

    # history / plateau
    hist = []
    if os.path.exists(STATE):
        try: hist = json.load(open(STATE)).get("hist", [])
        except Exception: hist = []
    hist.append({"t": now, "ncert": ncert, "proc": proc, "bsdone": markers["bsdone"]})
    hist = hist[-60:]
    json.dump({"hist": hist}, open(STATE, "w"))
    # delta over last ~8h (previous recorded point)
    prev = hist[-2] if len(hist) >= 2 else None
    delta = {"since_prev_cert": ncert - prev["ncert"], "hours": round((now - prev["t"]) / 3600, 1)} if prev else {}
    dbs = (markers["bsdone"] - prev["bsdone"]) if (prev and prev.get("bsdone") is not None) else 1

    flags = []
    if procs["driver"] == 0: flags.append("DRIVER DOWN")
    # Topological escalation intentionally PAUSED (2026-12-18, user: all 4 cores on smooth) -> 0 is expected, not flagged.
    if procs["bandslice"] < 3: flags.append(f"bandslice shards low ({procs['bandslice']}/3)")
    if procs["smoothup"] == 0: flags.append("smoothup (Route-2 smooth) worker down")
    if vfail: flags.append(f"VERIFY REJECTS={vfail} (investigate correctness)")
    if errs > 5: flags.append(f"{errs} error lines in worker logs")
    if free < 300*1024*1024: flags.append(f"LOW DISK free={free//(1024*1024)}MB")
    if timing.get("over_1800s", 0) >= 3: flags.append(f"{timing['over_1800s']} knots exceed 30min/scan (CPU sink)")
    # Topo escalation is intentionally paused (all cores on smooth), so frozen topo certs are
    # expected and not alarming on their own. Only flag a genuine stall: no new certs AND the
    # smooth lanes making no new search attempts (bsdone marker count flat) over the window.
    if prev and delta.get("since_prev_cert") == 0 and dbs == 0 and delta.get("hours", 0) >= 6:
        flags.append(f"STALL: no new certs and no smooth-search progress (bsdone flat) in {delta['hours']}h at level {level}")

    print(json.dumps({
        "at": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(now)),
        "certified": ncert, "open_nonobstructed": open_now, "level": level,
        "procs": procs, "escalation": {"processed": proc, "found": found, "timing": timing},
        "correctness": {"verify_fail": vfail, "bandslice_reject": bsreject, "log_errors": errs},
        "disk": {"scratch_MB": du//(1024*1024), "free_MB": free//(1024*1024), "markers": markers},
        "progress_delta": delta,
        "FLAGS": flags or ["none — systems nominal"],
    }, indent=1))

if __name__ == "__main__":
    main()
