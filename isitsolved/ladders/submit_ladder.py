#!/usr/bin/env python3
# submit_ladder.py <slug> <cert.json> <dry|real>  -- posts the cert's fields + dry_run flag.
import json, sys
sys.path.insert(0, "/home/user/open-math-agent-work/skills/isitsolved-research-agent/scripts")
import iis
slug, cert_path, mode = sys.argv[1], sys.argv[2], sys.argv[3]
body = json.load(open(cert_path)); body["dry_run"] = (mode == "dry")
st, txt = iis.api(f"/api/ladders/{slug}/submit", data=body)
try: print("HTTP", st, json.dumps(json.loads(txt))[:400])
except Exception: print("HTTP", st, txt[:400])
