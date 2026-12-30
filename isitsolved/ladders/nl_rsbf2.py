#!/usr/bin/env python3
# n=11 RSBF nonlinearity via simulated annealing on the Clark-Jacob-Maitra-Stanica
# cost  C = sum_w ( | |W(w)| - X | )^R , which pulls the whole Walsh spectrum toward
# magnitude X and so drives max|W| down past the quadratic bound (64 -> 56 => NL 992 -> 996).
import numpy as np, random, time, sys, json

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

def spectrum(ov):
    return fwht(1 - 2 * ov[orbit_id])

def cost(W, X, R):
    return float(np.sum(np.abs(np.abs(W) - X) ** R))

def anneal(budget_s, seed, X, R, T0, cool):
    rng = np.random.RandomState(seed)
    ov = rng.randint(0, 2, size=g).astype(np.int64)
    W = spectrum(ov); c = cost(W, X, R); m = int(np.max(np.abs(W)))
    best_ov = ov.copy(); best_m = m
    T = T0; t0 = time.time(); step = 0; since = 0
    while time.time() - t0 < budget_s:
        for _ in range(2000):
            i = rng.randint(g); ov[i] ^= 1
            W2 = spectrum(ov); c2 = cost(W2, X, R)
            if c2 <= c or rng.rand() < np.exp(-(c2 - c) / max(T, 1e-9)):
                c = c2; W = W2
                mm = int(np.max(np.abs(W)))
                if mm < best_m:
                    best_m = mm; best_ov = ov.copy(); since = 0
            else:
                ov[i] ^= 1
            step += 1
        T *= cool; since += 1
        if since > 30:                      # reheat on stall
            T = T0 * (0.3 + 0.7 * random.random()); since = 0
    return best_ov, best_m

if __name__ == "__main__":
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    configs = [(56, 3, 120.0, 0.95), (52, 3, 100.0, 0.95),
               (60, 3, 140.0, 0.93), (56, 2, 80.0, 0.95),
               (48, 3, 90.0, 0.96), (56, 3, 200.0, 0.90)]
    per = max(30, budget // len(configs))
    gm = 10 ** 9; gov = None
    for k, (X, R, T0, cl) in enumerate(configs):
        ov, m = anneal(per, 7000 + k, X, R, T0, cl)
        nl = N // 2 - m // 2
        print("cfg X=%d R=%d: best max|W|=%d  NL=%d" % (X, R, m, nl), flush=True)
        if m < gm:
            gm = m; gov = ov
        if gm <= 56: break
    NL = N // 2 - gm // 2
    print("BEST: max|W|=%d NL=%d  (992<=>64, 996<=>56)" % (gm, NL), flush=True)
    if gov is not None:
        tt = gov[orbit_id]; bits = "".join(str(int(b)) for b in tt)
        hx = "%0*x" % (N // 4, int(bits, 2))
        tt2 = np.array([(int(hx, 16) >> (N - 1 - j)) & 1 for j in range(N)])
        W = fwht(1 - 2 * tt2); mv = int(np.max(np.abs(W)))
        print("re-verify hex: max|W|=%d NL=%d weight=%d" % (mv, N // 2 - mv // 2, int(tt2.sum())), flush=True)
        json.dump({"truth_table": hx, "nl": int(NL), "maxabs": int(gm)},
                  open("/tmp/claude-0/s/996859327849/scratchpad/codes/nl11.json", "w"))
        print("wrote nl11.json", flush=True)
