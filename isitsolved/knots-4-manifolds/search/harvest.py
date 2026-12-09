import warnings; warnings.filterwarnings('ignore')
import json, glob, ast, snappy
from alex import alexander
cert=set(c['task'] if isinstance(c,dict) and 'task' in c else None for c in json.load(open('/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json')))
# certificates store 'knot' like knot-11n_36; build the set of certified task names
C=json.load(open('/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json'))
certn=set((c.get('knot') or c.get('task') or '') for c in C)
def istrivial(pd):
    try:
        a=alexander(snappy.Link(pd).exterior())
        return a in (0,) or (isinstance(a,tuple) and len(a)==1 and abs(a[0])==1)
    except Exception: return False
hits=[]; scanned=0; files=0
for f in sorted(glob.glob('twunid_knot-*.json')):
    kn='knot-'+f.split('knot-')[1].split('.json')[0]
    files+=1
    try: parts=json.load(open(f))
    except Exception: continue
    for p in parts:
        pd=ast.literal_eval(p) if isinstance(p,str) else p
        scanned+=1
        if istrivial(pd):
            hits.append((kn,pd)); print('DELTA1 HIT',kn,flush=True); break
print(f'files={files} partners_scanned={scanned} delta1_hits={len(hits)}')
json.dump([{'knot':k,'J_pd':pd} for k,pd in hits], open('/tmp/harvest_hits.json','w'))
