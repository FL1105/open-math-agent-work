#!/usr/bin/env python3
"""Regenerate site/data.js from entries.json, results/q*.txt and curve_q4.txt."""
import glob, json, os, re, time
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H)
PAIRS = {3: [(1,2)], 4: [(1,3)], 5: [(1,2),(1,3),(4,2),(4,3)], 7: [(1,3),(2,3),(4,3),(1,5)],
         8: [(1,3),(1,5),(1,7)], 12: [(1,5),(1,7),(1,11)], 24: [(1,5),(1,23)]}
rows = []
for f in sorted(glob.glob(os.path.join(P, "results", "q*.txt")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0])):
    q = int(re.findall(r"\d+", os.path.basename(f))[0]); lines = [l.split() for l in open(f) if l.strip()]
    if not lines: continue
    for i, (a, b) in enumerate(PAIRS[q]):
        rows.append(dict(q=q, a=a, b=b, x=int(lines[-1][0]), d=[[int(l[0]), float(l[i + 1])] for l in lines if int(l[0]) >= 10**6]))
curve = [[float(v) for v in l.split()] for l in open(os.path.join(P, "curve_q4.txt")) if "1e+09" not in l]
data = dict(updated=int(time.time()), entries=json.load(open(os.path.join(P, "entries.json"))), densities=rows, curve=curve)
with open(os.path.join(H, "data.js"), "w") as o: o.write("onData(" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ")\n")
