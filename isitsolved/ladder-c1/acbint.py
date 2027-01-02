import sys, json, time
from flint import acb, arb, ctx
ctx.prec=128
W=json.load(open(sys.argv[1]));W=W.get('data',W);W=W.get('payload',W)
left,right=[[arb(b) for b in row] for row in W['coefficients']]
scale=arb(W['scale']); c=arb(W['shifts'][0])
tol=arb("1e-14"); eps2=arb(10)**-24; i=acb(0,1)
def _poly(z,cs):
    v=cs[-1]
    for b in reversed(cs[:-1]): v=v*z+b
    return v
def H(z):
    v=1/(1+i*z)**2
    return v*(_poly(v,left)+(-i*c*z/scale).exp()*_poly(v,right))
def magnitude(z,analytic):
    return (H(z)*H(-z)+eps2).sqrt(analytic=analytic)
stops=[0,1,2,4,8,16,32,64]
tot=arb(0)
for lo,hi in zip(stops,stops[1:]):
    panels=max(32,4*(hi-lo)); step=arb(hi-lo)/panels
    for j in range(panels):
        t0=time.time()
        r=acb.integral(magnitude,lo+j*step,lo+(j+1)*step,abs_tol=tol,rel_tol=tol).real
        tot+=r
        if r.rad()>1e-16: print('LOOSE',lo,j,float((lo+j*step).mid()),r,'%.1fs'%(time.time()-t0),flush=True)
print('total/pi',tot/arb.pi())
