#!/usr/bin/env python3
# Rotation-symmetric Boolean function (RSBF) search on n=11 for high nonlinearity.
# NL = 2^(n-1) - max|W|/2.  Target 996  <=>  max|W| <= 56  (beats quadratic bound 64 -> NL 992).
# Steepest-descent over the 188 cyclic orbits, random restarts + plateau walks.
import numpy as np, random, time, sys, json

n = 11; N = 1 << n
def rot(x): return ((x << 1) & (N - 1)) | (x >> (n - 1))

orbit_id = [-1] * N; reps = []
for x in range(N):
    if orbit_id[x] == -1:
        oid = len(reps); reps.append(x); y = x
        while orbit_id[y] == -1:
            orbit_id[y] = oid; y = rot(y)
g = len(reps)
orbit_id = np.array(orbit_id)
# positions per orbit (for incremental knowledge) and orbit sizes
print("n=%d  N=%d  orbits g=%d" % (n, N, g), flush=True)

def fwht(a):
    a = a.astype(np.int64).copy(); h = 1; m = len(a)
    while h < m:
        a = a.reshape(m // (2 * h), 2, h)
        top = a[:, 0, :].copy(); bot = a[:, 1, :].copy()
        a[:, 0, :] = top + bot; a[:, 1, :] = top - bot
        a = a.reshape(m); h *= 2
    return a

def maxabs(ov):
    tt = ov[orbit_id]
    f = 1 - 2 * tt
    W = fwht(f)
    return int(np.max(np.abs(W)))

def search(budget_s, seed):
    rng = random.Random(seed); npr = np.random.RandomState(seed)
    best_ov = None; best_m = 10 ** 9
    t0 = time.time()
    while time.time() - t0 < budget_s:
        ov = npr.randint(0, 2, size=g).astype(np.int64)   # random restart
        cur = maxabs(ov)
        stall = 0
        while time.time() - t0 < budget_s:
            # steepest descent: try all single-orbit flips, pick best improvement (ties: plateau)
            improved = False; bestflip = -1; bestval = cur; plateau = []
            for i in range(g):
                ov[i] ^= 1
                v = maxabs(ov)
                ov[i] ^= 1
                if v < bestval:
                    bestval = v; bestflip = i; improved = True
                elif v == cur:
                    plateau.append(i)
            if improved:
                ov[bestflip] ^= 1; cur = bestval; stall = 0
            elif plateau and stall < 25:
                ov[rng.choice(plateau)] ^= 1; stall += 1   # plateau walk
            else:
                break
            if cur < best_m:
                best_m = cur; best_ov = ov.copy()
                print("  seed %d: max|W|=%d  NL=%d  (t=%.0fs)" % (seed, best_m, N // 2 - best_m // 2, time.time() - t0), flush=True)
                if best_m <= 56:
                    return best_ov, best_m
    return best_ov, best_m

if __name__ == "__main__":
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    nseeds = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    glob_ov = None; glob_m = 10 ** 9
    per = max(20, budget // nseeds)
    for s in range(nseeds):
        ov, m = search(per, 1000 + s)
        if m < glob_m:
            glob_m = m; glob_ov = ov
            if glob_m <= 56: break
    NL = N // 2 - glob_m // 2
    print("BEST overall: max|W|=%d  NL=%d  (target 996 <=> max|W|<=56; bound 992 <=> 64)" % (glob_m, NL), flush=True)
    if glob_ov is not None:
        tt = glob_ov[orbit_id]
        bits = "".join(str(int(b)) for b in tt)
        hexstr = "%0*x" % (N // 4, int(bits, 2))
        json.dump({"truth_table": hexstr, "nl": int(NL), "maxabs": int(glob_m)},
                  open("/tmp/claude-0/s/996859327849/scratchpad/codes/nl11.json", "w"))
        # independent re-verify
        tt2 = np.array([(int(hexstr, 16) >> (N - 1 - k)) & 1 for k in range(N)])
        W = fwht(1 - 2 * tt2); mv = int(np.max(np.abs(W)))
        print("re-verify from hex: max|W|=%d NL=%d  weight=%d (balanced? %s)" %
              (mv, N // 2 - mv // 2, int(tt2.sum()), tt2.sum() == N // 2))
        print("wrote nl11.json")
