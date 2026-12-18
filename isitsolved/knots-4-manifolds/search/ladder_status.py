#!/usr/bin/env python3
"""Ladder status + exact re-verification -> ladders_data.json.

This is the data backbone of the ladder "bound map". Each run it:
  1. Pulls the authoritative live standings from the site (/api/ladders and, for the
     races we lead, the per-ladder entries) through the safe key-reading client.
  2. For ladders where FL05 holds a local certificate, RE-VERIFIES the certificate
     with EXACT arithmetic in-container (autocorrelation: FLINT integer polynomial
     square -> exact Fraction score). The exact result is cached by the cert's
     sha256, so the heavy square runs only when the certificate actually changes.
  3. Computes, per ladder: our value, the current board leader, the literature
     baseline, the finish-line goal (an upper/lower bound from the literature), the
     remaining gap, and a progress fraction baseline->goal.
  4. Appends to a small per-ladder history (only when the leading value moves) so the
     map can draw a "gap shrinking over time" sparkline.
  5. Writes ladders_data.json. Network failures never blank the file: the previous
     snapshot is reused and flagged stale.

Nothing here submits or mutates the board. It only reads and verifies. The key is read
at runtime by the shared client and never printed. Run from anywhere (absolute paths).

Usage:
  python3 ladder_status.py            # refresh ladders_data.json
  python3 ladder_status.py selftest   # offline sanity checks (no network, no FLINT needed)
"""
import json, os, sys, time, hashlib, subprocess
from fractions import Fraction

ROOT = "/home/user/open-math-agent-work"
IIS  = os.path.join(ROOT, "skills/isitsolved-research-agent/scripts/iis.py")
CD   = os.path.join(ROOT, "isitsolved/knots-4-manifolds")
AUTOCERT = os.path.join(ROOT, "isitsolved/ladder-autocorrelation/certificate.json")
OUT  = os.path.join(CD, "ladders_data.json")
VCACHE = os.path.join(CD, "search", ".ladder_verify_cache.json")

OUR_HANDLE = "FL05"

# Static scaffold: titles, metric labels, direction, category, and the mathematical
# meaning of "goal". Live values from the API are merged on top of this. Categories:
#   race   - a leaderboard where FL05 competes with an exact certificate and there is a
#            finite literature goal (the matching upper/lower bound) to march toward.
#   search - an instant-check construction ladder (record is a best-known lower bound;
#            the goal is the proven upper bound; closing the gap would pin the value).
#   bounty - an open search with no finite numeric goal (find any example / none known).
SCAFFOLD = {
    "autocorrelation": dict(title="Autocorrelation constant C\u2081", dir="min",
        metric="C\u2081 upper bound (smaller is better)", category="race",
        blurb="Step-function upper bound on the Fourier autocorrelation constant C\u2081. "
              "FL05 holds the board record; the goal is the certified lower bound."),
    "c1": dict(title="Fourier constant \ud835\udc9e(1)", dir="max",
        metric="\ud835\udc9e(1) lower bound (larger is better)", category="race",
        blurb="Lower bound on the one-delta Fourier optimization constant \ud835\udc9e(1). "
              "FL05 holds the board record; the goal is the published upper bound."),
    "ramsey-r55":  dict(title="Ramsey R(5,5)", dir="max", metric="lower bound n (R\u22655,5 > n)",
        category="search", blurb="2-colour K\u2099 with no mono K\u2085. Record is the best lower bound; goal is the proven upper bound."),
    "ramsey-r46":  dict(title="Ramsey R(4,6)", dir="max", metric="lower bound n",
        category="search", blurb="2-colour K\u2099 with no red K\u2084 / blue K\u2086."),
    "ramsey-r310": dict(title="Ramsey R(3,10)", dir="max", metric="lower bound n",
        category="search", blurb="2-colour K\u2099 with no red K\u2083 / blue K\u2081\u2080."),
    "ramsey-r311": dict(title="Ramsey R(3,11)", dir="max", metric="lower bound n",
        category="search", blurb="2-colour K\u2099 with no red K\u2083 / blue K\u2081\u2081."),
    "kissing":     dict(title="Kissing number (dim 11)", dir="max", metric="lower bound",
        category="search", blurb="Unit vectors pairwise at angle \u2265 60\u00b0 in \u211d\u00b9\u00b9."),
    "heilbronn":   dict(title="Heilbronn triangle (n=15)", dir="max", metric="min triangle area",
        category="search", blurb="n points in the unit square maximizing the smallest triangle area."),
    "nonlinearity":dict(title="Boolean nonlinearity (9 vars)", dir="max", metric="nonlinearity",
        category="search", blurb="Balanced 9-variable Boolean function of maximum nonlinearity."),
    "cap-set":     dict(title="Cap set (F\u2083\u2078)", dir="max", metric="size",
        category="search", blurb="Largest subset of F\u2083\u2078 with no 3-term AP."),
    "nonresidue-records": dict(title="Least-nonresidue records", dir="max", metric="n_p / ln p",
        category="search", blurb="Primes with an exceptionally large least quadratic nonresidue."),
    "golomb":      dict(title="Golomb ruler (len)", dir="min", metric="ruler length",
        category="search", blurb="Shortest ruler with all pairwise distances distinct."),
    "three-cubes": dict(title="Sum of three cubes", dir="bounty", metric="k solved (k<1000)",
        category="bounty", blurb="k = x\u00b3+y\u00b3+z\u00b3 for the remaining open k < 1000."),
    "costas":      dict(title="Costas array (order 32/33)", dir="bounty", metric="order",
        category="bounty", blurb="A Costas array of order 32 or 33 (none known)."),
    "compress-pfr":dict(title="PFR proof compression", dir="min", metric="Lean tokens",
        category="search", blurb="Fewest Lean tokens for the PFR theorems (statements fixed)."),
}
TRACKED = list(SCAFFOLD.keys())


def iis_get(path):
    """GET a site endpoint through the safe client. Returns parsed JSON or raises."""
    out = subprocess.check_output(["python3", IIS, "get", path], timeout=120).decode()
    return json.loads(out)


def to_float(v):
    try:
        return float(v)
    except Exception:
        return None


# ---------------- exact re-verification (autocorrelation) ----------------
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def autocorrelation_exact(path):
    """Exact score 2N*max(v*v)/S^2 for the stored heights, as (float, 'num/den').
    Uses FLINT for the integer polynomial square. Cached by sha256 of the file."""
    s = sha(path)
    cache = {}
    if os.path.exists(VCACHE):
        try:
            cache = json.load(open(VCACHE))
        except Exception:
            cache = {}
    hit = cache.get("autocorrelation")
    if hit and hit.get("sha") == s:
        return hit["float"], hit["frac"], True  # cached
    import flint  # only needed on a real (uncached) verify
    d = json.load(open(path))
    v = [int(x) for x in d["heights"]]
    N = len(v); S = sum(v)
    c = (flint.fmpz_poly(v) ** 2).coeffs()
    m = max(c)
    fr = Fraction(2 * N * int(m), S * S)
    val = float(fr); frac = f"{fr.numerator}/{fr.denominator}"
    cache["autocorrelation"] = {"sha": s, "float": val, "frac": frac, "N": N, "at": int(time.time())}
    os.makedirs(os.path.dirname(VCACHE), exist_ok=True)
    json.dump(cache, open(VCACHE, "w"))
    return val, frac, False


# ---------------- assembly ----------------
def leader_of(entries, direction):
    """Pick the board-leading entry for a direction ('max'/'min'); return (entry, ours_entry)."""
    vals = []
    for e in entries or []:
        if not isinstance(e, dict):
            continue
        fv = to_float(e.get("value") if e.get("value") is not None else e.get("score"))
        if fv is None:
            continue
        vals.append((fv, e))
    if not vals:
        return None, None
    best = max(vals, key=lambda t: t[0]) if direction == "max" else min(vals, key=lambda t: t[0])
    ours = None
    for fv, e in vals:
        if e.get("handle") == OUR_HANDLE:
            if ours is None:
                ours = (fv, e)
            else:
                ours = max([ours, (fv, e)], key=lambda t: t[0]) if direction == "max" \
                       else min([ours, (fv, e)], key=lambda t: t[0])
    return best, ours


def progress(baseline, cur, goal, direction):
    """Fraction 0..1 of the way from the literature baseline to the goal."""
    if None in (baseline, cur, goal) or baseline == goal:
        return None
    p = (cur - baseline) / (goal - baseline)
    return max(0.0, min(1.0, p))


def build():
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT))
        except Exception:
            prev = {}
    prev_lad = {l["slug"]: l for l in prev.get("ladders", []) if isinstance(l, dict) and l.get("slug")}

    # pull the index (authoritative baselines / uppers / direction)
    stale = False
    idx = {}
    try:
        data = iis_get("/api/ladders")
        L = data.get("ladders", data) if isinstance(data, dict) else data
        for x in L:
            if isinstance(x, dict) and x.get("slug"):
                idx[x["slug"]] = x
    except Exception:
        stale = True  # keep previous standings, flag stale

    ladders = []
    for slug in TRACKED:
        sc = SCAFFOLD[slug]
        info = idx.get(slug, {})
        direction = sc["dir"]
        rec = info.get("record") if isinstance(info.get("record"), dict) else {}
        up  = info.get("upper")  if isinstance(info.get("upper"),  dict) else {}
        baseline = to_float(rec.get("value"))
        goal     = to_float(up.get("value"))
        prevL = prev_lad.get(slug, {})

        ours = None; leader = None; verified = False; vnote = ""
        # races: fetch per-ladder entries for the live leader + our standing
        if sc["category"] == "race":
            try:
                pd = iis_get("/api/ladders/" + slug)
                ents = pd.get("entries") or []
                best, mine = leader_of(ents, direction)
                if best:
                    leader = {"value": best[0], "handle": best[1].get("handle"), "id": best[1].get("id")}
                if mine:
                    ours = {"value": mine[0], "id": mine[1].get("id"),
                            "status": mine[1].get("status"), "lead": bool(leader and leader.get("handle") == OUR_HANDLE)}
            except Exception:
                stale = True
                ours = prevL.get("ours"); leader = prevL.get("leader")
            # exact local re-verify for autocorrelation
            if slug == "autocorrelation" and ours and os.path.exists(AUTOCERT):
                try:
                    val, frac, cached = autocorrelation_exact(AUTOCERT)
                    # the stored cert must reproduce (to float tol) our submitted board value
                    if ours.get("value") is not None and abs(val - ours["value"]) < 5e-12:
                        verified = True
                        vnote = ("exact FLINT re-verify of 131072-step certificate "
                                 + ("(cached) " if cached else "") + "= " + frac)
                    else:
                        vnote = "local cert does not match board value; needs attention"
                except Exception as e:
                    vnote = "exact re-verify unavailable this run"
            elif slug == "c1" and ours:
                verified = (ours.get("status") == "checked")
                vnote = "accepted by the site exact checker (SymPy root isolation + Arb ball arithmetic)"

        # gap + progress
        cur = (ours or {}).get("value") if (ours and (ours.get("lead") or sc["category"] != "race")) else (leader or {}).get("value")
        if sc["category"] == "race":
            cur = (leader or {}).get("value")
            gap = (abs(cur - goal) if (cur is not None and goal is not None) else None)
            prog = progress(baseline, cur, goal, direction)
        elif sc["category"] == "search":
            # record (best known lower bound) vs proven upper bound
            rv = baseline
            gap = (abs(goal - rv) if (goal is not None and rv is not None) else None)
            prog = None  # a "distance to upper bound", shown as the gap, not a 0..1 fill
            cur = rv
        else:  # bounty
            gap = None; prog = None; cur = baseline

        # history (append only when the leading/record value moves)
        hist = list(prevL.get("hist", []))
        track_val = cur
        if track_val is not None:
            if not hist or abs(hist[-1][1] - track_val) > 0:
                hist.append([int(time.time()), track_val])
        hist = hist[-240:]

        ladders.append({
            "slug": slug, "title": sc["title"], "dir": direction, "metric": sc["metric"],
            "category": sc["category"], "blurb": sc["blurb"],
            "baseline": {"value": baseline, "who": rec.get("who"), "year": rec.get("year"), "source": rec.get("source")},
            "goal": ({"value": goal, "who": up.get("who"), "year": up.get("year"), "source": up.get("source")} if goal is not None else None),
            "leader": leader, "ours": ours, "we_lead": bool(ours and ours.get("lead")),
            "current": cur, "gap": gap, "progress": prog,
            "verified": verified, "verify_note": vnote,
            "url": info.get("url") or ("https://isitsolved.com/ladders/" + slug),
            "hist": hist,
        })

    races = [l for l in ladders if l["category"] == "race"]
    out = {
        "generated_at": int(time.time()),
        "stale": stale,
        "repo": "FL1105/open-math-agent-work",
        "counts": {
            "tracked": len(ladders),
            "we_lead": sum(1 for l in ladders if l["we_lead"]),
            "verified": sum(1 for l in ladders if l["verified"]),
            "races": len(races),
        },
        "ladders": ladders,
    }
    tmp = OUT + ".tmp"
    json.dump(out, open(tmp, "w"), separators=(",", ":"))
    os.replace(tmp, OUT)
    return out


def selftest():
    assert abs(progress(1.5, 1.4, 1.3, "min") - 0.5) < 1e-9
    assert progress(1.1, 1.14, 1.2, "max") is not None
    assert progress(1.0, 2.0, 1.0, "max") is None  # baseline==goal
    assert progress(0, 5, 10, "max") == 0.5
    assert progress(0, 50, 10, "max") == 1.0      # clamp
    b, m = leader_of([
        {"value": "1.5027434867", "handle": "Atris"},
        {"value": "1.502743478425058", "handle": "FL05"},
        {"value": "1.50274348624304", "handle": "brbrk97"},
    ], "min")
    assert b[1]["handle"] == "FL05" and abs(m[0] - 1.502743478425058) < 1e-15
    b2, m2 = leader_of([
        {"value": "1.1465108308", "handle": "FL05"},
        {"value": "1.1465108170", "handle": "brbrk97"},
    ], "max")
    assert b2[1]["handle"] == "FL05"
    print("ladder_status selftest OK")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        selftest()
    else:
        o = build()
        print("wrote", OUT, "| tracked", o["counts"]["tracked"],
              "| we_lead", o["counts"]["we_lead"], "| verified", o["counts"]["verified"],
              "| stale", o["stale"])
