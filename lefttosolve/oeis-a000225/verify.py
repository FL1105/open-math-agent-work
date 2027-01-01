#!/usr/bin/env python3
"""Independent check of a witness N = 2^L - 2^j - 2^k - 1: bit pattern, BPSW, and Miller-Rabin rounds."""
import sys, gmpy2, time
L, j, k = map(int, sys.argv[1:4]); N = (1 << L) - (1 << j) - (1 << k) - 1
b = bin(N)[2:].zfill(L)                          # L digits, position 0 is the last character
zeros = [L - 1 - i for i, c in enumerate(b) if c == "0"]
print("bits", N.bit_length(), "zero positions", sorted(zeros), "k-j", k - j)
t = time.time(); print("BPSW", gmpy2.is_bpsw_prp(N), round(time.time() - t, 1), "s")
t = time.time(); print("Miller-Rabin 20 rounds", gmpy2.is_prime(N, 20), round(time.time() - t, 1), "s")
