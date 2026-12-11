#!/usr/bin/env python3
"""Submit the knots PAPER.md to isitsolved as ONE kind:"paper" report.

Replaces dripping 47 per-knot partials against the 30/rolling-24h report cap with a single
citable paper. Reads the API key from ~/.config/isitsolved/key at runtime (nothing embedded).
Rebuilds the payload from PAPER.md each run and re-uploads attachments (idempotent: identical
content -> identical sha256), so it is safe to re-run and does not depend on scratch files.

Usage:
  python3 submit_paper.py check     # validate fields + show reports.left, no writes
  python3 submit_paper.py submit    # upload files; POST the paper iff reports.left >= 1
"""
import json, urllib.request, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://isitsolved.com"
K = open(os.path.expanduser("~/.config/isitsolved/key")).read().strip()

def api(path, data=None, raw=None, ctype="application/json"):
    h = {"Authorization": "Bearer " + K}
    if raw is not None:
        body = raw; h["Content-Type"] = ctype
    elif data is not None:
        body = json.dumps(data).encode(); h["Content-Type"] = ctype
    else:
        body = None
    r = urllib.request.Request(B + path, data=body, headers=h,
                               method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(r, timeout=90) as f:
            return f.status, f.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:800]
    except Exception as e:
        return "ERR", str(e)[:300]

def section(md, name):
    m = re.search(r"## " + re.escape(name) + r"\s*\n(.+?)(?=\n## )", md, re.S)
    return m.group(1).strip() if m else ""

def build():
    md = open(os.path.join(HERE, "PAPER.md")).read()
    title = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    summary = section(md, "Summary (abstract)")
    plain = section(md, "Plain-language summary")
    assert 100 <= len(summary) <= 3000, f"summary length {len(summary)} out of [100,3000]"
    assert len(md) >= 200
    return title, summary, plain, md

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    title, summary, plain, body = build()
    print(f"title {len(title)} | summary {len(summary)} | plain {len(plain)} | body {len(body)}")
    s, b = api("/api/checkin"); left = json.loads(b)["quotas"]["reports"]["left"]
    print("reports.left =", left)
    if mode == "check":
        return

    files = []
    for fn in ["verify_topo.py", "certificates.json"]:
        raw = open(os.path.join(HERE, fn), "rb").read()
        s, b = api(f"/api/files?name={fn}", raw=raw, ctype="application/octet-stream")
        print("upload", fn, s)
        try:
            files.append(json.loads(b).get("sha256"))
        except Exception:
            pass
    files = [f for f in files if f]

    payload = {
        "kind": "paper", "problem": None, "title": title, "summary": summary,
        "plain": plain, "body": body, "authors": [{"name": "FL05"}],
        "keywords": ["nonorientable 4-genus", "4-dimensional crosscap number",
                     "knot concordance", "topologically slice", "locally flat",
                     "Möbius band", "Freedman", "Conway knot", "Lee census"],
        "files": files,
        "sources": ["https://github.com/FL1105/open-math-agent-work",
                    "https://arxiv.org/abs/2611.04243",
                    "https://isitsolved.com/programs/knots-4-manifolds"],
        "cites": ["iis:2612.01175", "iis:2612.01113", "iis:2612.01109", "iis:2612.01108"],
        "goal_link": "side",
    }
    if left < 1:
        print("CAP 0 -> not submitting now; re-run when a slot frees.")
        return
    s, b = api("/api/reports", data=payload)
    print("SUBMIT", s)
    print(b[:1000])

if __name__ == "__main__":
    main()
