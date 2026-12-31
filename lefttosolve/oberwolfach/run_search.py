#!/usr/bin/env python3
"""Search every cycle type of the given orders n = 3 mod 4; resumes from results.jsonl.
usage: run_search.py SECONDS_PER_TYPE n [n ...]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "results.jsonl"); B = os.path.join(H, "starter")
def parts(r, lo=3):
    if r == 0: yield []
    for x in range(lo, r + 1):
        for p in parts(r - x, x): yield [x] + p
def independent_check(d):
    """Re-verify a base factor without the C++ code: its m translates must cover K_n exactly once."""
    n, m, seen = d["n"], (d["n"] - 1) // 2, set()
    assert sorted(d["cycles"]) == d["type"] and sorted(d["base"]) == list(range(n))
    for t in range(m):
        f = lambda v: v if v == 2 * m else v // m * m + (v % m + t) % m
        s = 0
        for c in d["cycles"]:
            cyc = [f(v) for v in d["base"][s:s + c]]; s += c
            for a, b in zip(cyc, cyc[1:] + cyc[:1]):
                e = frozenset((a, b)); assert len(e) == 2 and e not in seen; seen.add(e)
    assert len(seen) == n * (n - 1) // 2
def main():
    subprocess.run(["g++", "-O2", "-o", B, B + ".cpp"], check=True)
    T, done = sys.argv[1], {}
    if os.path.exists(R):
        for l in open(R): d = json.loads(l); done[tuple(d["type"])] = d
    todo = [p for n in map(int, sys.argv[2:]) for p in parts(n)
            if done.get(tuple(p), {}).get("status", "timeout") == "timeout"]
    run = lambda p: json.loads(subprocess.run([B, T, *map(str, p)], capture_output=True, text=True, check=True).stdout)
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        for f in as_completed([ex.submit(run, p) for p in todo]):
            d = f.result()
            if d["status"] == "found": independent_check(d)
            done[tuple(d["type"])] = d
            with open(R + ".tmp", "w") as o:
                for d in sorted(done.values(), key=lambda d: (d["n"], d["type"])): o.write(json.dumps(d, separators=(",", ":")) + "\n")
            os.replace(R + ".tmp", R)
main()
