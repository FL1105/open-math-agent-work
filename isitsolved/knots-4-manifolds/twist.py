"""Twisted non-orientable band moves at a crossing.

A crossing is the rational tangle +-1.  Band moves change a rational tangle p/q
into a Farey neighbour; the neighbours of 1 are (n+1)/n and n/(n+1).  We realise
them by replacing crossing C with
   family 'H': C  (+)  vertical twist of k crossings   (tangle 1 + 1/k up to sign)
   family 'V': C stacked under a horizontal twist of k crossings (k/(k+1) type)
with both twist handednesses.  When the result is again a knot, the band move
is between two knots, hence non-orientable: K bounds (band) u (surface for K'),
so if K' is slice then K bounds a Moebius band in B^4 and gamma_4(K) = 1.
Spherogram positions are counterclockwise 0..3 with 0-2 the under strand;
we name them SW,SE,NE,NW.
"""
import spherogram as S

CORN = ['SW', 'SE', 'NE', 'NW']


def _pos(handed):
    # corner -> position for a new crossing; handed 0: under SW-NE, 1: under SE-NW
    if handed == 0:
        return {'SW': 0, 'SE': 1, 'NE': 2, 'NW': 3}
    return {'SW': 3, 'SE': 0, 'NE': 1, 'NW': 2}


def twisted(L, ci, family, k, handed):
    old = L.crossings
    C = old[ci]
    new = {}
    for x in old:
        if x is not C:
            new[x] = S.Crossing(('o', x.label))
    Cp = S.Crossing('Cp')
    P0 = _pos(0)  # C keeps its own geometry
    Ph = _pos(handed)
    Z = [S.Crossing(('z', i)) for i in range(k)]
    ext = {}  # corner of C -> (newcrossing, pos)
    links = []
    if family == 'H':
        ext['SW'] = (Cp, P0['SW']); ext['NW'] = (Cp, P0['NW'])
        # vertical chain Z[0] bottom .. Z[k-1] top
        for i in range(k - 1):
            links.append(((Z[i], Ph['NW']), (Z[i + 1], Ph['SW'])))
            links.append(((Z[i], Ph['NE']), (Z[i + 1], Ph['SE'])))
        links.append(((Cp, P0['SE']), (Z[0], Ph['SW'])))
        links.append(((Cp, P0['NE']), (Z[-1], Ph['NW'])))
        ext['SE'] = (Z[0], Ph['SE']); ext['NE'] = (Z[-1], Ph['NE'])
    else:
        ext['SW'] = (Cp, P0['SW']); ext['SE'] = (Cp, P0['SE'])
        for i in range(k - 1):
            links.append(((Z[i], Ph['NE']), (Z[i + 1], Ph['NW'])))
            links.append(((Z[i], Ph['SE']), (Z[i + 1], Ph['SW'])))
        links.append(((Cp, P0['NW']), (Z[0], Ph['SW'])))
        links.append(((Cp, P0['NE']), (Z[-1], Ph['SE'])))
        ext['NW'] = (Z[0], Ph['NW']); ext['NE'] = (Z[-1], Ph['NE'])

    def ep(x, i):
        if x is C:
            return ext[CORN[i]]
        return (new[x], i)
    seen = set()
    for x in old:
        for i, (y, j) in enumerate(x.adjacent):
            key = frozenset([(id(x), i), (id(y), j)])
            if key in seen:
                continue
            seen.add(key)
            links.append((ep(x, i), ep(y, j)))
    for (a, i), (b, j) in links:
        a[i] = b[j]
    return S.Link(list(new.values()) + [Cp] + Z)


def moves(L, kmax=4):
    """yield (ci, family, k, handed, Link) for all twisted band moves giving knots"""
    for ci in range(len(L.crossings)):
        for fam in 'HV':
            for k in range(1, kmax + 1):
                for h in (0, 1):
                    try:
                        M = twisted(L, ci, fam, k, h)
                    except Exception:
                        continue
                    if len(M.link_components) == 1:
                        yield ci, fam, k, h, M
