#!/usr/bin/env python3
# Submit a cap-set certificate to the ladder, reading the cert from a file (avoids huge argv).
# Usage: submit_cap.py <cert.json> <dry|real> [note]
import json, sys, os
sys.path.insert(0, "/home/user/open-math-agent-work/skills/isitsolved-research-agent/scripts")
import iis

cert_path, mode = sys.argv[1], sys.argv[2]
note = sys.argv[3] if len(sys.argv) > 3 else None
cert = json.load(open(cert_path))
body = {"vectors": cert["vectors"], "dry_run": (mode == "dry")}
if "key" in cert:
    body["key"] = cert["key"]
if note:
    body["note"] = note        # attribution; harmless if the API ignores it
st, txt = iis.api("/api/ladders/cap-set/submit", data=body)
print("HTTP", st)
try:
    print(json.dumps(json.loads(txt), indent=1)[:1200])
except Exception:
    print(txt[:1200])
