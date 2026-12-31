#!/usr/bin/env python3
"""Cyclic edge-connectivity of small cubic graphs (graph6 on stdin, extra fields ignored)."""
import sys
from snarks_lib import g6
for line in sys.stdin:
    f = line.split(); s = f[-1]; n, E = g6(s)
    best = None
    for S in range(1, 1 << (n - 1)):          # vertex n-1 always outside S
        c = bin(S).count("1")
        if c < 5 or c > n - 5: continue        # girth >= 5: a side with a cycle has >= 5 vertices
        eS = eT = 0
        for a, b in E:
            ia, ib = S >> a & 1, S >> b & 1
            if ia and ib: eS += 1
            elif not ia and not ib: eT += 1
        if eS >= c and eT >= n - c:            # both sides contain a cycle (cubic: e >= v iff not a forest... enough here)
            cut = 3 * c - 2 * eS
            if best is None or cut < best: best = cut
    print(" ".join(f[:-1]), "cyclic_conn", best, s)
