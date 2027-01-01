#!/usr/bin/env python3
"""Search L = 3*2^s for witnesses provable by the N+1 test: k = j + D with L/2 + 1 < j < L - D.
usage: search_hi.py s logfile   (appends 'PRP j= k=' lines and progress lines; resumable via 'done j' lines)"""
import sys, os, gmpy2, time
from multiprocessing import Pool
s = int(sys.argv[1]); LOG = sys.argv[2]; D = 2 ** s; L = 3 * D; FULL = (1 << L) - 1
P = gmpy2.primorial(10 ** 8)
done = set()
if os.path.exists(LOG):
    for line in open(LOG):
        if line.startswith("done "): done.add(int(line.split()[1]))
def sieve(j):
    N = FULL - (1 << j) - (1 << (j + D))
    return j if gmpy2.gcd(N, P) == 1 else None
def fermat(j):
    N = FULL - (1 << j) - (1 << (j + D))
    return j, gmpy2.powmod(3, N - 1, N) == 1
if __name__ == "__main__":
    js = [j for j in range(L // 2 + 2, L - D) if j not in done]
    with Pool(4) as pool:
        surv = [j for j in pool.imap(sieve, js, chunksize=64) if j is not None]
        with open(LOG, "a") as f: f.write("sieved %d of %d, %d survivors\n" % (len(js), L - D - L // 2 - 2, len(surv)))
        t0 = time.time()
        for n, (j, ok) in enumerate(pool.imap_unordered(fermat, surv), 1):
            with open(LOG, "a") as f:
                if ok: f.write("PRP j=%d k=%d\n" % (j, j + D))
                f.write("done %d\n" % j)
                if n % 20 == 0: f.write("progress %d/%d %.0fs\n" % (n, len(surv), time.time() - t0))
    with open(LOG, "a") as f: f.write("END\n")
