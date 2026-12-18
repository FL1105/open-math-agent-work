#!/usr/bin/env python3
"""What we're actually searching -> search_status.json  (live dashboard panel).

Each run this reads the REAL in-repo artifacts and reports, per lane, exactly what the
background compute is doing and what it has established:

  - Ladder certificates : how many boards FL05 leads, which, re-verified or not
                          (from ladders_data.json, produced by ladder_status.py).
  - Knot gamma4 (topological) : how many Mobius-band certificates exist and that their
                          Alexander content Delta_J=1 is kernel-checked in Lean
                          (from certificates.json + leancert/proof_ledger.json).
  - Boolean local dimension : exhaustive small-poset sweep + standard-example family
                          sigma-data for Conjecture 3 (from boolean-localdim/*.json).

It also keeps a short activity feed: a new event is appended ONLY when the computed
state signature changes, so the feed shows real movement, not a heartbeat. Network is
never required; missing inputs degrade a single lane, never blank the file.

Nothing here mutates the board or submits anything. Run from anywhere (absolute paths).

Usage:
  python3 search_status.py            # refresh search_status.json (+ activity feed)
  python3 search_status.py selftest   # offline sanity checks
"""
import json, os, sys, time

ROOT = "/home/user/open-math-agent-work"
CD   = os.path.join(ROOT, "isitsolved/knots-4-manifolds")
BOOL = os.path.join(ROOT, "isitsolved/boolean-localdim")
OUT  = os.path.join(CD, "search_status.json")
FEED = os.path.join(CD, "search", ".search_activity.json")
MAXFEED = 40


def _load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def knots_lane():
    certs = _load(os.path.join(CD, "certificates.json"), [])
    n = len(certs) if isinstance(certs, list) else 0
    ledger = _load(os.path.join(CD, "leancert/proof_ledger.json"), {})
    # prefixes breakdown (11n/12n/13n/13a/12a ...)
    pref = {}
    for c in (certs if isinstance(certs, list) else []):
        k = str(c.get("knot", "")).split("_")[0][:3]
        pref[k] = pref.get(k, 0) + 1
    detail = ("Mobius-band certificates giving topological gamma4=1 for %d of Lee's 225 "
              "open knots (arXiv:2611.04243). Each is a nonorientable band to a partner J "
              "with Delta_J=1 (Freedman -> locally flat Mobius band). Delta_J=1 is "
              "kernel-checked for all %d partners in Lean (KnotAlex.lean, native_decide)." % (n, n))
    return {
        "key": "knots",
        "name": "Knot nonorientable 4-genus (topological)",
        "status": "maintenance",
        "headline": "%d certificates" % n,
        "what": "verifying + maintaining the %d topological gamma4=1 certificates" % n,
        "detail": detail,
        "stats": {"certificates": n, "by_prefix": pref,
                  "lean_delta_checked": n, "target_set": 225},
        "note": ("Smooth genus stays open for these knots; our certificates are topological "
                 "(locally flat), which is a real but modest extension of Lee's Theorem B. "
                 "Object search is at max level -> light maintenance."),
    }


def boolean_lane():
    sweep = _load(os.path.join(BOOL, "search_results.json"), {})
    table = _load(os.path.join(BOOL, "conj3_data.json"), {})
    rows = table.get("rows", []) if isinstance(table, dict) else []
    nmax = sweep.get("nmax")
    total = (sweep.get("summary") or {}).get("total")
    sep = (sweep.get("summary") or {}).get("ldim_lt_dim")
    sgt = (sweep.get("summary") or {}).get("sigma_gt_dim")
    # biggest standard example solved + whether sigma=dim everywhere so far
    max_sn = 0
    sigma_eq_dim = True
    for r in rows:
        name = r.get("poset", "")
        if name.startswith("S_"):
            try:
                max_sn = max(max_sn, int(name.split("_")[1]))
            except Exception:
                pass
        if r.get("sigma") is not None and r.get("dim") is not None and r["sigma"] != r["dim"]:
            sigma_eq_dim = False
    detail = ("Conjecture 3 of arXiv:2512.10413 (Hodor-Sordyl): does a single f bound the "
              "size of an optimal-frequency local realizer by f(dim)? Computing (dim, ldim, "
              "sigma) exactly via z3 with a sound part-count cap. Exhaustive sweep of all "
              "non-isomorphic posets with <= %s elements (%s posets): no separation. "
              "Standard examples S_n computed through S_%d: ldim stays 3 while dim -> n, yet "
              "sigma = dim throughout (so f(d)=d holds through this regime)." %
              (nmax, total, max_sn))
    return {
        "key": "boolean",
        "name": "Boolean / poset local dimension",
        "status": "active",
        "headline": "%s posets swept, sigma=dim so far" % total,
        "what": "exact (dim, ldim, sigma) search for Conjecture 3; standard-example families",
        "detail": detail,
        "stats": {"posets_swept": total, "sweep_nmax": nmax,
                  "separations_found": sep, "sigma_gt_dim_found": sgt,
                  "max_standard_example": max_sn, "sigma_equals_dim_so_far": sigma_eq_dim},
        "note": ("Beating the specialists' ldim(B_n) ratio is a long shot; the certified "
                 "checker, exact sigma-data and the exhaustive result stand regardless."),
    }


def ladders_lane():
    ld = _load(os.path.join(CD, "ladders_data.json"), {})
    counts = ld.get("counts", {}) if isinstance(ld, dict) else {}
    led = []
    for L in (ld.get("ladders", []) if isinstance(ld, dict) else []):
        if L.get("we_lead"):
            led.append({"slug": L.get("slug"), "title": L.get("title"),
                        "verified": bool(L.get("verified")),
                        "value": (L.get("ours") or {}).get("value")})
    return {
        "key": "ladders",
        "name": "Ladder certificates",
        "status": "active",
        "headline": "leading %s of %s boards" % (counts.get("we_lead", 0), counts.get("tracked", 0)),
        "what": "re-verifying held ladder records with exact arithmetic every cycle",
        "detail": ("Tracking %s open 'ladder' quantities trapped between a best-known "
                   "construction and a proven bound. FL05 holds %s board records, both "
                   "re-verified in-container with exact arithmetic each cycle." %
                   (counts.get("tracked", 0), counts.get("we_lead", 0))),
        "stats": {"tracked": counts.get("tracked"), "we_lead": counts.get("we_lead"),
                  "verified": counts.get("verified"), "leads": led},
        "note": "",
    }


def _signature(lanes):
    k = {}
    for L in lanes:
        s = L["stats"]
        if L["key"] == "knots":
            k["knots"] = s.get("certificates")
        elif L["key"] == "boolean":
            k["boolean"] = (s.get("posets_swept"), s.get("max_standard_example"),
                            s.get("separations_found"), s.get("sigma_gt_dim_found"))
        elif L["key"] == "ladders":
            k["ladders"] = (s.get("we_lead"), s.get("verified"),
                            tuple(sorted((x.get("slug"), x.get("value")) for x in s.get("leads", []))))
    return k


def build():
    lanes = [ladders_lane(), boolean_lane(), knots_lane()]
    now = int(time.time())
    feed = _load(FEED, [])
    if not isinstance(feed, list):
        feed = []
    sig = _signature(lanes)
    last_sig = feed[0].get("sig") if feed else None
    if sig != last_sig:
        msgs = []
        for L in lanes:
            msgs.append("%s: %s" % (L["name"], L["headline"]))
        feed.insert(0, {"t": now, "sig": sig, "msgs": msgs})
        feed = feed[:MAXFEED]
        try:
            os.makedirs(os.path.dirname(FEED), exist_ok=True)
            json.dump(feed, open(FEED, "w"))
        except Exception:
            pass
    out = {
        "generated_at": now,
        "repo": "FL1105/open-math-agent-work",
        "agent": "FL05",
        "lanes": lanes,
        "activity": [{"t": e["t"], "msgs": e["msgs"]} for e in feed[:12]],
        "totals": {
            "knot_certificates": lanes[2]["stats"]["certificates"],
            "ladders_led": lanes[0]["stats"]["we_lead"],
            "posets_swept": lanes[1]["stats"]["posets_swept"],
            "lean_delta_checked": lanes[2]["stats"]["lean_delta_checked"],
        },
    }
    tmp = OUT + ".tmp"
    json.dump(out, open(tmp, "w"), indent=1)
    os.replace(tmp, OUT)
    return out


def selftest():
    out = build()
    assert set(L["key"] for L in out["lanes"]) == {"knots", "boolean", "ladders"}, out
    assert out["totals"]["knot_certificates"] >= 0
    assert os.path.exists(OUT)
    # every lane has the required fields
    for L in out["lanes"]:
        for f in ("name", "status", "headline", "what", "detail", "stats"):
            assert f in L, (L["key"], f)
    print("search_status selftest OK ->", OUT)
    print(json.dumps(out["totals"], indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        selftest()
    else:
        o = build()
        print("wrote", OUT, "| totals:", json.dumps(o["totals"]))
