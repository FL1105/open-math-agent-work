#!/usr/bin/env python3
# Independent Golomb-ruler verifier + cert writer.
# A list of marks is a Golomb ruler iff all pairwise differences are distinct.
import json, sys, os

def verify(marks):
    m = sorted(set(marks))
    assert len(m) == len(marks), "duplicate marks"
    diffs = []
    for i in range(len(m)):
        for j in range(i+1, len(m)):
            diffs.append(m[j]-m[i])
    ok = len(diffs) == len(set(diffs))
    return {"marks": m, "n": len(m), "length": m[-1]-m[0],
            "num_diffs": len(diffs), "distinct": len(set(diffs)), "is_golomb": ok}

# known rulers {n: (expected_length, marks)}
RULERS = {
 24: (425, [0,9,33,37,38,97,122,129,140,142,152,191,205,208,252,278,286,326,332,353,368,384,403,425]),
 25: (480, [0,12,29,39,72,91,146,157,160,161,166,191,207,214,258,290,316,354,372,394,396,431,459,467,480]),
 26: (492, [0,1,33,83,104,110,124,163,185,200,203,249,251,258,314,318,343,356,386,430,440,456,464,475,487,492]),
 27: (553, [0,3,15,41,66,95,97,106,142,152,220,221,225,242,295,330,338,354,382,388,402,415,486,504,523,546,553]),
 28: (585, [0,3,15,41,66,95,97,106,142,152,220,221,225,242,295,330,338,354,382,388,402,415,486,504,523,546,553,585]),
}

if __name__ == "__main__":
    out="/tmp/claude-0/s/996859327849/scratchpad/codes/golomb_subs"; os.makedirs(out,exist_ok=True)
    for n,(L,marks) in sorted(RULERS.items()):
        r = verify(marks)
        status = "OK" if (r["is_golomb"] and r["n"]==n and r["length"]==L) else "MISMATCH"
        print(f"n={n}: marks={r['n']} length={r['length']} (want {L}) diffs {r['distinct']}/{r['num_diffs']} golomb={r['is_golomb']} -> {status}")
        if status=="OK":
            json.dump({"marks": r["marks"]}, open(f"{out}/g{n}.json","w"))
