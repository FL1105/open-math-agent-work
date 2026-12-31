import mpmath as mp, sys, json
mp.mp.dps = 45
def L(s): return 4**(-s)*(mp.zeta(s,0.25)-mp.zeta(s,0.75))
# Hardy-type real function: Z(t) = exp(i*theta) L(1/2+it), theta from functional equation for odd char mod 4
def theta(t):
    s = mp.mpf(0.5)+1j*t
    return mp.im(mp.loggamma((s+1)/2)) + t/2*mp.log(4/mp.pi)
def Z(t): return mp.re(mp.exp(1j*theta(t))*L(0.5+1j*t))
T = float(sys.argv[1]); zs=[]; t=0.2; h=0.05; prev=Z(t)
while t < T:
    t2=t+h; cur=Z(t2)
    if prev*cur<0:
        r = mp.findroot(Z,(t,t2),solver='anderson')
        r = mp.findroot(lambda u: L(0.5+1j*u), r)   # polish on L itself
        zs.append(mp.re(r))
    t,prev=t2,cur
json.dump([mp.nstr(z,42) for z in zs], open('zeros_chi4.json','w'))
print(len(zs), [mp.nstr(z,12) for z in zs[:6]])
