"""t3psworker.py -- persistent pattern-solver worker: reads one JSON request per stdin line
({"positions": [[t, c], ...], "max_sign_patterns": n}) and writes one JSON reply per stdout line (schemes as strings).
Started by t3lib.PSWorker through anonymous pipes (named pipes are refused in detached sandbox processes)."""
import json
import os
import sys
import time

for _k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[_k] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
PH10 = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'phase10_search')
sys.path.insert(0, PH10)
OUT = sys.stdout
sys.stdout = sys.stderr      # any print of the imported modules goes to stderr, not into the reply channel
c0 = time.process_time()
import pattern_solver as PS  # noqa: E402

OUT.write(json.dumps(dict(ready=True, cpu=time.process_time() - c0)) + '\n')
OUT.flush()
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    c1 = time.process_time()
    try:
        d = json.loads(line)
        r = PS.solve_pattern([tuple(p) for p in d['positions']], max_sign_patterns=d.get('max_sign_patterns', 1024))
        if r.get('schemes'):
            r['schemes'] = [[[str(v) for v in row] for row in x] for x in r['schemes']]
    except Exception as exc:  # noqa: BLE001
        r = dict(status='error', err=repr(exc)[:300])
    r['cpu'] = time.process_time() - c1
    OUT.write(json.dumps(r, default=str) + '\n')
    OUT.flush()
