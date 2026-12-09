"""Ribbon disc searches beyond single crossing-smoothing bands.
 - twisted orientable bands: rational-tangle replacements at a crossing that give 2 components
 - two bands: band moves K -> L (2 comps) -> 3-component unlink (each band a twisted move at a crossing)
A diagram with 0 crossings after simplify is an unlink; component counts are taken before simplifying."""
import warnings; warnings.filterwarnings('ignore')
import snappy, random
from twist import twisted
def band_moves(L, ncomp_target, kmax):
    for ci in range(len(L.crossings)):
        for fam in 'HV':
            for k in range(1, kmax+1):
                for h in (0,1):
                    try: M = twisted(L, ci, fam, k, h)
                    except Exception: continue
                    if len(M.link_components) == ncomp_target:
                        yield (ci,fam,k,h), M
def is_unlink(M):
    X = snappy.Link(M.PD_code()) if M.crossings else None
    if X is None: return True
    X.simplify('global'); return len(X.crossings) == 0
def diagrams(pd, n, rng):
    K0 = snappy.Link(pd)
    for t in range(n):
        K = K0.copy()
        if t > 0: K.backtrack(steps=rng.randint(3, 30)); K.simplify('basic')
        yield K
def ribbon_twisted(pd, ndiag=60, kmax=3, seed=0):
    rng = random.Random(seed)
    for K in diagrams(pd, ndiag, rng):
        for mv, M in band_moves(K, 2, kmax):
            if is_unlink(M): return ('one', K.PD_code(), mv)
    return None
def ribbon_two(pd, ndiag=20, ndiag2=6, kmax=1, seed=0):
    rng = random.Random(seed); seen = set()
    for K in diagrams(pd, ndiag, rng):
        for mv, M in band_moves(K, 2, kmax):
            L1 = snappy.Link(M.PD_code()); L1.simplify('global')
            if len(L1.crossings) == 0: return ('one', K.PD_code(), mv)
            if len(L1.link_components) < 2:
                # a split unknotted component was dropped: L1 = unknot + K'; need K' ribbon via one band
                r1 = ribbon_twisted(L1.PD_code(), 6, kmax, seed=rng.randint(0,10**6)) if L1.crossings else ('one',)
                if r1: return ('two-split', K.PD_code(), mv, L1.PD_code(), r1)
                continue
            key = (len(L1.crossings), round(float(L1.exterior().volume()), 5))
            if key in seen: continue
            seen.add(key)
            for L2 in diagrams(L1.PD_code(), ndiag2, rng):
                for mv2, M2 in band_moves(L2, 3, kmax):
                    if is_unlink(M2): return ('two', K.PD_code(), mv, L2.PD_code(), mv2)
    return None
if __name__ == '__main__':
    import pinch, sys
    # sanity: 6_1 ribbon (one band); 8_8? ; a known two-band ribbon knot; 3_1 never
    for n in ['6_1','8_20','9_46','3_1','5_1','4_1']:
        print(n, 'twisted1:', ribbon_twisted(pinch.PD(n), 8, 2) is not None, ' two:', ribbon_two(pinch.PD(n), 3, 2, 1) is not None, flush=True)
