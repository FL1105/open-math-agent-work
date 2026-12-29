#!/usr/bin/env python3
"""Cap sets in F_3^n: construction + independent verification.
A cap = subset with no 3 distinct points x,y,z with x+y+z=0 (mod 3).
Check: for all distinct x,y in S, -(x+y) mod 3 must NOT be in S (it is automatically != x,y)."""
import random

def cap_ok(S):
    """S: iterable of tuples over {0,1,2}. Returns (ok, witness_or_None)."""
    Sset = set(map(tuple, S))
    L = list(Sset)
    for i in range(len(L)):
        x = L[i]
        for j in range(i+1, len(L)):
            y = L[j]
            z = tuple((-(x[k]+y[k])) % 3 for k in range(len(x)))
            if z != x and z != y and z in Sset:
                return False, (x, y, z)
    return True, None

def greedy_cap(n, restarts=300, seed=0):
    rng = random.Random(seed)
    pts = [tuple((i//(3**k))%3 for k in range(n)) for i in range(3**n)]
    best = []
    for _ in range(restarts):
        order = pts[:]; rng.shuffle(order)
        S = []; Sset = set()
        for p in order:
            ok = True
            for x in S:
                z = tuple((-(p[k]+x[k])) % 3 for k in range(n))
                if z in Sset and z != p and z != x:
                    ok = False; break
            if ok:
                S.append(p); Sset.add(p)
        if len(S) > len(best):
            best = S
    return best

def product_cap(A, B):
    """A in F_3^a, B in F_3^b -> A x B in F_3^(a+b)."""
    return [tuple(list(a)+list(b)) for a in A for b in B]

if __name__ == "__main__":
    import sys, time
    # (0) re-verify the product theorem on a small case: product of two dim-2 4-caps is a dim-4 cap
    A2 = greedy_cap(2, restarts=50, seed=1)
    print("dim2 cap size:", len(A2), "ok:", cap_ok(A2)[0])
    P = product_cap(A2, A2)
    print("product dim4 size:", len(P), "is cap:", cap_ok(P)[0], "(expect size", len(A2)**2, ")")
    # (1) component caps by search
    for n, r in [(3,200),(4,400),(5,250),(6,120)]:
        t=time.time(); C = greedy_cap(n, restarts=r, seed=n)
        ok = cap_ok(C)[0]
        print(f"dim{n}: best size {len(C)}  cap_ok={ok}  ({time.time()-t:.1f}s, {r} restarts)")
