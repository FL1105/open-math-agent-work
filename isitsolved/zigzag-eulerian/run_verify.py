#!/usr/bin/env python3
"""Finalize verification of Petersen-Zhuang Conjecture 6.1 for zig-zag Eulerian
polynomials Z_n(t). Writes zigzag_data.json incrementally so a time cap still
leaves a usable, honest record of the exact verified ranges.

(a) real-rooted  -> exact integer Sturm (is_real_rooted_fast, cross-validated).
(b) log-concave  -> integer inequalities.
    + symmetric, unimodal, and gamma-nonnegativity (gamma-vector >= 0).
"""
import json, time, os, sys
import zz

HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,"zigzag_data.json")

def gamma_vector(c):
    """For a palindromic poly sum c_i t^i supported on [lo,hi] with center,
    write P = sum_k gamma_k t^(lo+k) (1+t)^(L-2k), L=hi-lo. Return gamma list or None."""
    nz=[i for i,x in enumerate(c) if x!=0]
    if not nz: return [0]
    lo,hi=nz[0],nz[-1]
    sub=[c[i] for i in range(lo,hi+1)]
    if sub!=sub[::-1]:
        return None  # not symmetric
    L=hi-lo
    # extract gamma by repeatedly peeling (1+t)^(L-2k) terms from the low end
    a=[int(x) for x in sub]  # length L+1
    gammas=[]
    import math
    k=0
    work=a[:]
    # Represent P/ t^lo = sum gamma_k t^k (1+t)^(L-2k), k=0..floor(L/2)
    # Peel from lowest coefficient.
    coeffs=work[:]
    deg=L
    half=L//2
    cur=coeffs[:]
    for k in range(half+1):
        g=cur[k] if k < len(cur) else 0
        gammas.append(g)
        if g!=0:
            # subtract g * t^k (1+t)^(L-2k)
            e=L-2*k
            # binomial coeffs of (1+t)^e
            b=[math.comb(e,j) for j in range(e+1)]
            for j in range(e+1):
                cur[k+j]-=g*b[j]
    return gammas

def main():
    budget=float(sys.argv[1]) if len(sys.argv)>1 else 1500.0
    cheap_max=int(sys.argv[2]) if len(sys.argv)>2 else 256
    t_start=time.time()
    data={"conjecture":"Petersen-Zhuang arXiv:2403.07181 Conjecture 6.1",
          "paper_verified_to":35,
          "polynomials":{}, "checks":{},
          "rr_max":0,"cheap_max":0,"gamma_max":0,
          "all_pass":True,"anomalies":[]}
    # cheap pass (lc, sym, uni, gamma>=0)
    for n in range(1,cheap_max+1):
        c=zz.Z(n)
        data["polynomials"][str(n)]=c
        lc=zz.is_log_concave(c)
        sym,uni=zz.is_symmetric_unimodal(c)
        gv=gamma_vector(c)
        gnn=(gv is not None) and all(g>=0 for g in gv)
        data["checks"][str(n)]={"log_concave":lc,"symmetric":sym,"unimodal":uni,"gamma_nonneg":gnn}
        if not(lc and sym and uni and gnn):
            data["all_pass"]=False; data["anomalies"].append({"n":n,"lc":lc,"sym":sym,"uni":uni,"gnn":gnn,"Z":c})
        data["cheap_max"]=n; data["gamma_max"]=n
        if n%32==0:
            json.dump(data,open(OUT,"w"))
    json.dump(data,open(OUT,"w"))
    print(f"cheap pass done to n={data['cheap_max']} ({time.time()-t_start:.1f}s)")
    # real-rootedness pass until budget
    n=0
    while time.time()-t_start < budget:
        n+=1
        c=zz.Z(n) if str(n) not in data["polynomials"] else data["polynomials"][str(n)]
        rr=zz.is_real_rooted_fast(c)
        data["checks"].setdefault(str(n),{})["real_rooted"]=rr
        if not rr:
            data["all_pass"]=False
            data["anomalies"].append({"n":n,"real_rooted":False,"Z":c})
            print(f"!!! n={n} NOT real-rooted -- COUNTEREXAMPLE",c)
        data["rr_max"]=n
        json.dump(data,open(OUT,"w"))
        print(f"real-rooted n={n}: {rr}  (elapsed {time.time()-t_start:.0f}s)",flush=True)
    json.dump(data,open(OUT,"w"))
    print(f"DONE. rr_max={data['rr_max']} cheap_max={data['cheap_max']} all_pass={data['all_pass']}")

if __name__=="__main__":
    main()
