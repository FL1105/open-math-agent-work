#!/usr/bin/env python3
"""Search for probable primes N = 2^L - 2^j - 2^k - 1 with k - j in {D, 2D}, for L = 3*D, D = 2^s.
usage: search.py s   -> prints one line per candidate that passes a base-3 Fermat test, then 'END'."""
import sys, gmpy2
from multiprocessing import Pool
s = int(sys.argv[1]); D = 2 ** s; L = 3 * D; FULL = (1 << L) - 1
P = gmpy2.primorial(10 ** 7)
def cands():
    for b in (1, 2):
        for j in range(0, L - b * D):
            yield j, j + b * D
def test(jk):
    j, k = jk; N = FULL - (1 << j) - (1 << k)
    if gmpy2.gcd(N, P) != 1: return None
    return (j, k) if gmpy2.powmod(3, N - 1, N) == 1 else False
if __name__ == "__main__":
    tried = 0
    with Pool(4) as pool:
        for r in pool.imap_unordered(test, cands(), chunksize=8):
            if r is None: continue
            tried += 1
            if r: print("PRP j=%d k=%d" % r, flush=True)
    print("END survivors_tested=%d" % tried, flush=True)
