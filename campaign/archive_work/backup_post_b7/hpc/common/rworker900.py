
"""rworker.py: decide whether the residual R = (sum of removed products of a known scheme) has rank <= mnew over F_p,
by exact SAT (gfplns_span.solve with no support bound), with a per-job wall timeout.  Detached queue worker:
  python rworker.py <run_dir> <worker_id>;  jobs in <run_dir>/queue/*.json  {name, scheme, p, removed, mnew, timeout}
Results appended to <run_dir>/log.jsonl (status SAT/UNSAT/TIMEOUT/ERROR).  SAT models are re-verified from the definition."""
import sys, os, json, time, glob, threading
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfplns_span as G
from pysat.solvers import Solver
run_dir, wid = sys.argv[1], sys.argv[2]
SCH = json.load(open(os.path.join(run_dir, '..', '..', 'schemes_exact.json')))
def modp(pr, p):
    out = []
    for q in pr:
        row = []
        for x in q:
            f = Fraction(x); assert f.denominator % p != 0
            row.append((f.numerator * pow(f.denominator, -1, p)) % p)
        out.append(tuple(row))
    return out
class TimedSolver:
    timeout = 600; last = None; conf = 3e6
    def __init__(self, name, bootstrap_with): self.s = Solver(name='glucose4', bootstrap_with=bootstrap_with)
    def __enter__(self): return self
    def __exit__(self, *a): self.s.delete()
    def solve(self):
        t = threading.Timer(TimedSolver.timeout, lambda: self.s.interrupt()); t.start()
        self.s.conf_budget(int(TimedSolver.conf)); r = self.s.solve_limited(expect_interrupt=True); t.cancel()
        TimedSolver.last = 'TIMEOUT' if r is None else ('SAT' if r else 'UNSAT'); return bool(r)
    def get_model(self): return self.s.get_model()
G.Solver = TimedSolver
def verify_modp(full, p):
    for i in range(9):
        for j in range(9):
            for k in range(9):
                ar, ac, br, bc, wc, wr = i // 3, i % 3, j // 3, j % 3, k // 3, k % 3
                if sum(t[i] * t[9 + j] * t[18 + k] for t in full) % p != int(ac == br and bc == wc and wr == ar): return False
    return True
while True:
    jobs = sorted(glob.glob(os.path.join(run_dir, 'queue', '*.json')))
    if not jobs:
        if os.path.exists(os.path.join(run_dir, 'DONE')): break
        time.sleep(5); continue
    j = jobs[0]; mine = j + '.running.' + wid
    try: os.rename(j, mine)
    except OSError: continue
    job = json.load(open(mine)); t0 = time.time(); rec = dict(job)
    try:
        pr = SCH[job['scheme']]; S = set(job['removed']); p = job['p']
        kept = [q for i, q in enumerate(modp(pr, p)) if i not in S]
        TimedSolver.timeout = job['timeout']; TimedSolver.conf = job.get('conf', 3e6); TimedSolver.last = None
        sol = G.solve(p, kept, job['mnew'], 27 * job['mnew'], None, 'cadical153')
        status = TimedSolver.last or ('SAT' if sol else 'UNSAT')
        rec.update(status=status, sec=round(time.time() - t0, 2), wid=wid)
        if status == 'SAT':
            full = kept + [tuple(s) for s in sol]
            rec['verified_modp'] = verify_modp(full, p); rec['rank'] = len(full); rec['scheme_modp'] = [list(t) for t in full]
    except Exception as e:
        rec.update(status='ERROR', err=str(e)[:200], sec=round(time.time() - t0, 2), wid=wid)
    with open(os.path.join(run_dir, 'log.jsonl'), 'a') as f: f.write(json.dumps(rec) + '\n')
    os.remove(mine)
