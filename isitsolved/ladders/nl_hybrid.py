#!/usr/bin/env python3
# n=11 RSBF nonlinearity: hybrid search minimizing a SMOOTH graded objective
# G(f) = sum_w |W(w)|^4  (dominated by the largest coefficients, so flattening the
# spectrum == pushing max|W| down, but with a gradient everywhere -- unlike max alone).
# steepest descent -> simulated annealing (escape) -> steepest-descent polish, many restarts.
# target: max|W| <= 56  <=>  NL 996  (quadratic bound 64 <=> 992).
import numpy as np, time, sys, json

n = 11; N = 1 << n
def rot(x): return ((x << 1) & (N - 1)) | (x >> (n - 1))
orbit_id = [-1] * N; reps = []
for x in range(N):
    if orbit_id[x] == -1:
        oid = len(reps); reps.append(x); y = x
        while orbit_id[y] == -1:
            orbit_id[y] = oid; y = rot(y)
g = len(reps); orbit_id = np.array(orbit_id)

def fwht(a):
    a = a.astype(np.int64).copy(); h = 1; m = len(a)
    while h < m:
        a = a.reshape(m // (2 * h), 2, h)
        t = a[:, 0, :].copy(); b = a[:, 1, :].copy()
        a[:, 0, :] = t + b; a[:, 1, :] = t - b
        a = a.reshape(m); h *= 2
    return a
def spec(ov): return fwht(1 - 2 * ov[orbit_id])
def G(W): Wf = W.astype(np.float64); return float(np.sum(Wf * Wf * Wf * Wf))
def mx(W): return int(np.max(np.abs(W)))

def steepest(ov, rng, max_steps=400):
    W = spec(ov); c = G(W); best = mx(W)
    for _ in range(max_steps):
        bi = -1; bc = c
        for i in range(g):
            ov[i] ^= 1; w2 = spec(ov); c2 = G(w2); ov[i] ^= 1
            if c2 < bc: bc = c2; bi = i
        if bi < 0: break
        ov[bi] ^= 1; c = bc; best = min(best, mx(spec(ov)))
    return ov, c

def anneal(ov, rng, T0, cool, inner, rounds):
    W = spec(ov); c = G(W); bm = mx(W); bov = ov.copy(); T = T0
    for r in range(rounds):
        for _ in range(inner):
            i = rng.randint(g); ov[i] ^= 1
            W2 = spec(ov); c2 = G(W2)
            if c2 <= c or rng.random_sample() < np.exp(-(c2 - c) / max(T * c, 1e-9)):
                c = c2; W = W2; m = mx(W)
                if m < bm: bm = m; bov = ov.copy()
            else:
                ov[i] ^= 1
        T *= cool
    return bov, bm

if __name__ == "__main__":
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    t0 = time.time(); gm = 10**9; gov = None; seed = 0
    while time.time() - t0 < budget:
        rng = np.random.RandomState(20000 + seed); seed += 1
        ov = rng.randint(0, 2, size=g).astype(np.int64)
        ov, _ = steepest(ov, rng, 200)
        ov, m1 = anneal(ov, rng, T0=0.02, cool=0.92, inner=3000, rounds=40)
        ov, _ = steepest(ov, rng, 200)
        m = mx(spec(ov)); m = min(m, m1)
        # keep the actual polished ov's max as the candidate to store
        mm = mx(spec(ov))
        if mm < gm:
            gm = mm; gov = ov.copy()
            print("restart %d: max|W|=%d  NL=%d  (t=%.0fs)" % (seed, gm, N//2 - gm//2, time.time()-t0), flush=True)
            if gm <= 56: break
    NL = N // 2 - gm // 2
    print("BEST: max|W|=%d  NL=%d  (992<=>64, 996<=>56)" % (gm, NL), flush=True)
    if gov is not None:
        tt = gov[orbit_id]; bits = "".join(str(int(b)) for b in tt)
        hx = "%0*x" % (N // 4, int(bits, 2))
        tt2 = np.array([(int(hx, 16) >> (N - 1 - j)) & 1 for j in range(N)])
        W = fwht(1 - 2 * tt2); mv = mx(W)
        print("re-verify hex: max|W|=%d NL=%d weight=%d" % (mv, N//2 - mv//2, int(tt2.sum())), flush=True)
        json.dump({"truth_table": hx, "nl": int(NL), "maxabs": int(gm)},
                  open("/tmp/claude-0/s/996859327849/scratchpad/codes/nl11.json", "w"))
        print("wrote nl11.json", flush=True)
