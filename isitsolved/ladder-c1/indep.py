# Independent evaluation (mpmath, 40 digits) of N and D for a single-shift witness, from the formulas:
# P(u) = sum_j r_j (-1)^j (L_j(2u) - L_{j+1}(2u))/2,  N = 2 pi a e^c [int_m^inf e^{-hu}P - int_0^m e^{-hu}|P|],
# D = int_0^{pi/2} |R(e^{-2 i th})| dth,  h = 1 + a, m = c/a.  C(1) >= N/D.
import json, sys, mpmath as mp
from fractions import Fraction
mp.mp.dps=40
w=json.load(open(sys.argv[1])); a=mp.mpf(Fraction(w['a']).numerator)/Fraction(w['a']).denominator; c=mp.mpf(Fraction(w['c']).numerator)/Fraction(w['c']).denominator
r=[mp.mpf(x) for x in w['r']]; n=len(r); h=1+a; m=c/a
def P(u):
    L=[mp.mpf(1),1-2*u]
    for k in range(1,n): L.append(((2*k+1-2*u)*L[k]-k*L[k-1])/(k+1))
    return sum(r[j]*(-1)**j*(L[j]-L[j+1])/2 for j in range(n))
# roots of P on (0,m) by sign scan + bisection
xs=[m*k/4000 for k in range(4001)]; vs=[P(x) for x in xs]
roots=[mp.findroot(P,(xs[k],xs[k+1]),solver='bisect') for k in range(4000) if vs[k]*vs[k+1]<0]
pts=[mp.mpf(0)]+roots+[m]
pen=sum(abs(mp.quad(lambda u: mp.e**(-h*u)*P(u),[p,q])) for p,q in zip(pts,pts[1:]))
tail=mp.quad(lambda u: mp.e**(-h*u)*P(u),[m,m+5,m+20,m+60,mp.inf])
N=2*mp.pi*a*mp.e**c*(tail-pen)
R=lambda z: mp.polyval(r[::-1],z)
D=mp.quad(lambda t: abs(R(mp.e**(-2j*t))),mp.linspace(0,mp.pi/2,257))
print('roots',len(roots),'N',mp.nstr(N,20),'D',mp.nstr(D,20),'N/D',mp.nstr(N/D,15))
