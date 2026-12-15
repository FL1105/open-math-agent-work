#!/usr/bin/env python3
"""B1 - source-of-truth database for Lee's 225 open knots.

Assembles knots_db.json from local data (no external deps):
  h1_225.json     : {task: [det]}                 -> determinant (|H_1(double cover)|)
  lf_225.json     : {task: [type, order, m, flag]} -> linking form; flag is False  => obstructed
  certificates.json                               -> our topological certs (partner J, checks)
  sinvariants.json                                -> s, tau, eps for partners/knots

Fields left null here (sigma, upsilon, batson, bounds) are filled by later builds (B2/B3).
Status: 'certified' (topological Mobius band, gamma4_top=1) | 'obstructed_open' | 'open'.
Idempotent; safe to re-run. Writes knots_db.json next to certificates.json."""
import json, os, re, collections

CD = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds"
KN = "/tmp/claude-0/s/996859327849/scratchpad/knots"
OUT = os.path.join(CD, "knots_db.json")

def norm(name):
    """knot-11n36 / 11n_36 / K11n36 -> 11n36 (lowercase a/n family tag preserved)."""
    s = str(name).replace("knot-", "").replace("_", "")
    s = re.sub(r"^K", "", s)
    return s

def main():
    h1 = json.load(open(os.path.join(KN, "h1_225.json")))
    lf = json.load(open(os.path.join(KN, "lf_225.json")))
    certs = json.load(open(os.path.join(CD, "certificates.json")))
    try:
        sinv = json.load(open(os.path.join(CD, "sinvariants.json")))
    except Exception:
        sinv = []

    cert_by = {c["task"]: c for c in certs}
    sinv_by = {}
    for e in sinv:
        sinv_by[norm(e.get("knot"))] = e
    # merge B2 upsilon results if present (keyed by cleaned name)
    ups = {}
    try:
        ups = json.load(open(os.path.join(KN, "upsilon_225.json"))).get("results", {})
    except Exception:
        ups = {}

    rows = []
    for task in sorted(h1.keys()):
        name = norm(task)
        det = h1[task][0] if isinstance(h1[task], list) and h1[task] else None
        lfe = lf.get(task, [None, None, None, True])
        obstructed = (lfe[3] is False) if len(lfe) > 3 else False
        c = cert_by.get(task)
        if c:
            status = "certified"
            gamma4_top = 1
            ch = c.get("checks", {})
            partner = (c.get("J_identified") or "").strip() or None
            tau = ch.get("tau"); eps = ch.get("eps")
        else:
            status = "obstructed_open" if obstructed else "open"
            gamma4_top = None
            partner = None
            tau = eps = None
        si = sinv_by.get(name, {})
        s = si.get("s")
        if tau is None: tau = si.get("tau")
        if eps is None: eps = si.get("eps")
        gamma4_smooth = c.get("gamma4_smooth") if c else None
        u = ups.get(name, {})
        u_sigma = u.get("sigma"); u_u1 = u.get("u1"); u_bound = u.get("bound")

        rows.append({
            "name": name,
            "task": task,
            "det": det,
            "lf_type": lfe[0] if lfe else None,
            "lf_order": lfe[1] if len(lfe) > 1 else None,
            "obstructed": obstructed,
            "status": status,
            "gamma4_top": gamma4_top,
            "gamma4_smooth": gamma4_smooth,
            "partner_J": partner,
            "s": s, "tau": tau, "eps": eps,
            "sigma": u_sigma,       # standard convention (= -sig of Seifert form)
            "upsilon": u_u1,        # Y_K(1)
            "upsilon_bound": u_bound,  # |Y(1) - sigma/2| (B2); <=1 for all computed => settles none
            "batson_bound": None,   # filled by B3
            "nonor_lower": 1,       # best proven lower bound; ALWAYS 1 until a VERIFIED settlement raises it to 2
        })

    counts = collections.Counter(r["status"] for r in rows)
    db = {
        "generated_from": "local: h1_225, lf_225, certificates.json, sinvariants.json",
        "total": len(rows),
        "counts": dict(counts),
        "note": "Source of truth for the 225 open knots (Lee arXiv:2611.04243). "
                "sigma/upsilon/batson are filled by later builds; nonor_lower is a provisional "
                "lower bound and is only raised to 2 by a VERIFIED settlement, never by heuristics.",
        "knots": rows,
    }
    json.dump(db, open(OUT, "w"), indent=1)
    print(json.dumps({"wrote": OUT, "total": len(rows), "counts": dict(counts)}))

if __name__ == "__main__":
    main()
