import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, math, pickle, os
import database_knotinfo as dki, ast
def PD(n): return ast.literal_eval(KI[n]['pd_notation'])
KI={x['name']:x for x in dki.link_list()[1:]}
def ki_name(t):  # 'knot-12n86' -> '12n_86'
    s=t.replace('knot-','');
    for L in 'an':
        if L in s: c,i=s.split(L); return f"{c}{L}_{i}"
def smooth(pd,i,mode):
    a,b,c,d=pd[i]; pairs=[(a,b),(c,d)] if mode==0 else [(a,d),(b,c)]
    par={}
    def f(x):
        while par.get(x,x)!=x: x=par[x]
        return x
    for x,y in pairs: par[f(x)]=f(y)
    rest=[[f(x) for x in cr] for j,cr in enumerate(pd) if j!=i]
    # free circles: merged class absent from rest
    present=set(x for cr in rest for x in cr)
    for x,y in pairs:
        if f(x) not in present: return None
    # components: label graph, strand passes a<->c, b<->d at each crossing
    adj={}
    for cr in rest:
        for p,q in ((cr[0],cr[2]),(cr[1],cr[3])):
            adj.setdefault(p,[]).append(q); adj.setdefault(q,[]).append(p)
    seen=set(); comps=0
    for s in adj:
        if s in seen: continue
        comps+=1; st=[s]
        while st:
            u=st.pop()
            if u in seen: continue
            seen.add(u); st.extend(adj[u])
    if comps!=1: return None
    return rest
def knot_det(pd):
    par={}
    def f(x):
        while par.get(x,x)!=x: x=par[x]
        return x
    for a,b,c,d in pd: par[f(b)]=f(d)
    arcs=sorted(set(f(x) for cr in pd for x in cr)); idx={a:i for i,a in enumerate(arcs)}
    n=len(pd)
    if n==0: return 1
    M=[[0]*len(arcs) for _ in range(n)]
    for r,(a,b,c,d) in enumerate(pd):
        M[r][idx[f(b)]]+=2; M[r][idx[f(a)]]-=1; M[r][idx[f(c)]]-=1
    M=[row[:-1] for row in M[:-1]]
    m=len(M)
    if m==0: return 1
    # Bareiss
    A=[r[:] for r in M]; prev=1; sign=1
    for k in range(m-1):
        if A[k][k]==0:
            for i in range(k+1,m):
                if A[i][k]!=0: A[k],A[i]=A[i],A[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,m):
            for j in range(k+1,m):
                A[i][j]=(A[i][j]*A[k][k]-A[i][k]*A[k][j])//prev
        prev=A[k][k]
    return abs(sign*A[m-1][m-1])
def sq(n): r=int(math.isqrt(abs(n))); return r*r==abs(n)
# slice table
SL=[n for n,x in KI.items() if x.get('smooth_four_genus')=='0' and n!='0_1']
def load_slice():
    if os.path.exists('slice.pkl'): return pickle.load(open('slice.pkl','rb'))
    tab=[]
    for n in SL:
        try:
            L=snappy.Link(PD(n)); M=L.exterior(); tab.append((n,float(M.volume()),PD(n)))
        except Exception as e: pass
    pickle.dump(tab,open('slice.pkl','wb')); return tab
TAB=load_slice()
def is_slice_known(K):
    """K: snappy Link (simplified). return name of known slice knot or None"""
    if len(K.crossings)==0: return '0_1'
    M=K.exterior(); v=float(M.volume())
    for n,vol,pd in TAB:
        if abs(vol-v)<1e-6:
            N=snappy.Link(pd).exterior()
            try:
                if M.is_isometric_to(N): return n
            except Exception: pass
    return None
def search(task,ndiag,seed=0):
    rng=random.Random(seed); name=ki_name(task); pd0=PD(name)
    K0=snappy.Link(pd0); E0=K0.exterior()
    hits=[]; tried=0; cand=0; errs=0; unid=[]; seen={}; rib=0
    import ribbon
    for t in range(ndiag):
        K=K0.copy()
        if t>0:
            K.backtrack(steps=rng.randint(5,40)); K.simplify('basic')
        pd=K.PD_code()
        for i in range(len(pd)):
            for mode in (0,1):
                r=smooth(pd,i,mode)
                if r is None: continue
                tried+=1
                if not r: hits.append(('0_1',pd,i,mode)); continue
                try:
                    K2=snappy.Link(r); K2.simplify('global')
                    if len(K2.crossings)==0: hits.append(('0_1',pd,i,mode)); continue
                    if not sq(knot_det(K2.PD_code())): continue
                    cand+=1
                    s=is_slice_known(K2)
                    if s: hits.append((s,pd,i,mode)); continue
                    v=float(K2.exterior().volume()); key=round(v,5) if v>0.5 else ('nh',knot_det(K2.PD_code()),len(K2.crossings))
                    if key in seen: continue
                    seen[key]=1; rib+=1
                    rb=ribbon.ribbon_one_band(K2.PD_code(),12,seed=t)
                    if rb: hits.append(('ribbon',pd,i,mode,K2.PD_code(),rb)); continue
                    if len(unid)<40: unid.append(K2.PD_code())
                except Exception as e:
                    errs+=1; continue
        if hits: break
    return dict(task=task,name=name,tried=tried,cand=cand,errs=errs,ribtested=rib,unid=len(unid),unid_pd=unid,hits=hits[:3],diagrams=t+1)
if __name__=='__main__':
    tasks=sys.argv[1].split(','); nd=int(sys.argv[2])
    for tk in tasks:
        r=search(tk,nd); print(json.dumps({k:(v if k!='hits' else [(h[0],h[2],h[3]) for h in v]) for k,v in r.items() if k!='unid_pd'}),flush=True); json.dump(r['unid_pd'],open(f'unid_{tk}.json','w')) if r['unid_pd'] else None
        if r['hits']: json.dump(r,open(f'hit_{tk}.json','w'))
