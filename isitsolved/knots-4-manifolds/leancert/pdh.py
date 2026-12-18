#!/usr/bin/env python3
"""Proof-dev harness (pdh) — a live, stepwise Lean driver + a persistent branch/dead-end ledger.

Idea (per Bryce): keep a concrete, resumable path to each proof.  Every node is a goal; every
attempt (a Lean snippet / tactic) is run and its result recorded; dead-ends are marked `failed`
so they are never retried, and alternatives live as sibling branches.  The ledger persists in
proof_ledger.json so progress + dead-ends survive across sessions.

This harness is for CHECKING/FORMALISING (its sweet spot).  It does not discover geometric
witnesses — the Python object-search lanes do that; Lean certifies.

Two run contexts:
  - "core"    : plain Lean 4 (no Mathlib).  Used for KnotCert/KnotAlex.  Fast.
  - "mathlib" : Lean + Mathlib, via `lake env lean` inside the leanalg project.

Usage:
  pdh.py check   core|mathlib  <file.lean>        # run a Lean file, print ok + messages
  pdh.py try     core|mathlib  "<lean snippet>"   # run an inline snippet
  pdh.py auto    core|mathlib  "<goal type>"      # try a menu of closing tactics, report which work
  pdh.py add     "<title>" "<goal>" [parent_id]   # add a ledger node
  pdh.py attempt <id> core|mathlib "<snippet>"    # run snippet, append result to node, set status
  pdh.py status  <id> proved|failed|blocked|open  # set a node's status by hand
  pdh.py tree                                     # print the ledger as a tree
  pdh.py frontier                                 # list open leaf goals (what to work on next)
"""
import os, sys, json, subprocess, tempfile, time

ROOT = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(ROOT, "proof_ledger.json")
ELAN = os.environ.get("ELAN_HOME", "/tmp/claude-0/s/996859327849/scratchpad/elan")
LEANBIN = os.path.join(ELAN, "bin")
LEANALG = os.environ.get("LEANALG", "/tmp/claude-0/s/996859327849/scratchpad/leanalg")

CORE_PREAMBLE = "import KnotAlex\nopen KnotAlex\n"
MATHLIB_PREAMBLE = "import Mathlib\n"

def _env():
    e = dict(os.environ)
    e["PATH"] = LEANBIN + os.pathsep + e.get("PATH", "")
    return e

def run_lean(context: str, code: str, timeout=300):
    """Run `code` as a Lean file in the given context. Returns (ok, messages)."""
    e = _env()
    with tempfile.TemporaryDirectory() as td:
        if context == "mathlib":
            f = os.path.join(LEANALG, "_pdh_tmp.lean")
            open(f, "w").write(code)
            try:
                p = subprocess.run(["lake", "env", "lean", f], cwd=LEANALG, env=e,
                                   capture_output=True, text=True, timeout=timeout)
            finally:
                try: os.remove(f)
                except OSError: pass
        else:  # core: run against the compiled KnotAlex olean in leancert/
            f = os.path.join(td, "Tmp.lean")
            open(f, "w").write(code)
            e2 = dict(e); e2["LEAN_PATH"] = ROOT + os.pathsep + e.get("LEAN_PATH", "")
            p = subprocess.run(["lean", f], cwd=ROOT, env=e2,
                               capture_output=True, text=True, timeout=timeout)
        out = (p.stdout or "") + (p.stderr or "")
        ok = (p.returncode == 0) and ("error:" not in out)
        return ok, out.strip()

PREAMBLE = {"core": CORE_PREAMBLE, "mathlib": MATHLIB_PREAMBLE}

def _wrap(context, snippet):
    return PREAMBLE.get(context, "") + "\n" + snippet

# menu of closing tactics for `auto`
AUTO_TACTICS = ["decide", "native_decide", "rfl", "simp", "omega", "aesop", "exact?", "norm_num"]

def load():
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"nodes": [], "next_id": 1}

def save(L):
    json.dump(L, open(LEDGER, "w"), indent=1)

def node(L, nid):
    for n in L["nodes"]:
        if n["id"] == nid: return n
    return None

def cmd_check(context, path):
    ok, msg = run_lean(context, open(path).read())
    print("OK" if ok else "FAIL"); print(msg[:4000])

def cmd_try(context, snippet):
    ok, msg = run_lean(context, _wrap(context, snippet))
    print("OK" if ok else "FAIL"); print(msg[:4000])

def cmd_auto(context, goal):
    print(f"goal: {goal}")
    for t in AUTO_TACTICS:
        snip = f"example : {goal} := by {t}" if t != "exact?" else f"example : {goal} := by exact?"
        ok, msg = run_lean(context, _wrap(context, snip), timeout=120)
        tag = "WORKS" if ok else "no"
        extra = "" if ok else ("  (" + msg.splitlines()[-1][:80] + ")" if msg else "")
        print(f"  {t:12s} {tag}{extra}")

def cmd_add(title, goal, parent=None):
    L = load(); nid = L["next_id"]; L["next_id"] += 1
    L["nodes"].append({"id": nid, "title": title, "goal": goal, "status": "open",
                       "parent": int(parent) if parent else None, "attempts": []})
    save(L); print(f"added node {nid}: {title}")

def cmd_attempt(nid, context, snippet):
    L = load(); n = node(L, int(nid))
    if not n: print("no such node"); return
    ok, msg = run_lean(context, _wrap(context, snippet))
    n["attempts"].append({"ctx": context, "snippet": snippet, "ok": ok,
                          "msg": msg[:800], "ts": int(time.time())})
    if ok: n["status"] = "proved"
    save(L); print(("OK -> proved" if ok else "FAIL (recorded as attempt)")); print(msg[:2000])

def cmd_status(nid, st):
    L = load(); n = node(L, int(nid))
    if not n: print("no such node"); return
    n["status"] = st; save(L); print(f"node {nid} -> {st}")

def cmd_tree():
    L = load(); byp = {}
    for n in L["nodes"]: byp.setdefault(n["parent"], []).append(n)
    def pr(pid, d):
        for n in sorted(byp.get(pid, []), key=lambda x: x["id"]):
            mark = {"proved":"✓","failed":"✗","blocked":"⊘","open":"·"}.get(n["status"],"?")
            print("  "*d + f"{mark} [{n['id']}] {n['title']}  ({len(n['attempts'])} attempts)")
            pr(n["id"], d+1)
    pr(None, 0)

def cmd_frontier():
    L = load(); haskid = {n["parent"] for n in L["nodes"]}
    for n in L["nodes"]:
        if n["status"] == "open" and n["id"] not in haskid:
            print(f"[{n['id']}] {n['title']} :: {n['goal']}")

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    c = a[0]
    if c == "check":    cmd_check(a[1], a[2])
    elif c == "try":    cmd_try(a[1], a[2])
    elif c == "auto":   cmd_auto(a[1], a[2])
    elif c == "add":    cmd_add(a[1], a[2], a[3] if len(a) > 3 else None)
    elif c == "attempt":cmd_attempt(a[1], a[2], a[3])
    elif c == "status": cmd_status(a[1], a[2])
    elif c == "tree":   cmd_tree()
    elif c == "frontier": cmd_frontier()
    else: print(__doc__)

if __name__ == "__main__":
    main()
