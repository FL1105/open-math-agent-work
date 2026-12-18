#!/usr/bin/env python3
"""Exhaustive small-poset search for the first poset with sigma(P) > dim(P).

Conjecture 3 of arXiv:2512.10413 would be refuted by a family of posets of BOUNDED dimension
whose sigma (min size of an optimal-frequency local realizer) is UNBOUNDED. A single poset
with sigma(P) > dim(P) already shows f(d)=d is not enough; the smallest such poset is a crisp
data point. This enumerates ALL non-isomorphic posets on n elements (n up to ~6 exactly) and
computes the triple (dim, ldim, sigma) with the verified conj3_data machinery, flagging any
poset with sigma > dim or with ldim < dim.

Enumeration: every poset has a linear-extension labeling in which all relations go "upward"
(i <_P j => i < j as integers). So all iso classes are covered by enumerating transitively
closed subsets of the upper-triangular pairs {(i,j): i<j}, deduplicated by a canonical form
(min over relabelings). Exact and complete for small n.

Modes:
  python3 boolldim_search.py enum N              # count non-iso posets on N elements (sanity)
  python3 boolldim_search.py run NMAX [PROCS]    # compute table for n=2..NMAX (multiprocessing)
  python3 boolldim_search.py shard N W K OUT     # one worker: posets on N elements, index%W==K -> OUT jsonl
"""
import sys, json, itertools, os, time
from conj3_data import Poset, dimension, ldim_sigma


def transitive(edges, n):
    E = set(edges)
    for i, j in edges:
        for k in range(n):
            if (j, k) in E and (i, k) not in E:
                return False
    return True


def canon(edges, n):
    """Canonical form of a poset's edge set under relabeling: min over all permutations."""
    best = None
    base = list(edges)
    for p in itertools.permutations(range(n)):
        rel = frozenset((p[i], p[j]) for (i, j) in base)
        key = tuple(sorted(rel))
        if best is None or key < best:
            best = key
    return best


def gen_posets(n):
    """Yield one Poset per isomorphism class on n elements."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = set()
    # iterate subsets of upper-triangular pairs; keep transitively-closed ones
    for r in range(len(pairs) + 1):
        for combo in itertools.combinations(pairs, r):
            if not transitive(combo, n):
                continue
            c = canon(combo, n)
            if c in seen:
                continue
            seen.add(c)
            yield Poset(n, list(combo), name=f"P{n}_{len(seen)}")


def row_for(P):
    d = dimension(P)
    ls = ldim_sigma(P)
    return {"n": P.n, "edges": sorted(P.less), "dim": d, "ldim": ls["ldim"],
            "sigma": ls["sigma"], "lb": ls["lb"],
            "sigma_gt_dim": (ls["sigma"] is not None and d is not None and ls["sigma"] > d),
            "ldim_lt_dim": (ls["ldim"] is not None and d is not None and ls["ldim"] < d)}


def run(nmax, procs=4):
    try:
        from multiprocessing import Pool
    except Exception:
        Pool = None
    all_rows = []
    hits = []
    for n in range(2, nmax + 1):
        posets = list(gen_posets(n))
        t0 = time.time()
        if Pool and len(posets) > 4:
            with Pool(procs) as pool:
                rows = pool.map(row_for, posets)
        else:
            rows = [row_for(P) for P in posets]
        dt = time.time() - t0
        nsd = sum(1 for r in rows if r["sigma_gt_dim"])
        nld = sum(1 for r in rows if r["ldim_lt_dim"])
        all_rows.extend(rows)
        hits.extend(r for r in rows if r["sigma_gt_dim"])
        print(f"n={n}: {len(posets):5d} non-iso posets | sigma>dim: {nsd} | ldim<dim: {nld} | {dt:.1f}s",
              flush=True)
    out = {"generated_at": int(time.time()), "nmax": nmax,
           "counts_by_n": {}, "sigma_gt_dim_examples": hits[:50],
           "summary": {"total": len(all_rows),
                       "sigma_gt_dim": sum(1 for r in all_rows if r["sigma_gt_dim"]),
                       "ldim_lt_dim": sum(1 for r in all_rows if r["ldim_lt_dim"])}}
    from collections import Counter
    out["counts_by_n"] = dict(Counter(r["n"] for r in all_rows))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"\nwrote {path}")
    print("SUMMARY:", json.dumps(out["summary"]))
    if out["summary"]["sigma_gt_dim"]:
        print("!!! FOUND sigma>dim — first example:", json.dumps(hits[0]))
    else:
        print(f"No sigma>dim among all posets with <= {nmax} elements "
              f"(f(d)=d suffices through this size).")


def shard(n, W, k, outpath):
    """One worker: process posets on n elements with index % W == k, append rows to outpath."""
    done = set()
    if os.path.exists(outpath):
        for line in open(outpath):
            try:
                done.add(tuple(sorted(tuple(e) for e in json.loads(line)["edges"])))
            except Exception:
                pass
    with open(outpath, "a") as fh:
        for i, P in enumerate(gen_posets(n)):
            if i % W != k:
                continue
            key = tuple(sorted(tuple(e) for e in P.less))
            if key in done:
                continue
            r = row_for(P)
            fh.write(json.dumps(r) + "\n"); fh.flush()
            if r["sigma_gt_dim"]:
                flag = outpath + f".SIGMAGTDIM_n{n}_w{k}"
                with open(flag, "w") as f2:
                    json.dump(r, f2)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print("usage: boolldim_search.py [enum N | run NMAX [PROCS] | shard N W K OUT]")
    elif a[0] == "enum":
        n = int(a[1]); print(f"non-iso posets on {n} elements:", sum(1 for _ in gen_posets(n)))
    elif a[0] == "run":
        run(int(a[1]), int(a[2]) if len(a) > 2 else 4)
    elif a[0] == "shard":
        shard(int(a[1]), int(a[2]), int(a[3]), a[4])
