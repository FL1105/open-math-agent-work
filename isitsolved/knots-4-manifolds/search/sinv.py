import re
from khoca import InteractiveCalculator
_KH={}
def s_inv(pd, ring='Q'):
    if ring not in _KH: _KH[ring]=InteractiveCalculator(coefficient_ring=1,frobenius_algebra=(-1,0)) if ring=='Q' else InteractiveCalculator(coefficient_ring=2,frobenius_algebra=(0,-1))
    res,mess=_KH[ring]([list(x) for x in pd],print_messages=True)
    i=max(j for j,m in enumerate(mess) if 'infinity' in m); inf=mess[i+1]
    qs=sorted(int(q) for t,q in re.findall(r't\^(-?\d+)q\^(-?\d+)',inf))
    assert len(qs)==2 and qs[1]-qs[0]==2, inf
    return qs[0]+1
