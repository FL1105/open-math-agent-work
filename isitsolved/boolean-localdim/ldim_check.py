#!/usr/bin/env python3
"""Exact checker for local-realizer certificates of the Boolean lattice B_N.

Background (Hodor–Sordyl, arXiv:2512.10413, "Local dimension of a Boolean lattice"):
B_N is the poset of subsets of [N]={1..N} under inclusion, elements encoded as the
integer bitmask of the subset (0..2^N-1). A *partial linear extension* (PLE) is a
linear order on a subset X of elements that respects inclusion on X. A *local
realizer* is a family of PLEs such that

  * every pair of distinct elements co-occurs in at least one PLE, and
  * for all A,B:  A < B  (A subset of B)  iff  no PLE lists B before A.

Equivalently (and this is exactly what we verify, matching the authors' verify.py):
  - comparable pair A ⊂ B: some PLE lists A before B, and NONE lists B before A;
  - incomparable pair A,B: some PLE lists A before B AND some PLE lists B before A.

The *frequency* of a realizer is the max over elements of how many PLEs contain it.
ldim(B_N) = min frequency over all local realizers. A valid realizer of frequency f
is therefore an EXACT certificate that  ldim(B_N) <= f  (an upper bound only; it says
nothing about optimality / lower bounds).

This checker is independent of the reference implementation: it reads ALL non-empty
lines of a file as PLEs (robust to the trailing-newline / fixed-line-count quirks),
infers N from the elements, and verifies every pair with precomputed position maps.
It never trusts a claimed frequency; it recomputes it.

Usage:
  python3 -I ldim_check.py FILE [FILE ...]   # verify each realizer file
  python3 -I ldim_check.py selftest          # offline unit tests

A realizer FILE: one PLE per line, space-separated subset bitmasks (ints in 0..2^N-1).
"""
import sys


def is_subset(A, B):
    """A ⊆ B as bitmasks."""
    return (A | B) == B


def parse(path):
    ples = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            ples.append([int(x) for x in line.split()])
    return ples


def infer_N(ples):
    mx = 0
    for p in ples:
        for e in p:
            if e > mx:
                mx = e
    return max(1, mx.bit_length())  # 2^N-1 has exactly N bits


def verify(ples, N, max_violations=10):
    """Return (ok, frequency, info). info holds counts and up to max_violations examples."""
    U = 1 << N
    viol = []

    # structural checks: entries in range, distinct within a PLE
    for li, p in enumerate(ples):
        if len(set(p)) != len(p):
            viol.append(("dup_in_ple", li))
        for e in p:
            if e < 0 or e >= U:
                viol.append(("out_of_range", li, e))
    # position maps: pos[k][e] = index of e in PLE k, or -1
    pos = [dict() for _ in ples]
    for k, p in enumerate(ples):
        for i, e in enumerate(p):
            pos[k].setdefault(e, i)

    # coverage: every element must appear at least once
    seen = set()
    for p in ples:
        seen.update(p)
    missing = [e for e in range(U) if e not in seen]
    if missing:
        viol.append(("uncovered_elements", len(missing), missing[:8]))

    # pairwise relation checks
    bad_pairs = 0
    for A in range(U):
        for B in range(A + 1, U):
            a_before_b = False  # some PLE lists A before B
            b_before_a = False  # some PLE lists B before A
            for k in range(len(ples)):
                ia = pos[k].get(A, -1)
                ib = pos[k].get(B, -1)
                if ia == -1 or ib == -1:
                    continue
                if ia < ib:
                    a_before_b = True
                else:
                    b_before_a = True
            aB = is_subset(A, B)   # A ⊂ B  (A != B here)
            bA = is_subset(B, A)   # B ⊂ A
            if aB:
                ok_pair = a_before_b and not b_before_a
            elif bA:
                ok_pair = b_before_a and not a_before_b
            else:  # incomparable
                ok_pair = a_before_b and b_before_a
            if not ok_pair:
                bad_pairs += 1
                if len(viol) < max_violations:
                    viol.append(("bad_pair", A, B, "A<B" if aB else ("B<A" if bA else "incmp"),
                                 a_before_b, b_before_a))

    # frequency = max element occurrence count across PLEs
    freq = 0
    for e in range(U):
        c = sum(1 for k in range(len(ples)) if e in pos[k])
        if c > freq:
            freq = c

    ok = (bad_pairs == 0 and not missing and
          all(v[0] not in ("dup_in_ple", "out_of_range") for v in viol))
    info = {"N": N, "num_ples": len(ples), "bad_pairs": bad_pairs,
            "uncovered": len(missing), "examples": viol[:max_violations]}
    return ok, freq, info


def selftest():
    # B_1: elements {0,1}, 0 ⊂ 1. One PLE [0,1] is a valid realizer of frequency 1.
    ok, f, _ = verify([[0, 1]], 1)
    assert ok and f == 1, (ok, f)
    # B_2: elements 0={}, 1={1}, 2={2}, 3={1,2}. 1 and 2 are incomparable -> need both orders.
    # dim(B_2)=2; the two full linear extensions realize it, frequency 2.
    r = [[0, 1, 2, 3], [0, 2, 1, 3]]
    ok, f, info = verify(r, 2)
    assert ok and f == 2, (ok, f, info)
    # a broken realizer: single chain cannot witness the incomparable pair both ways
    ok2, f2, _ = verify([[0, 1, 2, 3]], 2)
    assert not ok2, "single chain must fail on incomparable pair"
    # a reversed comparable pair must fail: list 3 before 1 (3={1,2} ⊃ {1}=1) in a chain
    ok3, _, _ = verify([[0, 3, 1, 2], [0, 2, 1, 3]], 2)
    assert not ok3, "reversed comparable pair must fail"
    print("ldim_check selftest OK")


def main(argv):
    if not argv or argv[0] == "selftest":
        selftest()
        return
    rc = 0
    for path in argv:
        ples = parse(path)
        N = infer_N(ples)
        ok, freq, info = verify(ples, N)
        tag = "VALID" if ok else "INVALID"
        print(f"{tag}  {path}")
        print(f"    N={info['N']}  PLEs={info['num_ples']}  frequency={freq}  "
              f"=> ldim(B_{info['N']}) <= {freq}" if ok else
              f"    N={info['N']}  PLEs={info['num_ples']}  bad_pairs={info['bad_pairs']}  "
              f"uncovered={info['uncovered']}")
        if not ok:
            rc = 1
            for ex in info["examples"]:
                print("      violation:", ex)
    sys.exit(rc)


if __name__ == "__main__":
    main(sys.argv[1:])
