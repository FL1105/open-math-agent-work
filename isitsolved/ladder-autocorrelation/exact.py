# Exact scorer for the C1 autocorrelation ladder: score = 2N * max_k (v*v)_k / S^2
# for nonnegative integer heights v (N steps on [-1/4,1/4]). Uses FLINT exact polynomial multiplication.
import sys, json
from fractions import Fraction
import flint
def score(v):
    N=len(v); S=sum(v)
    c=(flint.fmpz_poly(v)**2).coeffs()
    m=max(c); k=c.index(m)
    return Fraction(2*N*int(m), S*S), k
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); v=[int(x) for x in d['heights']]
    assert all(0<=x<2**64 for x in v) and len(v)<=131072
    s,k=score(v); print(len(v), float(s), s.numerator.bit_length(), 'peak', k); print(s)
