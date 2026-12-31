#!/usr/bin/env python3
"""Regenerate site/data.js from entries.json and results.jsonl. Add an entry to entries.json, then run this."""
import json, os, time
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H)
res = [json.loads(l) for l in open(os.path.join(P, "results.jsonl"))]
def total(n, lo=3): return 1 if n == 0 else sum(total(n - x, x) for x in range(lo, n + 1))
orders = []
for n in sorted({d["n"] for d in res}):
    r = [d for d in res if d["n"] == n]
    orders.append(dict(n=n, total=total(n), **{s: sum(d["status"] == s for d in r) for s in ("found", "none", "timeout")}))
demos = [[d["n"], d["cycles"], d["base"]] for d in res if d["status"] == "found" and d["n"] <= 23]
data = dict(updated=int(time.time()), entries=json.load(open(os.path.join(P, "entries.json"))), orders=orders, demos=demos)
with open(os.path.join(H, "data.js"), "w") as o: o.write("onData(" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ")\n")
