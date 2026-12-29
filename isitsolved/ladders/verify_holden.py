#!/usr/bin/env python3
# Independent cap verifier (my own code). Reads a CSV of vectors over {0,1,2} (one row per
# vector, a header row that is skipped), checks: entries in {0,1,2}; all distinct; and the
# cap property -- for every unordered pair {x,y}, the unique third collinear point
# z = (-(x+y)) mod 3 is NOT in the set. (That is exactly: no 3 distinct points sum to 0 mod 3.)
import sys, csv

def load(path):
    rows = []
    with open(path, newline="") as f:
        r = csv.reader(f)
        header = next(r)  # skip header
        for line in r:
            if not line:
                continue
            vec = tuple(int(x) % 3 for x in line)
            rows.append(vec)
    return header, rows

def verify(path):
    header, V = load(path)
    n = len(header)
    # 1. entries in range (already %3) and width consistent
    assert all(len(v) == n for v in V), "inconsistent width"
    assert all(all(c in (0,1,2) for c in v) for v in V), "entry out of {0,1,2}"
    # 2. distinct
    S = set(V)
    dup = len(V) - len(S)
    # 3. cap property
    bad = None
    Vl = list(S)
    m = len(Vl)
    for i in range(m):
        x = Vl[i]
        for j in range(i+1, m):
            y = Vl[j]
            z = tuple((-(x[k]+y[k])) % 3 for k in range(n))
            if z != x and z != y and z in S:
                bad = (x, y, z)
                break
        if bad:
            break
    return {"file": path, "dim": n, "rows": len(V), "distinct": len(S),
            "duplicates": dup, "is_cap": bad is None, "violation": bad}

if __name__ == "__main__":
    for p in sys.argv[1:]:
        res = verify(p)
        print(f"{res['file']}: dim={res['dim']} rows={res['rows']} distinct={res['distinct']} "
              f"dups={res['duplicates']} IS_CAP={res['is_cap']}"
              + ("" if res['is_cap'] else f" VIOLATION={res['violation']}"))
