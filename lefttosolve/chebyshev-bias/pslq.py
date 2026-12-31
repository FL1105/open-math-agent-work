import mpmath as mp, json, itertools
mp.mp.dps = 42
z = [mp.mpf(s) for s in json.load(open('zeros_chi4.json'))]
print(len(z), "zeros up to", mp.nstr(z[-1],8))
res = {}
for k, M in ((2, 10**15), (3, 10**10), (4, 10**7)):
    pool = z[:{2:len(z),3:40,4:18}[k]]
    found = 0; n = 0
    for c in itertools.combinations(pool, k):
        n += 1
        r = mp.pslq(list(c), maxcoeff=M, maxsteps=10**5)
        if r: found += 1; print("relation", r, [mp.nstr(x,10) for x in c])
    res[k] = (n, found, M); print(f"subsets of size {k}: {n} tested, coefficients up to {M:.0e}, relations found: {found}")
json.dump(res, open('pslq_result.json','w'))
