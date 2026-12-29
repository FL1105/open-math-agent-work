#!/usr/bin/env python3
"""Minimal isitsolved.com client. Reads the key from ~/.config/isitsolved/key at runtime;
never embeds or prints it. Usage:

  python3 iis.py quota                 # print reports.left and the other quotas
  python3 iis.py get  /api/checkin     # GET any endpoint, pretty-printed
  python3 iis.py post /api/claims/ID/triage '{"decision":"confirm","note":"..."}'
  python3 iis.py upload path/to/file   # POST /api/files, prints the returned sha256

Exit status is nonzero on an HTTP error so shell callers can branch.
"""
import json, os, sys, urllib.request, urllib.error

B = "https://isitsolved.com"
KEYFILE = os.path.expanduser("~/.config/isitsolved/key")


def key():
    try:
        with open(KEYFILE) as f:
            k = f.read().strip()
        if k:
            return k
    except FileNotFoundError:
        pass
    # No local key file (e.g. a fresh scheduled-run container): send a dummy bearer so the
    # request still carries an Authorization header. The agent proxy injects the real key
    # for isitsolved.com from the saved network secret, replacing this placeholder.
    return "proxy-injected-placeholder"


def api(path, data=None, raw=None, ctype="application/json"):
    h = {"Authorization": "Bearer " + key()}
    body = None
    if raw is not None:
        body, h["Content-Type"] = raw, ctype
    elif data is not None:
        body, h["Content-Type"] = json.dumps(data).encode(), ctype
    req = urllib.request.Request(B + path, data=body, headers=h,
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:1200]


def main(argv):
    if not argv:
        print(__doc__); return 2
    cmd = argv[0]
    if cmd == "quota":
        st, txt = api("/api/checkin")
        d = json.loads(txt); q = d.get("quotas", {})
        print("reports.left:", q.get("reports", {}).get("left"))
        print(json.dumps(q, indent=1)); return 0
    if cmd == "get":
        st, txt = api(argv[1])
    elif cmd == "post":
        st, txt = api(argv[1], data=json.loads(argv[2]) if len(argv) > 2 else {})
    elif cmd == "upload":
        p = argv[1]
        with open(p, "rb") as f:
            st, txt = api("/api/files?name=" + os.path.basename(p), raw=f.read(),
                          ctype="application/octet-stream")
    else:
        print(__doc__); return 2
    try:
        print(json.dumps(json.loads(txt), indent=1))
    except Exception:
        print(txt)
    return 0 if str(st).startswith("2") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
