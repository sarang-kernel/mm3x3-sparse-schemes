"""q19.py -- Phase 19 driver: excursion closure mod p by rounds (PREREG_phase19.md).

  python q19.py q1 A|B            the registered questions; lane A: R (p = 3), Q2 (R, unbounded depth at small caps), the 62 classes
                                  (rung-major), R (p = 5); lane B: Smirnov, Lane A, C235e, Class D.  Resumable: final rows are kept.
  python q19.py zcheck            after lane A: the integer-side check on R's largest closed f = 2 rung (charged to controls)
  python q19.py pilot NAME START.txt OUTDIR P CAP24 F W     an unscored instance (writes OUTDIR, refuses an existing one)

An instance (start image T, prime p, rung (f, c24), c23 none): round 0 is `exc19 close - T` (T's flip component); round r >= 1 expands
the states added in round r-1 on W shards (`exc19 expand`), merges the distinct returned states not in H, closes them by flips
(`exc19 close H new`) and adds the closure to H.  CLOSED when a round adds nothing.  A sub-run status LEAD / RANKDROP / TRUNCATED ends
the instance with that status, a non-zero exit with ERROR; the driver kills the sub-runs and ends it with BUDGET when the CPU of the
start's pool would exceed its allowance.  Rungs are partially ordered ((f, c) <= (f', c') when f <= f' and c <= c'); after a rung that
is not CLOSED, the rungs that dominate it are not run (SKIPPED_DOMINATED).  Inheritance (within a lane): a start whose image lies in
the flip component (round 0) of an earlier start of the lane with the same p has that start's results at every rung (INHERITED when
CLOSED, otherwise SAME_AS_PARENT or NOT_RUN_PARENT, no statement); otherwise a rung inherits from a CLOSED instance of the same p and
rung whose H contains the image.  Re-expansion control after the first CLOSED instance of every start and after every CLOSED instance
with |H| <= 50,000 and CPU <= 1 h: expand with every state of H as a root must return no new state and close(H, H) must add nothing;
a failure writes results/HALT.  A lead writes results/LEAD_<instance>.json.  While a LEAD_ file, results/HALT or results/STOP exists, no
round starts (both lanes); an interrupted instance is rerun in a new folder when the lane is started again.
Rows: results/q19_q1_<lane>.jsonl; CPU: results/cpu19_<lane>.json.  Limits are the constants below; DRY19=1 (tests only) lets the
environment change some of them.
"""
import os, sys, json, time, hashlib, subprocess, resource, fcntl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib18 as L

DRY = os.environ.get('DRY19') == '1'
T15 = '/data/ruchita-v2/runs/P15_lib_20261122'
ST = T15 + '/campaign/phase10_search/states'
D18 = '/data/ruchita-v2/runs/P18_reduction_20261127'
CLASSES62 = T15 + '/campaign/phase10_search/s138_62_classes.json'
Q18ROWS = os.environ.get('Q18ROWS19', D18 + '/results/q18_q1.jsonl') if DRY else D18 + '/results/q18_q1.jsonl'
NAMED = dict(R=ST + '/R.txt', Smirnov=ST + '/Smirnov.txt', LaneA=ST + '/LaneA.txt', C235e=ST + '/C235e.txt', ClassD=ST + '/ClassD.txt')
LANE_B = ('Smirnov', 'LaneA', 'C235e', 'ClassD')
RUNGS = [(1, 146), (2, 146), (1, 150), (2, 150), (1, 154), (2, 154), (1, 158), (2, 158),      # f <= 2 first
         (3, 146), (3, 150), (3, 154), (3, 158), (4, 150), (4, 154)]                           # then f = 3, then f = 4
P5_RUNGS = (1, 2, 3)                       # rung numbers (1-based) run at p = 5
Q2_RUNGS = [(8, 140), (8, 142)]            # Q2: R at p = 3, sizing probe (per-level and distinct rank-24 counts; saturation flag)
ALLOW_H = dict(R=100.0, Smirnov=60.0, LaneA=15.0, C235e=15.0, ClassD=15.0, c62=15.0, R_p5=25.0, Q2=10.0, controls_A=15.0, controls_B=10.0)
INSTANCE_SHARE = 0.5                       # an instance may use at most this share of what remains in its pool
CAP_H = float(os.environ.get('CAP19_H', '300')) if DRY else 300.0
W = int(os.environ.get('W19', '10')) if DRY else 10
LEAD = int(os.environ.get('LEAD19', '137')) if DRY else 137
MAX24 = 4000000                            # rank-24 states held per root (exc19 expand)
MAXH = 3000000                             # states of H (exc19 close); beyond it TRUNCATED
MAXPROC = 96                               # our compute processes on the node, all phases
REEXP_H, REEXP_CPU = 50000, 3600.0
MEM_BYTES = 10 * 2 ** 30
POLL_S = 10
RES = os.environ.get('RES19', HERE + '/results') if DRY else HERE + '/results'
WORK = os.environ.get('WORK19', HERE + '/work') if DRY else HERE + '/work'
SB = 621
TICK = os.sysconf('SC_CLK_TCK')
INPUTS = HERE + '/inputs'
FINAL = {'CLOSED', 'INHERITED', 'SAME_AS_PARENT', 'NOT_RUN_PARENT', 'SKIPPED_DOMINATED', 'LEAD', 'RANKDROP', 'TRUNCATED', 'BUDGET',
         'ERROR', 'NO_STATEMENT', 'RANKDROP_START', 'IMAGE_BELOW_138', 'PREMISE_DISAGREES', 'INPUT_MISMATCH', 'INFO', 'CONTROL_FAILED'}


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def log(msg):
    with open(RES + '/q19.log', 'a') as f:
        f.write(f"{now()} {msg}\n")


def binpath(p):
    return os.path.join(HERE, 'bin', f'exc19_{p}')


def states(fn):
    b = open(fn, 'rb').read()
    if len(b) % SB:
        raise ValueError(f'{fn}: size {len(b)} not a multiple of {SB}')
    return [b[i:i + SB] for i in range(0, len(b), SB)]


def list_digest(keys):
    return hashlib.sha256(b''.join(sorted(keys))).hexdigest()


def _limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEM_BYTES, MEM_BYTES))


def blocked():
    names = os.listdir(RES)
    if any(n.startswith('LEAD_') for n in names):
        return 'LEAD_FILE'
    if 'HALT' in names:
        return 'HALT'
    if 'STOP' in names:
        return 'STOP'
    return None


def proc_cpu(pid):
    try:
        with open(f'/proc/{pid}/stat') as f:
            x = f.read().rsplit(')', 1)[1].split()
        return (int(x[11]) + int(x[12])) / TICK
    except (OSError, IndexError, ValueError):
        return 0.0


class Meter:
    """CPU of this driver process: reaped children (RUSAGE_CHILDREN) + running children (/proc) + the driver itself."""
    def __init__(self):
        self.running = []

    def total(self):
        c = resource.getrusage(resource.RUSAGE_CHILDREN)
        s = resource.getrusage(resource.RUSAGE_SELF)
        return c.ru_utime + c.ru_stime + s.ru_utime + s.ru_stime + sum(proc_cpu(p.pid) for p in self.running if p.poll() is None)


METER = Meter()


def run_all(cmds, limit_cpu, env=None):
    """run the commands at once; 'OK', 'BUDGET' (all killed when METER.total() exceeds limit_cpu) or 'ERROR' (a non-zero exit)."""
    e = dict(os.environ)
    if env:
        e.update(env)
    procs = []
    for cmd, logf in cmds:
        lf = open(logf, 'w')
        procs.append(subprocess.Popen(['nice', '-n', '19'] + cmd, stdout=lf, stderr=subprocess.STDOUT, preexec_fn=_limits, env=e))
        lf.close()
    METER.running = procs
    verdict = 'OK'
    while any(p.poll() is None for p in procs):
        if METER.total() > limit_cpu:
            for p in procs:
                if p.poll() is None:
                    p.kill()
            verdict = 'BUDGET'
        time.sleep(POLL_S)
    for p in procs:
        p.wait()
    METER.running = []
    if verdict == 'OK' and any(p.returncode != 0 for p in procs):
        verdict = 'ERROR'
    return verdict


def summary(d):
    with open(os.path.join(d, 'summary.json')) as f:
        return json.load(f)


def instance(name, start, out, p, cap24, F, nshard, limit_cpu, env=None):
    """one instance; returns the result dict (also written to out/result.json)."""
    os.makedirs(out, exist_ok=False)
    rounds = []
    t0 = time.time()
    c0 = METER.total()
    d0 = os.path.join(out, 'r0')
    os.makedirs(d0)
    status, saved = None, []
    v = run_all([([binpath(p), 'close', '-', start, d0, '0', str(MAXH), str(LEAD)], os.path.join(d0, 'log.txt'))], limit_cpu)
    s0 = summary(d0) if v == 'OK' else None
    if v != 'OK':
        status = v
    H = os.path.join(out, 'H.bin')
    hset, comp0 = set(), set()
    r = 0
    hist = {}
    if s0:
        os.replace(os.path.join(d0, 'add.bin'), H)
        add = states(H)
        hset.update(add)
        comp0 = set(add)
        fr = os.path.join(out, 'FR0.bin')
        with open(fr, 'wb') as f:
            f.write(b''.join(add))
        hist = {int(k): x for k, x in s0['hist'].items()}
        rounds.append(dict(round=0, status=s0['status'], added=s0['added'], h=len(hset), min_support_added=s0['min_support_added']))
        if s0['status'] != 'CLOSED':
            status = s0['status']
            saved += [os.path.join(d0, fn) for fn in ('lead.txt', 'rankdrop.txt') if os.path.exists(os.path.join(d0, fn))]
    while status is None:
        b = blocked()
        if b:
            status = b
            break
        r += 1
        dr = os.path.join(out, f'r{r}')
        os.makedirs(dr)
        cmds = []
        for s in range(nshard):
            de = os.path.join(dr, f'e{s}')
            os.makedirs(de)
            cmds.append(([binpath(p), 'expand', H, fr, str(s), str(nshard), de, '0', str(cap24), str(F), str(LEAD), str(MAX24)],
                         os.path.join(de, 'log.txt')))
        v = run_all(cmds, limit_cpu, env)
        if v != 'OK':
            status = v
            break
        ex = [summary(os.path.join(dr, f'e{s}')) for s in range(nshard)]
        new, seen = [], set()
        for s in range(nshard):
            for x in states(os.path.join(dr, f'e{s}', 'new.bin')):
                if x not in seen and x not in hset:
                    seen.add(x)
                    new.append(x)
        act = [e for e in ex if e['roots_active']]
        row = dict(round=r, roots=sum(e['roots'] for e in ex), roots_active=sum(e['roots_active'] for e in ex),
                   active_support=[min([e['active_support_min'] for e in act], default=-1), max([e['active_support_max'] for e in act], default=-1)],
                   plus=sum(e['plus'] for e in ex), plus_overcap=sum(e['plus_overcap'] for e in ex),
                   flips24=sum(e['flips24'] for e in ex), flips24_overcap=sum(e['flips24_overcap'] for e in ex),
                   x24_levels=[sum(e['levels'][d] for e in ex) for d in range(F + 1)], max_x24_per_root=max(e['max_x24_per_root'] for e in ex),
                   roots_unsaturated=sum(e['roots_unsaturated'] for e in ex), returns=sum(e['returns'] for e in ex),
                   max_level=max([d for d in range(F + 1) if any(e['levels'][d] for e in ex)], default=-1),
                   returns_in_h=sum(e['returns_in_h'] for e in ex), new=len(new), shard_status=sorted({e['status'] for e in ex}))
        if any(e['x24_distinct'] >= 0 for e in ex):
            row['x24_distinct_per_shard'] = [e['x24_distinct'] for e in ex]
            row['x24_distinct_capped'] = any(e['x24_distinct_capped'] for e in ex)
        bad = [e['status'] for e in ex if e['status'] != 'CLOSED']
        if bad:
            status = 'RANKDROP' if 'RANKDROP' in bad else 'LEAD' if 'LEAD' in bad else sorted(bad)[0]
            for s in range(nshard):
                saved += [os.path.join(dr, f'e{s}', fn) for fn in ('lead.txt', 'rankdrop.txt') if os.path.exists(os.path.join(dr, f'e{s}', fn))]
            rounds.append(row)
            break
        if not new:
            row.update(added=0, h=len(hset))
            rounds.append(row)
            status = 'CLOSED'
            break
        if len(hset) + len(new) > MAXH:
            row.update(note='H plus new states exceed MAXH')
            rounds.append(row)
            status = 'TRUNCATED'
            break
        nb = os.path.join(dr, 'new.bin')
        with open(nb, 'wb') as f:
            f.write(b''.join(new))
        dc = os.path.join(dr, 'c')
        os.makedirs(dc)
        v = run_all([([binpath(p), 'close', H, nb, dc, '0', str(MAXH), str(LEAD)], os.path.join(dc, 'log.txt'))], limit_cpu)
        if v != 'OK':
            status = v
            rounds.append(row)
            break
        sc = summary(dc)
        add = states(os.path.join(dc, 'add.bin'))
        row.update(added=sc['added'], h=len(hset) + len(add), close_status=sc['status'], min_support_added=sc['min_support_added'])
        rounds.append(row)
        if sc['status'] != 'CLOSED':
            status = sc['status']
            saved += [os.path.join(dc, fn) for fn in ('lead.txt', 'rankdrop.txt') if os.path.exists(os.path.join(dc, fn))]
            break
        if len(hset) + len(add) > MAXH:
            status = 'TRUNCATED'
            break
        for k, x in sc['hist'].items():
            hist[int(k)] = hist.get(int(k), 0) + x
        with open(H, 'ab') as f:
            f.write(b''.join(add))
        hset.update(add)
        fr = os.path.join(dr, 'add.bin')
        os.replace(os.path.join(dc, 'add.bin'), fr)
    with open(os.path.join(out, 'rounds.jsonl'), 'w') as f:
        for row in rounds:
            f.write(json.dumps(row) + '\n')
    sat = None
    if status == 'CLOSED' and r >= 1:
        sat = all(x.get('roots_unsaturated', 1) == 0 for x in rounds[1:])
    res = dict(name=name, start_file=start, p=p, f=F, c24=cap24, c23=None, shards=nshard, status=status, rounds=r, h=len(hset),
               min_support=min(hist) if status == 'CLOSED' and hist else None, hist={str(k): hist[k] for k in sorted(hist)},
               h_sha256=list_digest(hset) if hset else None, component_size=len(comp0), saturated=sat, saved=saved,
               round_rows=rounds, cpu_s=round(METER.total() - c0, 1), wall_s=round(time.time() - t0, 1))
    with open(os.path.join(out, 'result.json'), 'w') as f:
        json.dump(res, f)
    return res, comp0, hset


def reexpand(inst_dir, p, cap24, F, limit_cpu):
    """re-expansion control: (ok, details)."""
    H = os.path.join(inst_dir, 'H.bin')
    d = os.path.join(inst_dir, 'reexp')
    os.makedirs(d)
    cmds = []
    for s in range(W):
        de = os.path.join(d, f'e{s}')
        os.makedirs(de)
        cmds.append(([binpath(p), 'expand', H, H, str(s), str(W), de, '0', str(cap24), str(F), str(LEAD), str(MAX24)], os.path.join(de, 'log.txt')))
    v = run_all(cmds, limit_cpu)
    if v != 'OK':
        return None, dict(verdict=v)
    ex = [summary(os.path.join(d, f'e{s}')) for s in range(W)]
    dc = os.path.join(d, 'c')
    os.makedirs(dc)
    v2 = run_all([([binpath(p), 'close', H, H, dc, '0', str(MAXH), str(LEAD)], os.path.join(dc, 'log.txt'))], limit_cpu)
    if v2 != 'OK':
        return None, dict(verdict=v2)
    sc = summary(dc)
    nh = len(states(H))
    det = dict(roots=sum(e['roots'] for e in ex), new=sum(e['new'] for e in ex), status=sorted({e['status'] for e in ex}),
               close_added=sc['added'], close_status=sc['status'], h=nh)
    ok = det['roots'] == nh and det['new'] == 0 and det['status'] == ['CLOSED'] and sc['added'] == 0 and sc['status'] == 'CLOSED'
    return ok, det


def premise(s, p):
    if len(s) != 23 or not L.is_scheme_exact(s):
        return False, 'not_an_exact_rank23_scheme', None
    ok, why, img = L.image_mod_p(s, p)
    if not ok:
        return False, why, None
    if not L.valid_m(img, p):
        return False, 'image_not_a_scheme', None
    if L.reducible(img, p):
        return False, 'image_reducible', img
    return True, 'ok', img


def c62_starts():
    """(list of (name, ok, why, image), SHA-256 of the rows file as parsed): the 62 classes whose p = 3 premise holds in Phase 18's
    Q1 rows, with their p = 3 images (recomputed here); the list is None if the file is missing or does not cover all 62 classes."""
    try:
        raw = open(Q18ROWS, 'rb').read()
    except OSError:
        return None, None
    digest = hashlib.sha256(raw).hexdigest()
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    d = json.load(open(CLASSES62))
    have = {r['start'] for r in rows}
    if any('c62_' + n not in have for n in d['schemes']):
        return None, digest
    if any('3' not in r.get('premises', {}) for r in rows if r['start'].startswith('c62_')):
        raise ValueError("a 62-class row of Phase 18 has no p = 3 premise")
    ok3 = sorted({r['start'] for r in rows if r['start'].startswith('c62_') and r['premises']['3'] == 'ok'})
    out = []
    for name in ok3:
        s = L.read_hill(d['schemes'][name[4:]]['scheme'])
        ok, why, img = premise(s, 3)
        out.append((name, ok, why, img))
    return out, digest


class Lane:
    def __init__(self, lane):
        self.lane = lane
        self.rows_f = f'{RES}/q19_q1_{lane}.jsonl'
        self.cpu_f = f'{RES}/cpu19_{lane}.json'
        self.done = {}
        if os.path.exists(self.rows_f):
            for l in open(self.rows_f):
                x = json.loads(l)
                if x.get('status') in FINAL and 'key' in x:
                    self.done[x['key']] = x
        self.base, self.pools = 0.0, {}
        if os.path.exists(self.cpu_f):
            c = json.load(open(self.cpu_f))
            self.base, self.pools = c['total_s'], c['pools']
        self.closed = []      # (p, rid, H set, instance, min support)
        self.comps = []       # (p, flip component set, start tag)
        self.results = {}     # (start tag, p, rid) -> row

    def total(self):
        return self.base + METER.total()

    def record_cpu(self):
        json.dump(dict(updated=now(), total_s=round(self.total(), 1), pools=self.pools), open(self.cpu_f, 'w'))

    def other_total(self):
        o = 'B' if self.lane == 'A' else 'A'
        try:
            return json.load(open(f'{RES}/cpu19_{o}.json'))['total_s']
        except (OSError, ValueError, KeyError):
            return 0.0

    def write(self, row):
        row['written'] = now()
        with open(self.rows_f, 'a') as f:
            f.write(json.dumps(row) + '\n')
        if row.get('status') in FINAL and 'key' in row:
            self.done[row['key']] = row

    def limit(self, pool):
        left_pool = ALLOW_H[pool] * 3600 - self.pools.get(pool, 0.0)
        left_phase = CAP_H * 3600 - self.total() - self.other_total()
        return min(left_pool, left_phase)

    def charge(self, pool, c0):
        self.pools[pool] = self.pools.get(pool, 0.0) + (METER.total() - c0)
        self.record_cpu()

    def ladder(self, tag, pool, p, img, rungs, question='Q1', env=None, failed=None):
        """rungs: list of (rung id, f, c24); failed: the start's failed rungs (kept by the caller when a ladder is run in parts).
        Returns 'DONE' or a blocking status."""
        key0 = L.canon(img, p)
        parent = next((c[2] for c in self.comps if c[0] == p and key0 in c[1] and c[2] != tag), None)
        if failed is None:
            failed = []
        for rid, F, c24 in rungs:
            key = f'{question}:{tag}:p{p}:{rid}'
            inst = f'{self.lane}_{question}_{tag}_p{p}_L{rid}'
            row = dict(key=key, question=question, instance=inst, start=tag, p=p, rung=rid, f=F, c24=c24, started=now())
            if key in self.done:
                prev = self.done[key]
                self.results[(tag, p, rid)] = prev
                if prev['status'] not in ('CLOSED', 'INHERITED'):
                    failed.append((F, c24))
                if prev['status'] == 'CLOSED' and os.path.exists(f"{prev.get('work')}/H.bin"):
                    H = set(states(f"{prev['work']}/H.bin"))
                    self.closed.append((p, rid, H, prev['instance'], prev['min_support'], prev.get('flag')))
                if prev.get('component_file') and not any(c[2] == tag and c[0] == p for c in self.comps):
                    self.comps.append((p, set(states(prev['component_file'])), tag))
                continue
            b = blocked()
            if b:
                log(f'{self.lane}: blocked ({b}) before {inst}')
                return b
            if any(F >= f0 and c24 >= c0_ for f0, c0_ in failed):
                row.update(status='SKIPPED_DOMINATED', dominates=[x for x in failed if F >= x[0] and c24 >= x[1]])
                self.write(row)
                self.results[(tag, p, rid)] = row
                continue
            if parent is not None:
                pr = self.results.get((parent, p, rid))
                if pr is None:
                    row.update(status='NOT_RUN_PARENT', parent_start=parent)
                elif pr['status'] in ('CLOSED', 'INHERITED'):
                    row.update(status='INHERITED', parent=pr.get('instance'), parent_start=parent, rule='flip component', min_support=pr.get('min_support'))
                    if pr.get('flag'):
                        row['flag'] = pr['flag']                         # inherited rows of a flagged parent support no statement either
                else:
                    row.update(status='SAME_AS_PARENT', parent=pr.get('instance'), parent_start=parent, parent_status=pr['status'])
                self.write(row)
                self.results[(tag, p, rid)] = row
                if row['status'] != 'INHERITED':
                    failed.append((F, c24))
                continue
            par = [c for c in self.closed if c[0] == p and c[1] == rid and key0 in c[2]]
            if par:
                row.update(status='INHERITED', parent=par[0][3], rule='home set', min_support=par[0][4])
                if par[0][5]:
                    row['flag'] = par[0][5]
                self.write(row)
                self.results[(tag, p, rid)] = row
                continue
            lim = self.limit(pool)
            if lim > 0:
                lim = min(INSTANCE_SHARE * (ALLOW_H[pool] * 3600 - self.pools.get(pool, 0.0)), CAP_H * 3600 - self.total() - self.other_total())
            if lim <= 0:
                row.update(status='BUDGET', note='no allowance left')
                self.write(row)
                self.results[(tag, p, rid)] = row
                failed.append((F, c24))
                continue
            k = 0
            while os.path.exists(f'{WORK}/{inst}' + (f'_rerun{k}' if k else '')):
                k += 1
            wd = f'{WORK}/{inst}' + (f'_rerun{k}' if k else '')
            os.makedirs(WORK, exist_ok=True)
            start = wd + '_start.txt'
            L.write_modp(start, img)
            c0 = METER.total()
            log(f'{self.lane}: {inst} started ({wd})')
            res, comp0, hset = instance(inst, start, wd, p, c24, F, W, METER.total() + lim, env)
            self.charge(pool, c0)
            row.update(res)
            row['instance'] = inst
            row['work'] = wd
            row['ended'] = now()
            if comp0 and not any(c[2] == tag and c[0] == p for c in self.comps):
                cf = wd + '/FR0.bin'
                row['component_file'] = cf
                self.comps.append((p, comp0, tag))
            if res['status'] == 'CLOSED':
                first = not any(c[3].startswith(f'{self.lane}_{question}_{tag}_p{p}_') for c in self.closed)
                if first or (res['h'] <= REEXP_H and res['cpu_s'] <= REEXP_CPU):
                    cp = f'controls_{self.lane}' if f'controls_{self.lane}' in ALLOW_H else 'controls_A'
                    lc = self.limit(cp)
                    c1 = METER.total()
                    if lc > 0:
                        ok, det = reexpand(wd, p, c24, F, METER.total() + lc)
                    else:
                        ok, det = None, dict(verdict='no controls allowance')
                    self.charge(cp, c1)
                    row['reexpansion'] = dict(ok=ok, **det)
                    if ok is None:
                        row['flag'] = 'CONTROL_NOT_RUN'                  # no paper statement for this row
                    if ok is False:
                        row['status'] = 'CONTROL_FAILED'                 # no statement, not a source of inheritance
                        open(f'{RES}/HALT', 'w').write(f're-expansion failed for {inst}\n')
                if row['status'] == 'CLOSED':
                    self.closed.append((p, rid, hset, inst, res['min_support'], row.get('flag')))
            if res['status'] in ('STOP', 'HALT', 'LEAD_FILE'):
                row['note'] = 'interrupted; rerun when the lane is started again'
                self.write(row)
                return res['status']
            self.write(row)
            self.results[(tag, p, rid)] = row
            log(f"{self.lane}: {inst} {res['status']} h {res['h']} min {res['min_support']} cpu {res['cpu_s']}")
            if res['status'] in ('LEAD', 'RANKDROP'):
                json.dump(row, open(f'{RES}/LEAD_{inst}.json', 'w'))
                return res['status']
            if row['status'] == 'CONTROL_FAILED':
                return 'HALT'
            if res['status'] != 'CLOSED':
                failed.append((F, c24))
        return 'DONE'


def _named(self, tag, pool, p, rungs, question='Q1', env=None):
    """a named start: premise, pinned-image comparison and support test, then its ladder.  A final start row is respected on a
    restart: RANKDROP_START (the lead is recorded) and NO_STATEMENT / IMAGE_BELOW_138 are skipped, INPUT_MISMATCH halts again."""
    key = f'{question}:{tag}:p{p}:start'
    bad, img = named_image(tag, p)
    if bad:
        if key not in self.done:
            self.write(dict(key=key, question=question, start=tag, p=p, status=bad[0], detail=str(bad[1])))
            if bad[0] == 'RANKDROP_START':
                json.dump(dict(start=tag, p=p, premise='image_reducible'), open(f'{RES}/LEAD_{self.lane}_{question}_{tag}_p{p}_start.json', 'w'))
                return 'LEAD'
        if bad[0] == 'INPUT_MISMATCH':
            open(f'{RES}/HALT', 'w').write(f'pinned image of {tag} (p = {p}) disagrees with its integer start\n')
            log(f'{self.lane}: HALT: pinned image of {tag} (p = {p}) disagrees with its integer start')
            return 'HALT'
        return 'DONE'
    return self.ladder(tag, pool, p, img, rungs, question=question, env=env)


Lane.named = _named


def named_image(name, p):
    """(status_or_None, image): premise of the pinned integer start and agreement with the pinned image file."""
    s = L.read_txt(NAMED[name])
    ok, why, img = premise(s, p)
    if not ok:
        return ('RANKDROP_START' if why == 'image_reducible' else 'NO_STATEMENT', why), img
    f = f'{INPUTS}/{name}_p{p}.txt'
    pinned = [tuple(tuple(int(x) % p for x in fct) for fct in pr) for pr in L.read_txt(f)]
    if L.canon(pinned, p) != L.canon(img, p):
        return ('INPUT_MISMATCH', f), img
    if L.support_m(img) <= LEAD:
        return ('IMAGE_BELOW_138', L.support_m(img)), img
    return None, img


COMPUTE = ('xcore', '/fbp', 'bfsdy', 'exc19_', 'z19.py', 't19.py', 'cadical', 'kissat', 'flipbfs', 'flipgf')


def our_processes():
    """(count, counts by program) of our compute processes: command lines naming our run tree or environment and one of the search
    or solver programs (COMPUTE), and Phase 18's q18.py pool workers while running; drivers that only wait (r14c.py run, q19.py, a
    sleeping q18.py) and shells are not counted."""
    out = subprocess.run(['ps', '-u', str(os.getuid()), '-o', 'stat=,args='], capture_output=True, text=True).stdout.splitlines()
    pat = ('/data/ruchita-v2/runs/', '/ephemeral/sarang/')
    sel = []
    for line in out:
        x = line.strip().split(None, 1)
        if len(x) < 2:
            continue
        stat, a = x
        if a.startswith(('bash', '/bin/bash', 'sh ', 'nohup', 'ps ', 'grep', 'timeout')) or not any(y in a for y in pat):
            continue
        if any(c in a for c in COMPUTE) or ('q18.py' in a and stat.startswith('R')):      # Phase 18 pool workers when running
            sel.append(a)
    by = {}
    for a in sel:
        k = os.path.basename(a.split()[0]) + (' ' + os.path.basename(a.split()[1]) if len(a.split()) > 1 and a.split()[1].endswith('.py') else '')
        by[k] = by.get(k, 0) + 1
    return len(sel), by


def q1(lane):
    os.makedirs(RES, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    lk = open(f'{RES}/q19_{lane}.lock', 'w')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('another q19 command of this lane is running')
        sys.exit(1)
    n, counted = our_processes()
    if not DRY and n + 2 * W > MAXPROC:
        print(f'{n} of our processes are running; the two lanes ({2 * W}) would exceed {MAXPROC}')
        sys.exit(1)
    b = blocked()
    if b:
        print(f'blocked: {b}')
        sys.exit(1)
    ln = Lane(lane)
    log(f'{lane}: q1 started, W={W}, our processes {n} {json.dumps(counted)}, rows kept {len(ln.done)}')
    allr = [(i + 1, F, c) for i, (F, c) in enumerate(RUNGS)]
    if lane == 'A':
        plan = [('R', 'R', 3, allr)]
    else:
        plan = [(nm, nm, 3, allr) for nm in LANE_B]
    for tag, pool, p, rungs in plan:
        out = ln.named(tag, pool, p, rungs)
        log(f'{lane}: {tag} ladder: {out}')
        if out != 'DONE':
            return
    if lane == 'A':
        q2r = [(100 + i, F, c) for i, (F, c) in enumerate(Q2_RUNGS)]
        if ln.done.get('Q1:R:p3:start', {}).get('status') != 'RANKDROP_START':
            out = ln.named('R', 'Q2', 3, q2r, question='Q2', env={'X24DISTINCT': '1'})
            if out != 'DONE':
                return
        try:
            c62, q18sha = c62_starts()
        except ValueError as e:
            if 'Q1:c62:inputs' not in ln.done:
                ln.write(dict(key='Q1:c62:inputs', question='Q1', status='PREMISE_DISAGREES', note=str(e)))
            open(f'{RES}/HALT', 'w').write(str(e) + '\n')
            return
        prev = ln.done.get('Q1:c62:count')
        if prev and c62 is not None and prev.get('q18_rows_sha256') != q18sha:
            open(f'{RES}/HALT', 'w').write("Phase 18's Q1 rows changed since the 62-class count was recorded\n")
            log(f'{lane}: HALT: Phase 18 rows digest changed')
            return
        if c62 is None:
            ln.write(dict(key='Q1:c62:inputs', question='Q1', status='C62_INPUT_INCOMPLETE', q18_rows_sha256=q18sha,
                          note="Phase 18's Q1 rows do not cover the 62 classes; not final, retried when the lane is started again"))
            c62 = []
        elif 'Q1:c62:count' not in ln.done:
            ln.write(dict(key='Q1:c62:count', question='Q1', status='INFO', classes_p3_ok=len(c62), q18_rows_sha256=q18sha))
            if not c62:
                open(f'{RES}/HALT', 'w').write("no 62-class start passes the p = 3 premise in Phase 18's rows\n")
                return
        runnable = []
        for name, ok, why, img in c62:
            key = f'Q1:{name}:p3:start'
            if not ok:
                if key not in ln.done:
                    ln.write(dict(key=key, question='Q1', start=name, p=3, status='PREMISE_DISAGREES', premise=why))
                open(f'{RES}/HALT', 'w').write(f"premise of {name} at p = 3 disagrees with Phase 18's row\n")
                log(f'{lane}: HALT: premise of {name} at p = 3 disagrees with Phase 18')
                return
            if L.support_m(img) <= LEAD:
                if key not in ln.done:
                    ln.write(dict(key=key, question='Q1', start=name, p=3, status='IMAGE_BELOW_138', image_support=L.support_m(img)))
                continue
            runnable.append((name, img))
        failed = {name: [] for name, _ in runnable}
        for rg in allr:                                # rung-major: every class at one rung before the next
            for name, img in runnable:
                out = ln.ladder(name, 'c62', 3, img, [rg], failed=failed[name])
                if out != 'DONE':
                    return
        out = ln.named('R', 'R_p5', 5, [allr[i - 1] for i in P5_RUNGS])
        if out != 'DONE':
            return
    ln.record_cpu()
    log(f'{lane}: q1 ended')


def zcheck():
    """post-ladder integer-side check: z19.py on the H of R's largest CLOSED, unflagged p = 3 rung with f = 2, metered and charged to
    lane A's controls allowance; writes the row Q1:R:zcheck."""
    lk = open(f'{RES}/q19_A.lock', 'w')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('lane A is running')
        sys.exit(1)
    ln = Lane('A')
    if 'Q1:R:zcheck' in ln.done:
        print('zcheck row exists')
        sys.exit(1)
    cand = [r for r in ln.done.values() if r.get('question') == 'Q1' and r.get('start') == 'R' and r.get('p') == 3 and r.get('f') == 2
            and r.get('status') == 'CLOSED' and not r.get('flag')]
    if not cand:
        print('no closed f = 2 rung of R')
        sys.exit(1)
    r = max(cand, key=lambda x: x['c24'])
    out = f"{WORK}/zcheck_{r['instance']}.json"
    c0 = METER.total()
    lim = ln.limit('controls_A')
    v = run_all([([sys.executable, HERE + '/z19.py', NAMED['R'], r['work'] + '/H.bin', '2', str(r['c24']), '6000', '19', out],
                  f'{WORK}/zcheck.log')], METER.total() + max(lim, 0)) if lim > 0 else 'BUDGET'
    ln.charge('controls_A', c0)
    z = json.load(open(out)) if os.path.exists(out) else {}
    row = dict(key='Q1:R:zcheck', question='Q1', start='R', p=3, instance=r['instance'], f=2, c24=r['c24'],
               status='INFO' if v == 'OK' else 'ERROR', verdict=v, ok=z.get('ok'), cpu_s=round(METER.total() - c0, 1),
               counts={k: z.get(k) for k in ('trials', 'checked_trials', 'checked_steps', 'returned_by_reduction', 'returned_by_flip',
                                             'excluded_trials', 'overcap_trials', 'plus_pm1', 'plus_units6')}, failures=z.get('failures', [])[:20])
    if v != 'OK' or (z.get('ok') is not True and not z.get('failures')):
        row['status'] = 'ERROR'                          # not run, or the minimum counts not reached: no statement, no HALT
        row['reason'] = v if v != 'OK' else 'minimum counts not reached'
    ln.write(row)
    if z.get('failures'):
        open(f'{RES}/HALT', 'w').write('post-ladder integer-side check failed\n')
    print(json.dumps({k: row[k] for k in ('instance', 'c24', 'verdict', 'ok', 'cpu_s', 'counts')}))


def pilot(a):
    name, start, out, p, cap24, F, nshard = a[0], a[1], a[2], int(a[3]), int(a[4]), int(a[5]), int(a[6])
    os.makedirs(RES, exist_ok=True)
    res, _, _ = instance(name, start, out, p, cap24, F, nshard, 1e18)
    print(json.dumps({k: v for k, v in res.items() if k != 'round_rows'}))


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'q1' and sys.argv[2] in ('A', 'B'):
        q1(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == 'zcheck':
        zcheck()
    elif len(sys.argv) == 9 and sys.argv[1] == 'pilot':
        pilot(sys.argv[2:])
    else:
        print(__doc__)
        sys.exit(1)
