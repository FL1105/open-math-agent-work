#!/usr/bin/env python3
"""Lloyd's theorem necessary condition, exact rational arithmetic (fixed rational-sqrt)."""
from fractions import Fraction
from math import isqrt
def psi2(x,n,q):
    qm=q-1
    return qm*qm*Fraction((n-x)*(n-x-1),2) - qm*(x-1)*(n-x) + Fraction((x-1)*(x-2),2)
def quad_coeffs(n,q):
    y0,y1,y2=psi2(0,n,q),psi2(1,n,q),psi2(2,n,q)
    c=y0; a=((y2-c)-2*(y1-c))/Fraction(2); b=(y1-c)-a
    return a,b,c
def rational_sqrt(fr):
    if fr<0: return None
    fr=Fraction(fr); p,qq=fr.numerator,fr.denominator
    sp,sq=isqrt(p),isqrt(qq)
    if sp*sp==p and sq*sq==qq: return Fraction(sp,sq)
    return None
def report(n,q,label):
    a,b,c=quad_coeffs(n,q)
    disc=b*b-4*a*c
    head=f"{label} (q={q},n={n}): Psi2={a}x^2+{b}x+{c}; disc={disc}"
    if a==0: print(head+" -> degenerate"); return None
    s=rational_sqrt(disc)
    if disc<0 or s is None:
        print(head+" -> irrational/complex roots -> EXCLUDED (no perfect code)"); return False
    r1=(-b+s)/(2*a); r2=(-b-s)/(2*a); rr=sorted([r1,r2])
    allint=all(r.denominator==1 for r in rr); inrange=all(1<=r<=n for r in rr); distinct=rr[0]!=rr[1]
    surv=allint and inrange and distinct
    print(head+f" -> roots {[str(r) for r in rr]} -> {'SURVIVES Lloyd (candidate)' if surv else 'EXCLUDED by Lloyd'}")
    return surv
print("--- validation on KNOWN perfect 2-EC codes (must SURVIVE) ---")
report(5,2,"binary repetition len5")
report(11,3,"ternary GOLAY")
print("\n--- sphere-packing survivors from the sweep ---")
for (q,n,lab) in [(2,90,"prime-power false-pos"),(15,11,"NON-prime-power"),(21,52,"NON-prime-power"),(46,93,"NON-prime-power")]:
    report(n,q,lab)
