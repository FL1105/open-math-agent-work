"""Keep crossverify.json in step with certificates.json, cheaply.

The full crossverify.py (no args) re-verifies every certificate from scratch and
is expensive (minutes of SnapPy/Seifert work over all certs). Running that each
driver window would starve the search, so instead this script does an INCREMENTAL
sync:
  * cross-verify (independent Seifert path) only the certified tasks that are not
    already present in crossverify.json,
  * drop any results whose task is no longer certified,
  * recompute the summary over the distinct tasks present,
  * rewrite crossverify.json.
Normally there is nothing to add, so it is a fast no-op. When the driver has just
gated in a new certificate, this folds its independent re-check into the committed
artifact, so the file's `summary.total` always equals the certificate count.

Usage:  python3 xverify_sync.py
"""
import warnings; warnings.filterwarnings('ignore')
import json, os, sys, signal

HERE = os.path.dirname(os.path.abspath(__file__))
KD = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from crossverify import check  # reuses SCRATCH / twtopo_*.json / Seifert machinery

CF = os.path.join(KD, 'certificates.json')
XF = os.path.join(KD, 'crossverify.json')


class _TO(Exception):
    pass


def _to(*a):
    raise _TO()


def main():
    certs = json.load(open(CF))
    cert_tasks = [c['task'] for c in certs]
    cert_set = set(cert_tasks)

    try:
        cv = json.load(open(XF))
        results = cv.get('results', [])
    except Exception:
        results = []

    # Drop results for tasks that are no longer certified (keeps the file honest).
    results = [r for r in results if r.get('task') in cert_set]
    have = set(r.get('task') for r in results)
    missing = [t for t in cert_tasks if t not in have]

    added = 0
    for t in missing:
        signal.signal(signal.SIGALRM, _to); signal.alarm(240)
        try:
            for o in check(t):
                results.append(o); added += 1
        except _TO:
            results.append(dict(task=t, OK=None, err='timeout'))
        except Exception as e:
            results.append(dict(task=t, OK=None, err=str(e)[:120]))
        finally:
            signal.alarm(0)

    tasks_present = sorted(set(r.get('task') for r in results))
    npass = sum(1 for r in results if r.get('OK') is True)
    nfail = sum(1 for r in results if r.get('OK') is False)
    nerr = sum(1 for r in results if r.get('OK') is None)
    summary = dict(total=len(tasks_present), passed=npass, failed=nfail, errored=nerr)
    json.dump(dict(summary=summary, results=results), open(XF, 'w'), indent=0)
    print('XSYNC', json.dumps(dict(added=added, **summary)), flush=True)


if __name__ == '__main__':
    main()
