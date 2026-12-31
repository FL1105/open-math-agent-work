import time, random, math
P  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
def inv(a): return pow(a,P-2,P)
def padd(A,B):
    if A is None: return B
    if B is None: return A
    x1,y1=A; x2,y2=B
    if x1==x2:
        if (y1+y2)%P==0: return None
        l=(3*x1*x1)*inv(2*y1)%P
    else:
        l=(y2-y1)*inv(x2-x1)%P
    x3=(l*l-x1-x2)%P; return (x3,(l*(x1-x3)-y1)%P)
def pmul(k,Pt):
    k%=N; R=None; A=Pt
    while k:
        if k&1: R=padd(R,A)
        A=padd(A,A); k>>=1
    return R
G=(Gx,Gy)
def kangaroo(Q,a,b,seed=0,cap_mult=8,Kadj=0):
    w=b-a
    K=max(6,(w.bit_length()//2)+1+Kadj)
    dist=[1<<i for i in range(K)]
    Jp=[pmul(d,G) for d in dist]
    D=max(1,math.isqrt(w).bit_length()-5)
    mask=(1<<D)-1
    cap=int(cap_mult*math.isqrt(w))+2000
    tab={}   # x -> ('T',et) or ('W',ew)
    et=a+w//2; Pt=pmul(et,G)        # tame absolute exponent et
    ew=0;      Pw=Q                 # wild: point=Q+ew*G, absolute exp = k+ew
    jumps=0
    while jumps<cap:
        jumps+=2
        x=Pt[0]
        if (x&mask)==0:
            h=tab.get(x)
            if h is not None and h[0]=='W':
                k=(et-h[1])%N
                if a<=k<=b and pmul(k,G)==Q: return (k,jumps,len(tab))
            tab[x]=('T',et)
        i=x%K; et+=dist[i]; Pt=padd(Pt,Jp[i])
        xw=Pw[0]
        if (xw&mask)==0:
            h=tab.get(xw)
            if h is not None and h[0]=='T':
                k=(h[1]-ew)%N
                if a<=k<=b and pmul(k,G)==Q: return (k,jumps,len(tab))
            tab[xw]=('W',ew)
        j=xw%K; ew+=dist[j]; Pw=padd(Pw,Jp[j])
    return (None,jumps,len(tab))
if __name__=="__main__":
    import sys
    bits=int(sys.argv[1]) if len(sys.argv)>1 else 24
    seed=int(sys.argv[2]) if len(sys.argv)>2 else 1
    a=1<<(bits-1); b=1<<bits
    k=random.Random(seed*7+1).randrange(a,b)
    Q=pmul(k,G)
    t0=time.time(); r,j,ts=kangaroo(Q,a,b,seed=seed); dt=time.time()-t0
    print(f"bits={bits} w=2^{(b-a).bit_length()-1} target_in_range={a<=k<b} recovered={'OK' if r==k else 'FAIL('+str(r)+')'} "
          f"jumps={j:,} sqrt_w={math.isqrt(b-a):,} ratio={j/math.isqrt(b-a):.2f} time={dt:.1f}s rate={j/dt:,.0f} j/s table={ts:,}")
