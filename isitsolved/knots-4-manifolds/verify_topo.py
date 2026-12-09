"""Independent recheck of a locally flat Moebius band from twtopo_<task>.json:
 (1) the start diagram has the exterior of the KnotInfo knot (SnapPy isometry);
 (2) the band move, rebuilt from scratch, gives ONE component (so the band is nonorientable);
 (3) the result J has Alexander polynomial 1 by two independent methods (diagram Wirtinger/Fox, and SnapPy pi_1/Fox)
     and by knot Floer homology (graded Euler characteristic) ; det 1.
 Also reports tau, epsilon of J (smooth sliceness obstructions) and SnapPy identification."""
import warnings;warnings.filterwarnings('ignore')
import json, sys, snappy
from pinch import PD, knot_det
from twist import twisted
from alex import alexander
from alex2 import alex_diagram_fast as alex_diagram
def hfk_alex(h):
    # Euler characteristic of HFK-hat: sum over (a,m) of (-1)^m rank t^a
    c={}
    for (a,m),r in h['ranks'].items(): c[a]=c.get(a,0)+(-1)**m*r
    ks=sorted(k for k in c if c[k]!=0); return tuple(abs(c[k]) if i==0 else c[k]*(1 if c[ks[0]]>0 else -1) for i,k in enumerate(ks))
def check(task):
    r=json.load(open(f'twtopo_{task}.json')); name=r['name']
    E0=snappy.Link(PD(name)).exterior(); out=[]
    for (pd,ci,fam,k,h,res) in r['topo']:
        B=snappy.Link(pd); iso=B.exterior().is_isometric_to(E0)
        M=twisted(B,ci,fam,k,h); nc=len(M.link_components)
        K2=snappy.Link(M.PD_code()); a1=alex_diagram(K2); d=knot_det(K2.PD_code())
        K2.simplify('global'); X=K2.exterior(); a2=alexander(X)
        hf=K2.knot_floer_homology(); a3=hfk_alex(hf)
        try: ident=str(X.identify())
        except Exception: ident='?'
        ok = iso and nc==1 and a1==(1,) and a2==(1,) and a3==(1,) and d==1
        out.append(dict(task=task,move=(ci,fam,k,h),iso=iso,ncomp=nc,alex_diag=a1,alex_pi1=a2,alex_hfk=a3,det=d,
                        J_crossings=len(K2.crossings),J_vol=round(float(X.volume()),6),J_id=ident,tau=hf['tau'],eps=hf['epsilon'],OK=ok))
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        for o in check(t): print(json.dumps(o),flush=True)
