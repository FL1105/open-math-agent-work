#!/usr/bin/env python3
"""Boolean-function nonlinearity toolkit with an independent exact Walsh-Hadamard check.
NL(f) = 2^(n-1) - max_a |W_f(a)|/2, where W_f(a) = sum_x (-1)^(f(x) XOR a.x).
Balanced iff W_f(0)=0 iff weight = 2^(n-1)."""

def wht_nl(tt, n):
    """tt: list of 0/1 of length 2^n. Returns (NL, maxabsW, weight, balanced)."""
    N = 1 << n
    assert len(tt) == N
    # polarity vector
    s = [1 - 2*b for b in tt]   # (-1)^f(x)
    # fast WHT in place (integer, exact)
    h = 1
    while h < N:
        for i in range(0, N, h*2):
            for j in range(i, i+h):
                x = s[j]; y = s[j+h]
                s[j] = x + y; s[j+h] = x - y
        h *= 2
    maxabs = max(abs(v) for v in s)
    nl = (N >> 1) - maxabs//2
    weight = sum(tt)
    return nl, maxabs, weight, (s[0] == 0)

def bent_tt(m):
    """Canonical bent function on m variables (m even): f = x0*x1 + x2*x3 + ... (AND/XOR)."""
    assert m % 2 == 0
    N = 1 << m
    tt = [0]*N
    for x in range(N):
        v = 0
        for i in range(0, m, 2):
            bi = (x >> i) & 1
            bj = (x >> (i+1)) & 1
            v ^= (bi & bj)
        tt[x] = v
    return tt

def concat_ignore_last(sub_tt, m):
    """f on (m+1) vars that ignores the top variable: f(x) = sub(x mod 2^m)."""
    return sub_tt + sub_tt   # f(x_low, x_top=0)=sub, x_top=1 -> same (ignores top)

def xor_linear_top(sub_tt, m):
    """f on (m+1) vars = x_top XOR sub(x_low).  (balances when sub is bent)."""
    return sub_tt + [b ^ 1 for b in sub_tt]

def to01(tt):
    return "".join(str(b) for b in tt)

if __name__ == "__main__":
    import json
    results = {}
    # Unrestricted odd n via bent concatenation (ignore one var): NL = 2^(n-1) - 2^((n-1)/2)
    for n in (7, 11, 13, 15):
        m = n-1
        tt = concat_ignore_last(bent_tt(m), m)
        nl, mx, wt, bal = wht_nl(tt, n)
        results[f"uns_n{n}"] = (n, nl, bal, 2**(n-1)-2**((n-1)//2))
        print(f"unrestricted n={n}: NL={nl} (expect {2**(n-1)-2**((n-1)//2)}), balanced={bal}, weight={wt}")
    # Balanced odd n via x_top XOR bent: NL = 2^(n-1) - 2^((n-1)/2), balanced
    for n in (5, 7, 11, 13, 15):
        m = n-1
        tt = xor_linear_top(bent_tt(m), m)
        nl, mx, wt, bal = wht_nl(tt, n)
        print(f"balanced    n={n}: NL={nl} (expect {2**(n-1)-2**((n-1)//2)}), balanced={bal}, weight={wt}")
