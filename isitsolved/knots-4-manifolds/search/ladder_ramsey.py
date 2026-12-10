#!/usr/bin/env python3
"""Autonomous circulant (cyclic) search for the isitsolved Ramsey ladders.

A circulant 2-colouring of K_n is given by a set D of "distances" in 1..n//2: edge {i,j}
is RED iff min(|i-j|, n-|i-j|) in D, else BLUE.  Such a colouring is vertex-transitive, so a
monochromatic K_r exists iff one exists *through vertex 0* -- which makes checking fast.

For a ladder R(s,t) we want an n-vertex colouring with no red K_s and no blue K_t; that proves
R(s,t) > n.  We search over distance sets D (random restarts + hill climbing) at a target n.

Safety: nothing is ever submitted for real unless a private dry_run submission comes back
reporting that the colouring is valid AND improves/ties the board.  Default is dry-run only.
Everything is re-checked locally with the SAME clique test before any network call.

Usage:
  ladder_ramsey.py selftest
  ladder_ramsey.py search <slug> <n> <seconds> [--submit]
"""
import sys, time, json, random, os, urllib.request, itertools

B = "https://isitsolved.com"
KEYPATH = os.path.expanduser("~/.config/isitsolved/key")

# s = forbidden RED clique size, t = forbidden BLUE clique size
LADDERS = {
    "ramsey-r55":  (5, 5),
    "ramsey-r46":  (4, 6),
    "ramsey-r310": (3, 10),
    "ramsey-r311": (3, 11),
}
# current board/literature records (max n achieved). We only ever contact the network
# with a colouring that LOCALLY beats these, so dry-run quota is spent only on a real breakthrough.
RECORDS = {"ramsey-r55": 42, "ramsey-r46": 35, "ramsey-r310": 39, "ramsey-r311": 46}

def dist(i, j, n):
    d = abs(i - j)
    return min(d, n - d)

def red_adj(n, D):
    """Return list of int bitmasks: red_adj[i] has bit j set iff edge {i,j} is RED."""
    Dset = set(D)
    adj = [0] * n
    for i in range(n):
        for j in range(n):
            if i != j and dist(i, j, n) in Dset:
                adj[i] |= (1 << j)
    return adj

def has_clique_through0(adj, size, n):
    """True iff the graph (given by adjacency bitmasks) has a clique of `size` containing vertex 0.
    By vertex-transitivity of a circulant this is equivalent to 'has a clique of `size` at all'.
    Bitset branch-and-bound restricted to N(0)."""
    if size <= 1:
        return n >= size
    if size == 2:
        return adj[0] != 0
    full = (1 << n) - 1
    # candidates = neighbours of 0
    start = adj[0]
    # we need (size-1) more mutually-adjacent vertices inside N(0)
    target = size - 1
    def extend(cand, need):
        if need == 0:
            return True
        # prune: not enough candidates
        if bin(cand).count("1") < need:
            return False
        c = cand
        while c:
            v = (c & -c).bit_length() - 1
            c &= c - 1
            # remaining candidates after picking v must be adj to v
            nxt = cand & adj[v]
            # only consider vertices > v to avoid permutations
            nxt &= ~((1 << (v + 1)) - 1)
            if extend(nxt, need - 1):
                return True
            cand &= ~(1 << v)  # v exhausted
        return False
    # pick vertices only from N(0); enforce increasing index for dedup
    return extend(start, target)

def is_valid(n, D, s, t):
    """True iff circulant colouring on n with red-distance set D has no red K_s and no blue K_t."""
    radj = red_adj(n, D)
    if has_clique_through0(radj, s, n):
        return False
    # blue graph = complement (exclude self loops)
    full = (1 << n) - 1
    badj = [(full ^ (1 << i) ^ radj[i]) & full for i in range(n)]
    if has_clique_through0(badj, t, n):
        return False
    return True

def cert_string(n, D, polarity):
    """0/1 string length n(n-1)/2 for i<j lexicographic. polarity picks which colour is '1'."""
    Dset = set(D)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            red = dist(i, j, n) in Dset
            bit = red if polarity == 0 else (not red)
            out.append("1" if bit else "0")
    return "".join(out)

# ---- local exact recheck of a raw certificate string (mirrors the server's bitset check) ----
def recheck_string(n, s_red, t_blue, cstr):
    """Parse the 0/1 string (colour '1' = red) and verify no red K_s_red and no blue K_t_blue.
    Returns (ok, red_has, blue_has)."""
    if len(cstr) != n * (n - 1) // 2:
        return False, None, None
    radj = [0] * n
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            if cstr[k] == "1":
                radj[i] |= (1 << j); radj[j] |= (1 << i)
            k += 1
    full = (1 << n) - 1
    badj = [(full ^ (1 << i) ^ radj[i]) & full for i in range(n)]
    red_has = has_clique_any(radj, s_red, n)
    blue_has = has_clique_any(badj, t_blue, n)
    return (not red_has and not blue_has), red_has, blue_has

def has_clique_any(adj, size, n):
    """General (not transitivity-reliant) clique existence via bitset BK, for arbitrary graphs."""
    if size <= 1:
        return n >= size
    best = [False]
    order = list(range(n))
    def extend(R_count, P):
        if best[0]:
            return
        if R_count == size:
            best[0] = True
            return
        if R_count + bin(P).count("1") < size:
            return
        c = P
        while c and not best[0]:
            v = (c & -c).bit_length() - 1
            c &= c - 1
            extend(R_count + 1, P & adj[v] & ~((1 << (v + 1)) - 1))
            P &= ~(1 << v)
    extend(0, (1 << n) - 1)
    return best[0]

def search(slug, n, seconds, seed=0):
    """Random-restart cyclic search with a cheap single-flip greedy step.
    Returns (D, tries, secs) for the first fully valid colouring, else (None, tries, secs)."""
    s, t = LADDERS[slug]
    half = n // 2
    rng = random.Random(seed ^ (n * 1000003))
    t0 = time.time()
    tries = 0
    while time.time() - t0 < seconds:
        D = set(d for d in range(1, half + 1) if rng.random() < 0.5)
        tries += 1
        if is_valid(n, D, s, t):
            return sorted(D), tries, round(time.time() - t0, 1)
        order = list(range(1, half + 1)); rng.shuffle(order)
        for d in order:
            D2 = set(D)
            D2.discard(d) if d in D2 else D2.add(d)
            if is_valid(n, D2, s, t):
                return sorted(D2), tries, round(time.time() - t0, 1)
    return None, tries, round(time.time() - t0, 1)

def api(path, payload):
    key = open(KEYPATH).read().strip()
    body = json.dumps(payload).encode()
    r = urllib.request.Request(B + path, data=body,
                               headers={"Authorization": "Bearer " + key,
                                        "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return f.status, f.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:600]
    except Exception as e:
        return "ERR", str(e)[:300]

def selftest():
    # C5 pentagon: n=5, red-distance {1}, proves R(3,3) > 5 (no red K3, no blue K3).
    ok = is_valid(5, {1}, 3, 3)
    assert ok, "C5 should have no red/blue triangle"
    # K5 all-red has a red K3
    assert not is_valid(5, {1, 2}, 3, 3), "all-red K5 must contain red K3"
    # round-trip: cert string rechecks consistently
    cs = cert_string(5, {1}, 0)
    good, rh, bh = recheck_string(5, 3, 3, cs)
    assert good and not rh and not bh, ("recheck mismatch", good, rh, bh)
    assert len(cs) == 10
    # Paley(13) is a classic R(3,5)>13-ish check of the clique routine on a bigger circulant:
    # distances {1,3,4,9,10,12} ~ quadratic residues mod 13; just ensure no crash and determinism.
    _ = is_valid(13, {1, 3, 4}, 3, 6)
    print(json.dumps({"selftest": "PASS", "C5_valid": ok, "cert_len": len(cs), "cert": cs}))

def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest(); return
    if cmd == "search":
        slug = sys.argv[2]; n = int(sys.argv[3]); seconds = float(sys.argv[4])
        do_submit = "--submit" in sys.argv[5:]
        seed = int(time.time())
        best, tries, secs = search(slug, n, seconds, seed)
        s, t = LADDERS[slug]
        if not best:
            print(json.dumps({"slug": slug, "n": n, "found": False, "tries": tries, "sec": secs}))
            return
        # local recheck in BOTH polarities (asymmetric ladders need the right one)
        results = {}
        for pol in (0, 1):
            cs = cert_string(n, best, pol)
            good, rh, bh = recheck_string(n, s, t, cs)
            results[pol] = (good, cs)
        # polarity 0: '1'=red -> red forbidden size s. Our D is the red set, so pol 0 is canonical.
        good0, cs0 = results[0]
        print(json.dumps({"slug": slug, "n": n, "found": True, "D": best, "tries": tries,
                          "sec": secs, "local_ok": good0, "cert_len": len(cs0)}))
        if not good0:
            print(json.dumps({"abort": "local recheck failed; not submitting"}))
            return
        # QUOTA GATE: only ever touch the network if this LOCALLY beats the board record.
        if n <= RECORDS.get(slug, 10 ** 9):
            print(json.dumps({"no_network": f"n={n} does not beat record {RECORDS.get(slug)}; local-only"}))
            return
        # Genuine local breakthrough. Dry-run BOTH colour polarities (asymmetric ladders may use
        # the opposite convention); submit the one the server certifies as beating the record.
        for pol in (0, 1):
            good, cs = results[pol]
            if not good:
                continue
            st, bd = api(f"/api/ladders/{slug}/submit", {"n": n, "colouring": cs, "dry_run": True})
            print(json.dumps({"pol": pol, "dry_run_status": st, "dry_run_resp": bd[:400]}))
            try:
                dj = json.loads(bd)
            except Exception:
                dj = {}
            accept = bool(dj.get("beats_record")) and str(dj.get("status", "")).lower().startswith("would")
            if accept:
                open("LADDER_HIT.json", "w").write(json.dumps({"slug": slug, "n": n, "pol": pol, "D": best}))
                if do_submit:
                    st2, bd2 = api(f"/api/ladders/{slug}/submit", {"n": n, "colouring": cs})
                    print(json.dumps({"SUBMIT_status": st2, "resp": bd2[:400]}))
                return
        print(json.dumps({"no_submit": "neither polarity certified as beating the record"}))

if __name__ == "__main__":
    main()
