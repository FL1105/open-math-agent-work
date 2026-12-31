#!/usr/bin/env python3
"""Read graph6 cubic graphs on stdin; for each bridgeless one that is not 3-edge-colourable, print
its order, number of perfect matchings, colouring defect (min edges uncovered by 3 perfect matchings),
and perfect matching index pi (fewest perfect matchings covering all edges; 6 means > 5)."""
import sys, itertools
def g6(line):
    d = [c - 63 for c in line.strip().encode()]; n = d[0]; bits = []
    for x in d[1:]: bits += [(x >> (5 - i)) & 1 for i in range(6)]
    E, k = [], 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: E.append((i, j))
            k += 1
    return n, E
def matchings(n, E):
    inc = [[] for _ in range(n)]
    for k, (a, b) in enumerate(E): inc[a].append(k); inc[b].append(k)
    out = []
    def rec(used, m):
        v = next((v for v in range(n) if not used >> v & 1), None)
        if v is None: out.append(m); return
        for k in inc[v]:
            a, b = E[k]; w = b if a == v else a
            if not used >> w & 1: rec(used | 1 << v | 1 << w, m | 1 << k)
    rec(0, 0); return out
def bridgeless(n, E):
    for k in range(len(E)):
        adj = [[] for _ in range(n)]
        for j, (a, b) in enumerate(E):
            if j != k: adj[a].append(b); adj[b].append(a)
        seen, st = {E[k][0]}, [E[k][0]]
        while st:
            for w in adj[st.pop()]:
                if w not in seen: seen.add(w); st.append(w)
        if E[k][1] not in seen: return False
    return True
def analyse(n, E):
    P = matchings(n, E); full = (1 << len(E)) - 1
    S = set(P)
    col = any((full ^ a ^ b) in S for a in P for b in P if not a & b)
    if col: return None
    defect = min(bin(full & ~(a | b | c)).count("1") for a, b, c in itertools.combinations_with_replacement(P, 3))
    pi = 6
    for k in (4, 5):
        if any(full == (lambda u: u)(sum_or(t)) for t in itertools.combinations(P, k)): pi = k; break
    return len(P), defect, pi
def sum_or(t):
    u = 0
    for x in t: u |= x
    return u
for line in sys.stdin:
    if not line.strip() or line.startswith(">"): continue
    n, E = g6(line)
    if not bridgeless(n, E): continue
    r = analyse(n, E)
    if r: print(n, *r, line.strip(), flush=True)
