"""Alexander polynomial of a knot from SnapPy's pi_1 presentation via Fox calculus (no Sage)."""
import sympy as sp
t = sp.symbols('t')
def _norm(p):
    p = sp.Poly(sp.expand(p), t)
    if p.is_zero: return 0
    cs = p.all_coeffs()[::-1]  # low->high
    while cs and cs[0] == 0: cs.pop(0)
    while cs and cs[-1] == 0: cs.pop()
    if cs[0] < 0: cs = [-c for c in cs]
    return tuple(int(c) for c in cs)
def alexander(M):
    G = M.fundamental_group()
    gens = G.generators(); rels = G.relators()
    n = len(gens)
    def letter(ch):
        g = ch.lower(); return gens.index(g), (1 if ch == g else -1)
    # abelianization: exponent sums
    E = sp.Matrix([[sum(s for ch in r for (i, s) in [letter(ch)] if i == j) for j in range(n)] for r in rels])
    ns = E.nullspace()
    assert len(ns) == 1, 'not a knot group?'
    v = ns[0]; den = sp.ilcm(*[sp.fraction(x)[1] for x in v]); v = [int(x * den) for x in v]
    g = 0
    for x in v: g = sp.igcd(g, x)
    v = [x // g for x in v]
    phi = [t ** v[i] for i in range(n)]
    # Fox derivatives
    J = sp.zeros(len(rels), n)
    for ri, r in enumerate(rels):
        pref = sp.Integer(1)
        for ch in r:
            i, s = letter(ch)
            if s == 1:
                J[ri, i] += pref; pref = pref * phi[i]
            else:
                pref = pref * phi[i] ** -1; J[ri, i] -= pref
    # delete a column j with phi_j != 1
    j = next(k for k in range(n) if v[k] != 0)
    minor = J[:, [k for k in range(n) if k != j]]
    if minor.shape[0] != minor.shape[1]:
        raise ValueError('presentation not deficiency one')
    d = sp.cancel(sp.together(minor.det(method='berkowitz')) / (phi[j] - 1))
    num, dn = sp.fraction(sp.factor(d))
    return _norm(num)
if __name__ == '__main__':
    import snappy, sys
    for k in sys.argv[1:]: print(k, alexander(snappy.Manifold(k)))
