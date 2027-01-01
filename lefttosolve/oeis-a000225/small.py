import gmpy2, collections, sys
for s in range(2, 8):
    D = 2 ** s; L = 3 * D; full = (1 << L) - 1
    by = collections.Counter(); tot = 0
    for k in range(1, L):
        for j in range(k):
            N = full - (1 << j) - (1 << k)
            if gmpy2.is_prime(N, 25):
                tot += 1; d = k - j
                by["d%D==0" if d % D == 0 else "other"] += 1
                by["d=%dD" % (d // D) if d % D == 0 else "d%%D!=0"] += 0
    print("L=%d D=%d primes=%d" % (L, D, tot), dict(by))
