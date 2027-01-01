#!/usr/bin/env python3
"""Deterministic primality proof of N = 2^L - 2^j - 2^k - 1 (j < k) by the N+1 test.

N + 1 = 2^j * R with R odd.  If F = 2^j > sqrt(N) + 1 and there are integers P, Q with D = P^2 - 4Q,
Jacobi(D, N) = -1, gcd(N, 2QD) = 1, such that the Lucas sequence U(P, Q) satisfies N | U_{N+1} and
gcd(U_{(N+1)/2}, N) = 1, then N is prime (Brillhart, Lehmer, Selfridge, Math. Comp. 29 (1975),
Theorem 15; the only prime dividing F is 2).  Proof sketch: for any prime p | N, the rank of apparition
of p in U divides N+1 but not (N+1)/2, so 2^j divides it, and it divides p - (D/p), so
p >= 2^j - 1 > sqrt(N); hence N has no prime factor <= sqrt(N)."""
import sys, gmpy2
L, j, k = map(int, sys.argv[1:4]); N = gmpy2.mpz((1 << L) - (1 << j) - (1 << k) - 1)
M = N + 1; v = 0
while M % 2 == 0: M //= 2; v += 1
F = gmpy2.mpz(1) << v
assert v == j and F * F > N + 2 * F + 1, "F = 2^v does not exceed sqrt(N) + 1"
ok = False
for P in range(1, 60):
    for Q in (-1, 2, -2, 3, -3, 5, -5, 7, -7):
        D = P * P - 4 * Q
        if D == 0 or gmpy2.jacobi(D, N) != -1 or gmpy2.gcd(N, 2 * Q * D) != 1: continue
        U_full = gmpy2.lucasu_mod(P, Q, N + 1, N)
        if U_full != 0: break                     # a prime N always gives 0: N is composite
        U_half = gmpy2.lucasu_mod(P, Q, (N + 1) // 2, N)
        if gmpy2.gcd(U_half, N) == 1: ok = True; break
    if ok or U_full != 0: break
print("L=%d j=%d k=%d  N+1 = 2^%d * odd  P=%d Q=%d D=%d  => %s"
      % (L, j, k, v, P, Q, D, "PRIME (proved)" if ok else "not proved"))
