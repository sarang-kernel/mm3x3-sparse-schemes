"""q18.py -- Phase 18 driver (27 November 2026).  Run from the phase folder on the node, one command at a time (a lock enforces it):

  python q18.py q1      [W]   Q1: mod-p components of the registered starts (fbp.c), the independent re-run and closure check
  python q18.py dumps   [W]   Q1: dyadic dumps of bfsdy12.c, regression counts, exactness and image check against the mod-3 components
  python q18.py q2      [W]   Q2: closure census of the collection (stage 1, projection gate, stage 2)
  python q18.py q2check [W]   Q2: seeded sample of 20 closed census components re-run with the independent implementation

Every task appends one JSON row to results/<question>.jsonl; a task with a row is not run again (resume).  CPU (children and the driver's
own process time) is summed per question in results/cpu18.json.  No task is submitted when the phase total plus the reserves of
the tasks in flight (Q1 9 h, dumps 26 h, census stage 1 600 s, stage 2 3,600 s, q2check 2 h per task) would exceed CAP_H (Q1 also keeps
its own CPU within Q1_CAP_H).  q2check runs only after Q2 has ended (results/q2_done.json).  A lead (a state other than the start of support <= 137, or a rank drop) writes results/LEAD_<task>.json;
while any LEAD_ file is in results/, no task of any question is submitted (resume after the lead protocol: move the file to results/leads/).
A failed regression, closure check or agreement on Q1, or a failed dump check, writes results/HALT; a STOP file stops submissions.
Limits are the constants below; the environment can change them only in a dry run (DRY18=1)."""
import os, sys, json, time, hashlib, subprocess, resource, random, fcntl, signal, traceback, multiprocessing
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import numpy as np
import lib18 as L

HERE = os.path.dirname(os.path.abspath(__file__))
DRY = os.environ.get('DRY18') == '1'
T15 = '/data/ruchita-v2/runs/P15_lib_20261122'
ST = T15 + '/campaign/phase10_search/states'
SRC = dict(
    R=ST + '/R.txt', Smirnov=ST + '/Smirnov.txt', LaneA=ST + '/LaneA.txt', C235e=ST + '/C235e.txt', ClassD=ST + '/ClassD.txt',
    R_m5=HERE + '/inputs/s138_exact.txt', varA=HERE + '/inputs/s138_variantA_exact.txt', varB=HERE + '/inputs/s138_variantB_exact.txt')
CLASSES62 = T15 + '/campaign/phase10_search/s138_62_classes.json'
HKS = HERE + '/inputs/hks_exp.jsonl'
BIN = {3: HERE + '/bin/fbp3', 5: HERE + '/bin/fbp5', 7: HERE + '/bin/fbp7'}
BFSDY = HERE + '/bin/bfsdy12'
RES = os.environ.get('RES18', HERE + '/results') if DRY else HERE + '/results'
WORK = os.environ.get('WORK18', HERE + '/work') if DRY else HERE + '/work'
CAP_H = float(os.environ.get('CAP18_H', '300')) if DRY else 300.0
Q1_CAP_H = 50.0
LEAD = int(os.environ.get('LEAD18', '137')) if DRY else 137
MEM_BYTES = 10 * 2 ** 30                       # address-space limit of each fbp.c / bfsdy12.c process
Q1_MAXS = 10 ** 7
Q1_LIMIT_S = 6 * 3600                          # CPU seconds per Q1 task (fbp.c)
Q1_FULLCHECK = 2 * 10 ** 5
Q1_SAMPLE = 2000
Q1_RESERVE_H = float(os.environ.get('RESERVE18', '9')) if DRY else 9.0                            # CPU-h reserved per Q1 task in flight: the fbp.c limit (6 h) and the Python checks (at most about 3 h)
DUMP_RESERVE_H = 26.0                          # per dump: the bfsdy12.c limit (24 h) and the Python checks
Q2CHECK_RESERVE_H = 2.0                        # per q2check task: fbp.c (600 s) and the Python checks (components of at most 10^6 states)
Q1_REGRESSION = {'q1_R_p3': (972, 12960), 'q1_Smirnov_p3': (26244, 489888)}
if DRY and os.environ.get('BREAK18') == 'regression':   # dry-run fault injection only
    Q1_REGRESSION['q1_R_p3'] = (971, 12960)
Q2_S1 = dict(maxs=10 ** 6, limit_s=600) if not DRY else dict(maxs=2000, limit_s=60)
Q2_S2 = dict(maxs=10 ** 7, limit_s=3600, max_image_support=145, cap_add=8) if not DRY else dict(maxs=5000, limit_s=60, max_image_support=170, cap_add=4)
Q2_CHECK_N = 20 if not DRY else 2
DUMPS = [  # (tag, start key, DEN, CAPN, cap, registered size)
    ('R_den8_cap144', 'R_m5', 8, 64, 144, 25411),
    ('R_den16_cap142', 'R_m5', 16, 512, 142, 45067),
    ('R_den32_cap142', 'R_m5', 32, 2048, 142, 80065),
    ('A_den8_cap143', 'varA', 8, 64, 143, 62833),
    ('B_den8_cap143', 'varB', 8, 64, 143, 53821),
    ('Smirnov_den8_cap144', 'Smirnov', 8, 64, 144, 900515),
]


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def log(msg):
    with open(RES + '/q18.log', 'a') as f:
        f.write(f"{now()} {msg}\n")


def rows(name):
    p = f"{RES}/{name}.jsonl"
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def append(name, row):
    with open(f"{RES}/{name}.jsonl", 'a') as f:
        f.write(json.dumps(row) + "\n")


def cpu_state():
    p = RES + '/cpu18.json'
    return json.load(open(p)) if os.path.exists(p) else dict(cpu_h=0.0, by={})


def cpu_total():
    return cpu_state()['cpu_h']


def cpu_add(q, h):
    st = cpu_state()
    st['cpu_h'] = round(st['cpu_h'] + h, 5)
    st['by'][q] = round(st['by'].get(q, 0.0) + h, 5)
    st['updated'] = now()
    tmp = RES + '/cpu18.json.tmp'
    json.dump(st, open(tmp, 'w'))
    os.replace(tmp, RES + '/cpu18.json')
    return st['cpu_h']


def blocked():
    """reason why no task may be submitted, or None."""
    if os.path.exists(RES + '/HALT'):
        return 'HALT'
    if os.path.exists(RES + '/STOP'):
        return 'STOP'
    if any(n.startswith('LEAD_') for n in os.listdir(RES)):
        return 'LEAD'
    return None


def child_cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def finding(tag, row):
    json.dump(row, open(f"{RES}/FINDING_{tag}.json", 'w'))
    log(f"FINDING {tag}")


# ---------------------------------------------------------------- premise and fbp.c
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


def _limits(cpu_s):
    def f():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 5))
        resource.setrlimit(resource.RLIMIT_AS, (MEM_BYTES, MEM_BYTES))
    return f


def run_fbp(img, p, tag, maxs, limit_s, dump, cap=0):
    """returns (workdir, status_or_None, summary_or_None, cpu_s, wall_s); a CPU-limit kill is TIMEOUT, anything else non-zero is ERROR."""
    wd = f"{WORK}/{tag}"
    os.makedirs(wd, exist_ok=True)
    lockf = open(wd + '/task.lock', 'w')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)      # held by this worker and inherited by fbp.c (pass_fds)
    except OSError:
        lockf.close()
        return wd, 'BUSY', None, 0.0, 0.0, 'work_folder_busy', ''   # an earlier fbp.c still runs here: no row, retried by a later run
    for f in ('summary.json', 'states.bin', 'hashes.bin', 'lead.txt', 'rankdrop.txt'):
        if os.path.exists(f"{wd}/{f}"):
            os.remove(f"{wd}/{f}")
    L.write_modp(wd + '/start.txt', img)
    env = dict(os.environ, DUMP='1' if dump else '0')
    c0 = child_cpu(); t0 = time.time()
    try:
        r = subprocess.run(['nice', '-n', '19', BIN[p], wd + '/start.txt', wd, str(cap), str(maxs), str(LEAD)],
                           capture_output=True, text=True, timeout=4 * limit_s + 600, env=env, preexec_fn=_limits(limit_s),
                           pass_fds=(lockf.fileno(),))
        rc, err = r.returncode, r.stderr[-300:]
    except subprocess.TimeoutExpired:
        rc, err = 'wall_timeout', ''
    cpu = child_cpu() - c0
    lockf.close()
    summ = None
    if rc == 0 and os.path.exists(wd + '/summary.json'):
        summ = json.load(open(wd + '/summary.json'))
        status = summ['status']
    elif rc == -signal.SIGXCPU or (rc == -signal.SIGKILL and cpu >= limit_s) or rc == 'wall_timeout':
        status = 'TIMEOUT'
    else:
        status = 'ERROR'
    return wd, status, summ, cpu, time.time() - t0, rc, err


# ---------------------------------------------------------------- Q1
def q1_starts():
    st = []
    for key in ('R', 'Smirnov', 'LaneA', 'C235e', 'ClassD', 'R_m5', 'varA', 'varB'):
        st.append((key, L.read_txt(SRC[key])))
    d = json.load(open(CLASSES62))
    for name in sorted(d['schemes']):
        st.append(('c62_' + name, L.read_hill(d['schemes'][name]['scheme'])))
    tasks = []
    for name, s in st:
        if name in ('R', 'Smirnov'):
            for p in (3, 5, 7):
                tasks.append((f"q1_{name}_p{p}", name, (p,), s))
        else:
            tasks.append((f"q1_{name}", name, (3, 5, 7), s))     # first prime whose premise holds
    if DRY:
        tasks = [t for t in tasks if t[0] in ('q1_R_p3', 'q1_Smirnov_p3', 'q1_c62_A_variantA')]
    return tasks


def q1_task(tag, name, primes, s):
    t0 = time.process_time()
    row = dict(task=tag, start=name, exact_support=L.support(s), started=now(), premises={})
    cpu = 0.0
    try:
        img = None
        for p in primes:
            ok, why, im = premise(s, p)
            row['premises'][str(p)] = why
            if ok:
                img = im
                break
            if why == 'image_reducible':
                row.update(p=p, status='RANKDROP_START', image_support=L.support_m(im))
                break
        if img is None:
            row.setdefault('status', 'NO_STATEMENT')
            raise StopIteration
        row['p'] = p
        row['image_support'] = L.support_m(img)
        if row['image_support'] <= LEAD:
            row['status'] = 'IMAGE_BELOW_138'
            raise StopIteration
        wd, status, summ, cpu, wall, rc, err = run_fbp(img, p, tag, Q1_MAXS, Q1_LIMIT_S, True)
        row.update(status=status, rc=rc, fbp=summ, wall_s=round(wall, 1), cpu_fbp_s=round(cpu, 1), stderr=err)
        if status == 'BUSY':
            raise StopIteration
        if status == 'CLOSED':
            row['list_size'] = summ['size']
            row['states_bin_sha256'] = sha(wd + '/states.bin')
            start_key = L.canon(img, p)
            if summ['size'] <= Q1_FULLCHECK:
                keys = L.read_states_bin(wd + '/states.bin')
                row['list_sha256'] = L.list_digest(keys)
                res, seen = L.bfs(img, p, 0, Q1_MAXS)
                row['python_bfs'] = dict(res, list_sha256=L.list_digest(seen))
                row['closure_check'] = L.check_closure(keys, p, start_key=start_key)
                row['check'] = 'full'
                row['agree'] = (res['status'] == 'CLOSED' and res['size'] == len(keys) and row['python_bfs']['list_sha256'] == row['list_sha256']
                                and res['rank_drops'] == 0 and summ['rank_drops'] == 0 and res['min_support'] == summ['min_support']
                                and row['closure_check']['min_support'] == summ['min_support'])
            else:
                row['closure_check'] = L.check_closure_file(wd + '/states.bin', p, Q1_SAMPLE, seed=18, start_key=start_key)
                row['check'] = f'sample {Q1_SAMPLE}'
                row['agree'] = None
            if not row['closure_check']['ok'] or row['agree'] is False:
                row['status'] = 'CHECK_FAILED'
    except StopIteration:
        pass
    except Exception:
        row['status'] = 'ERROR'
        row['traceback'] = traceback.format_exc()[-1500:]
    reg = Q1_REGRESSION.get(tag)
    if reg is not None and row.get('status') != 'BUSY':
        f = row.get('fbp') or {}
        row['regression_ok'] = row.get('status') == 'CLOSED' and (f.get('size'), f.get('edges')) == reg
    row['cpu_driver_s'] = round(time.process_time() - t0, 1)
    row['cpu_h'] = (cpu + time.process_time() - t0) / 3600
    row['ended'] = now()
    return row


def handle_q1_row(row):
    if row.get('status') == 'BUSY':
        log(f"q1 {row['task']}: work folder busy (an earlier fbp.c still runs); no row, retried by a later run")
        return
    append('q18_q1', row)
    tot = cpu_add('q1', row.get('cpu_h', 0.0))
    log(f"q1 {row['task']} {row['status']} p {row.get('p')} size {row.get('list_size')} agree {row.get('agree')} check {row.get('closure_check', {}).get('ok')} cpu_total {tot:.2f}")
    st = row['status']
    if st in ('LEAD', 'RANKDROP', 'RANKDROP_START'):
        json.dump(row, open(f"{RES}/LEAD_{row['task']}.json", 'w'))
        log(f"LEAD {row['task']}")
    if st == 'IMAGE_BELOW_138':
        finding(row['task'], row)
    if st == 'CHECK_FAILED' or row.get('regression_ok') is False:
        open(RES + '/HALT', 'w').write(f"Q1 closure check, agreement or regression failed: {row['task']}\n")
        log(f"HALT {row['task']}")
    if st in ('ERROR', 'TIMEOUT'):
        log(f"{st} {row['task']} rc {row.get('rc')}")


def pool_loop(todo, submit, handle, W, reserve_h, qname, cap_h):
    """lazy submission: at most W tasks in flight; before each submission the block files and the cap (plus the reserves of the
    tasks in flight) are tested.  When the cap test fails with tasks in flight, the next submission waits for one of them to end;
    with none in flight the loop stops (reason 'cap').  Returns the reason the loop stopped early, or None."""
    reason = None
    pending = None
    with ProcessPoolExecutor(W, mp_context=multiprocessing.get_context('fork')) as ex:
        running = {}
        it = iter(todo)
        while True:
            while reason is None and len(running) < W:
                b = blocked()
                if b:
                    reason = b
                    break
                if pending is None:
                    pending = next(it, None)
                if pending is None:
                    break
                if cpu_total() + (len(running) + 1) * reserve_h > cap_h:
                    if running:
                        log(f"{qname}: reserve test failed with {len(running)} in flight; waiting")
                        break          # wait for a task in flight to end, then test again
                    reason = 'cap'
                    log(f"{qname}: cap reached (used {cpu_total():.2f} + reserve of 1 task > {cap_h})")
                    break
                item, pending = pending, None
                fut = submit(ex, item)
                if fut is not None:
                    running[fut] = item
            if not running:
                break
            done, _ = wait(list(running), return_when=FIRST_COMPLETED)
            for f in done:
                item = running.pop(f)
                handle(item, f.result())
    return reason


def q1(W):
    done = {r['task'] for r in rows('q18_q1')}
    tasks = [t for t in q1_starts() if t[0] not in done]
    log(f"q1: {len(tasks)} tasks to run, W={W}")
    used_q1 = cpu_state()['by'].get('q1', 0.0)
    reason = pool_loop(tasks, lambda ex, t: ex.submit(q1_task, *t), lambda t, row: handle_q1_row(row), W,
                       Q1_RESERVE_H, 'q1', min(CAP_H, cpu_total() - used_q1 + Q1_CAP_H))
    log(f"q1 ended ({reason or 'all tasks done'})")


# ---------------------------------------------------------------- dumps
def dump_task(tag, key, den, capn, cap, reg):
    t0 = time.process_time()
    wd = f"{WORK}/dump_{tag}"
    os.makedirs(wd, exist_ok=True)
    row = dict(task='dump_' + tag, start=key, den=den, capn=capn, cap=cap, registered=reg, started=now())
    lockf = open(wd + '/task.lock', 'w')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lockf.close()
        row['status'] = 'BUSY'
        return row
    try:
        env = dict(os.environ, DEN=str(den), CAPN=str(capn), DUMP='999')
        c0 = child_cpu()
        r = subprocess.run(['nice', '-n', '19', BFSDY, SRC[key], wd, str(cap), str(int(1.25 * reg) + 1000)], capture_output=True, text=True, env=env,
                           preexec_fn=_limits(24 * 3600), pass_fds=(lockf.fileno(),))
        cpu = child_cpu() - c0
        last = [l for l in r.stdout.splitlines() if 'component' in l]
        row['rc'] = r.returncode
        row['bfsdy_line'] = last[-1] if last else None
        size = None
        if last:
            tok = last[-1].split()
            if 'size' in tok:
                size = int(tok[tok.index('size') + 1])
        row['size'] = size
        row['regression_ok'] = (size == reg and 'CLOSED' in (last[-1] if last else ''))
        s = L.read_txt(SRC[key])
        ok, why, img = premise(s, 3)
        row['premise'] = why
        if ok:
            res, seen = L.bfs(img, 3, 0, Q1_MAXS)
            row['component'] = dict(status=res['status'], size=res['size'], rank_drops=res['rank_drops'], list_sha256=L.list_digest(seen))
            row['dump_check'] = L.check_dump_file(wd + '/dump.txt', den, seen, 3)
            row['dump_states'] = row['dump_check']['states']
            row['dump_complete'] = (row['dump_states'] == size)
            if row['dump_check']['ok'] and row['dump_complete']:
                os.remove(wd + '/dump.txt')
        row['cpu_h'] = (cpu + time.process_time() - t0) / 3600
    except Exception:
        row['status'] = 'ERROR'
        row['traceback'] = traceback.format_exc()[-1500:]
        row['cpu_h'] = (time.process_time() - t0) / 3600
    row['ended'] = now()
    lockf.close()
    return row


def handle_dump_row(row):
    if row.get('status') == 'BUSY':
        log(f"dump {row['task']}: work folder busy; no row, retried by a later run")
        return
    append('q18_dumps', row)
    tot = cpu_add('dumps', row['cpu_h'])
    ok = row.get('regression_ok') and row.get('dump_check', {}).get('ok') and row.get('dump_complete')
    log(f"dump {row['task']} size {row.get('size')} regression {row.get('regression_ok')} check {row.get('dump_check', {}).get('ok')} complete {row.get('dump_complete')} cpu_total {tot:.2f}")
    if not ok:
        open(RES + '/HALT', 'w').write(f"dump check failed: {row['task']}\n")
        log(f"HALT {row['task']}")


def dumps(W):
    done = {r['task'] for r in rows('q18_dumps')}
    todo = [d for d in DUMPS if 'dump_' + d[0] not in done and (not DRY or d[0] == 'R_den8_cap144')]
    reason = pool_loop(todo, lambda ex, d: ex.submit(dump_task, *d), lambda d, row: handle_dump_row(row), W, DUMP_RESERVE_H, 'dumps', CAP_H)
    log(f"dumps ended ({reason or 'all tasks done'})")


# ---------------------------------------------------------------- Q2
def q2_starts():
    out = []
    for line in open(HKS):
        d = json.loads(line)
        out.append((d['id'], d['exp']))
    if DRY:
        out = out[:40]
        out.append(('dry/R_flip', None))      # an exact flip neighbour of R: a MEMBER of Q1's R component, or a lead below its support
    return out


def dry_r_flip():
    """dry run only: the first exact flip (multiplier 1) of R over Q that keeps rank 23 and raises the support to at least 140."""
    from fractions import Fraction
    s = L.read_txt(SRC['R'])
    for t_ in range(23):
        for u_ in range(23):
            if t_ == u_:
                continue
            for k in range(3):
                ft, fu = s[t_][k], s[u_][k]
                nz = [i for i in range(9) if fu[i] != 0]
                if [i for i in range(9) if ft[i] != 0] != nz:
                    continue
                c = ft[nz[0]] / fu[nz[0]]
                if any(ft[i] != c * fu[i] for i in range(9)):
                    continue
                for a, b in (((k + 1) % 3, (k + 2) % 3), ((k + 2) % 3, (k + 1) % 3)):
                    new = [list(map(list, pr)) for pr in s]
                    old_tb = list(s[t_][b])
                    new[t_][k] = list(fu)
                    new[t_][a] = [c * s[t_][a][e] + s[u_][a][e] for e in range(9)]
                    new[u_][b] = [s[u_][b][e] - old_tb[e] for e in range(9)]
                    new = [tuple(pr) for pr in new]
                    if all(any(x != 0 for x in f) for pr in new for f in pr) and L.support(new) >= 140 and L.is_scheme_exact(new):
                        return new
    raise RuntimeError('no flip found')


def q2_prepare(item):
    t0 = time.process_time()
    sid, exp = item
    try:
        s = L.read_exp(exp) if exp is not None else dry_r_flip()
    except Exception as e:
        return dict(id=sid, p=None, premise='parse_error', cpu_s=time.process_time() - t0)
    last = None
    for p in (3, 5, 7):
        ok, why, img = premise(s, p)
        if ok:
            return dict(id=sid, p=p, premise='ok', exact_support=L.support(s), image_support=L.support_m(img), img=img,
                        key_hash=L.hbytes(L.canon(img, p)), cpu_s=time.process_time() - t0)
        if why == 'image_reducible':
            return dict(id=sid, p=p, premise=why, exact_support=L.support(s), image_support=L.support_m(img), cpu_s=time.process_time() - t0)
        last = why
    return dict(id=sid, p=None, premise=last, exact_support=L.support(s) if s else None, cpu_s=time.process_time() - t0)


def q2_task(prep, stage):
    t0 = time.process_time()
    tag = f"q2_s{stage}_{hashlib.sha1(prep['id'].encode()).hexdigest()[:12]}"
    lim = Q2_S1 if stage == 1 else Q2_S2
    cap = 0 if stage == 1 else prep['image_support'] + Q2_S2['cap_add']
    row = dict(task=tag, id=prep['id'], stage=stage, p=prep['p'], cap=cap, exact_support=prep['exact_support'], image_support=prep['image_support'],
               started=now())
    try:
        wd, status, summ, cpu, wall, rc, err = run_fbp(prep['img'], prep['p'], tag, lim['maxs'], lim['limit_s'], False, cap=cap)
        row.update(status=status, rc=rc, wall_s=round(wall, 1), stderr=err)
        if summ is not None:
            row.update({k: summ[k] for k in ('size', 'edges', 'rank_drops', 'min_support', 'hist')})
            if status == 'CLOSED':
                row['hashes_file'] = wd + '/hashes.bin'
                row['hashes_sha256'] = sha(wd + '/hashes.bin')
                if stage == 2 and prep['exact_support'] > cap:
                    row['statement'] = 'none: exact support above the cap'
        row['cpu_h'] = (cpu + time.process_time() - t0) / 3600
    except Exception:
        row['status'] = 'ERROR'
        row['traceback'] = traceback.format_exc()[-1500:]
        row['cpu_h'] = (time.process_time() - t0) / 3600
    row['ended'] = now()
    return row


class Components:
    """64-bit hashes of the states of the uncapped closed mod-3 components found so far; membership by binary search."""
    def __init__(self):
        self.arrs = []   # (task, sorted uint64 array, original positions)

    def add(self, task, path):
        a = np.fromfile(path, dtype=np.uint64)
        order = np.argsort(a, kind='stable')
        self.arrs.append((task, a[order], order))

    def find(self, h):
        h = np.uint64(h)
        for task, a, order in self.arrs:
            i = int(np.searchsorted(a, h))
            if i < len(a) and a[i] == h:
                return task, int(order[i])
        return None


def q2(W):
    prepp = RES + '/q18_q2_prep.jsonl'
    if not os.path.exists(prepp):
        t0 = time.process_time()
        with ProcessPoolExecutor(W, mp_context=multiprocessing.get_context('fork')) as ex:
            preps = list(ex.map(q2_prepare, q2_starts(), chunksize=64))
        tmp = prepp + '.tmp'
        with open(tmp, 'w') as f:
            for pr in preps:
                f.write(json.dumps({k: (v if k != 'img' else [list(map(list, x)) for x in v]) for k, v in pr.items()}) + "\n")
        os.replace(tmp, prepp)
        cpu_add('q2', sum(pr.get('cpu_s', 0.0) for pr in preps) / 3600)     # the driver's own time is counted once, as 'driver'
        log(f"q2: prepared {len(preps)} starts")
    preps = [json.loads(l) for l in open(prepp)]
    for pr in preps:
        if pr.get('img') is not None:
            pr['img'] = [tuple(tuple(f) for f in x) for x in pr['img']]
    have = rows('q18_q2')
    have_ids = {r['id'] for r in have}
    for pr in preps:
        if pr['id'] in have_ids:
            continue
        hid = hashlib.sha1(pr['id'].encode()).hexdigest()[:12]
        if pr['premise'] == 'image_reducible':
            row = dict(task='q2_rds_' + hid, id=pr['id'], p=pr['p'], status='RANKDROP_START', premise=pr['premise'], image_support=pr['image_support'])
            append('q18_q2', row)
            json.dump(row, open(f"{RES}/LEAD_{row['task']}.json", 'w'))
            log(f"LEAD {row['task']} {pr['id']}")
        elif pr['p'] is None:
            append('q18_q2', dict(task='q2_prem_' + hid, id=pr['id'], status='NO_STATEMENT', premise=pr['premise']))
        elif pr['image_support'] <= LEAD:
            row = dict(task='q2_img_' + hid, id=pr['id'], p=pr['p'], status='IMAGE_BELOW_138', exact_support=pr['exact_support'], image_support=pr['image_support'])
            append('q18_q2', row)
            finding(row['task'], row)
    order = sorted([pr for pr in preps if pr['p'] is not None and pr['premise'] == 'ok' and pr['image_support'] > LEAD],
                   key=lambda r: (r['image_support'], r['exact_support'], r['id']))
    comp = Components()
    for r in rows('q18_q1'):
        if r.get('status') == 'CLOSED' and r.get('p') == 3 and r.get('closure_check', {}).get('ok') and r.get('agree') is not False:
            hp = f"{WORK}/{r['task']}/hashes.bin"
            if os.path.exists(hp):
                comp.add(r['task'], hp)
    for r in rows('q18_q2'):
        if r.get('status') == 'CLOSED' and r.get('cap', 0) == 0 and r.get('p') == 3 and r.get('hashes_file') and os.path.exists(r['hashes_file']):
            comp.add(r['task'], r['hashes_file'])

    def handle(pr, row):
        if row.get('status') == 'BUSY':
            log(f"q2 {row['task']}: work folder busy; no row, retried by a later run")
            return
        append('q18_q2', row)
        tot = cpu_add('q2', row['cpu_h'])
        if row['status'] == 'CLOSED' and pr['p'] == 3 and row['cap'] == 0:
            comp.add(row['task'], row['hashes_file'])
        if row['status'] in ('LEAD', 'RANKDROP'):
            json.dump(row, open(f"{RES}/LEAD_{row['task']}.json", 'w'))
            log(f"LEAD {row['task']} {row['id']}")
        if row['status'] == 'ERROR':
            log(f"ERROR {row['task']} {row['id']} rc {row.get('rc')}")

    for stage in (1, 2):
        rs = rows('q18_q2')
        done = {(r['id'], r.get('stage')) for r in rs}
        final = {r['id'] for r in rs if r.get('status') in ('CLOSED', 'MEMBER', 'LEAD', 'RANKDROP', 'RANKDROP_START', 'NO_STATEMENT', 'IMAGE_BELOW_138')}
        if stage == 1:
            todo = [pr for pr in order if (pr['id'], 1) not in done and pr['id'] not in final]
            lim = Q2_S1
        else:
            s1 = {r['id']: r for r in rs if r.get('stage') == 1}
            todo = [pr for pr in order if pr['id'] in s1 and s1[pr['id']]['status'] in ('TRUNCATED', 'TIMEOUT')
                    and pr['image_support'] <= Q2_S2['max_image_support'] and (pr['id'], 2) not in done]
            lim = Q2_S2
            proj = len(todo) * lim['limit_s'] / 3600
            left = CAP_H - cpu_total()
            log(f"q2 stage 2 projection: {len(todo)} starts x {lim['limit_s']} s = {proj:.1f} CPU-h (worst case) against {left:.1f} left; "
                f"{'fits' if proj <= left else 'does not fit: the ordered prefix that the cap allows runs'}")
        log(f"q2 stage {stage}: {len(todo)} starts to consider, W={W}")

        def submit(ex, pr, stage=stage):
            hit = comp.find(pr['key_hash']) if pr['p'] == 3 else None
            if hit:
                append('q18_q2', dict(task=f"q2_mem_{hashlib.sha1(pr['id'].encode()).hexdigest()[:12]}", id=pr['id'], stage=stage, p=pr['p'],
                                      exact_support=pr['exact_support'], image_support=pr['image_support'], status='MEMBER',
                                      component=hit[0], position=hit[1]))
                return None
            return ex.submit(q2_task, pr, stage)

        reason = pool_loop(todo, submit, handle, W, lim['limit_s'] / 3600, f'q2 stage {stage}', CAP_H)
        log(f"q2 stage {stage} ended ({reason or 'all starts done'}); cpu_total {cpu_total():.2f}")
        if reason in ('HALT', 'STOP', 'LEAD'):
            return
        if reason == 'cap':
            break
    rs = rows('q18_q2')
    have1 = {r['id'] for r in rs if r.get('stage') == 1 or r.get('status') in ('MEMBER', 'NO_STATEMENT', 'IMAGE_BELOW_138', 'RANKDROP_START', 'LEAD', 'RANKDROP')}
    s1 = {r['id']: r for r in rs if r.get('stage') == 1}
    need2 = {pr['id'] for pr in order if pr['id'] in s1 and s1[pr['id']]['status'] in ('TRUNCATED', 'TIMEOUT') and pr['image_support'] <= Q2_S2['max_image_support']}
    have2 = {r['id'] for r in rs if r.get('stage') == 2}
    left1 = [pr['id'] for pr in order if pr['id'] not in have1]
    left2 = sorted(need2 - have2)
    if reason != 'cap' and (left1 or left2):
        log(f"q2: not done: {len(left1)} stage-1 and {len(left2)} stage-2 starts without a row (busy work folders); run q2 again")
        return
    json.dump(dict(ended=now(), reason=reason or 'all starts done'), open(RES + '/q2_done.json', 'w'))
    log('q2 done')


def q2check_task(r, pr):
    t0 = time.process_time()
    img = [tuple(tuple(f) for f in x) for x in pr['img']]
    tag = 'chk_' + r['task']
    out = dict(task=tag, id=r['id'], p=pr['p'], size=r['size'], started=now())
    try:
        wd, status, summ, cpu, wall, rc, err = run_fbp(img, pr['p'], tag, Q2_S1['maxs'], 2 * Q2_S1['limit_s'], True)
        out.update(status=status, same_size=(summ or {}).get('size') == r['size'])
        if status == 'CLOSED':
            keys = L.read_states_bin(wd + '/states.bin')
            out['hashes_equal'] = sha(wd + '/hashes.bin') == r['hashes_sha256']
            out['closure_check'] = L.check_closure(keys, pr['p'], start_key=L.canon(img, pr['p'])) if len(keys) <= Q1_FULLCHECK else \
                L.check_closure_file(wd + '/states.bin', pr['p'], Q1_SAMPLE, start_key=L.canon(img, pr['p']))
            if len(keys) <= 5 * 10 ** 4:
                res, seen = L.bfs(img, pr['p'], 0, 10 ** 6)
                out['python_agree'] = (res['size'] == len(keys) and L.list_digest(seen) == L.list_digest(keys))
            os.remove(wd + '/states.bin')
        out['cpu_h'] = (cpu + time.process_time() - t0) / 3600
    except Exception:
        out['status'] = 'ERROR'
        out['traceback'] = traceback.format_exc()[-1500:]
        out['cpu_h'] = (time.process_time() - t0) / 3600
    return out


def q2check(W):
    """re-run a seeded sample of closed stage-1 census components with dumps, closure check and the independent BFS."""
    if not os.path.exists(RES + '/q2_done.json'):
        log('q2check: Q2 has not ended (no q2_done.json); nothing run')
        return
    closed = sorted([r for r in rows('q18_q2') if r.get('status') == 'CLOSED' and r.get('stage') == 1], key=lambda r: r['task'])
    done = {r['task'] for r in rows('q18_q2check')}
    sample = random.Random(1818).sample(closed, min(Q2_CHECK_N, len(closed)))
    preps = {json.loads(l)['id']: json.loads(l) for l in open(RES + '/q18_q2_prep.jsonl')}
    todo = [r for r in sample if 'chk_' + r['task'] not in done]

    def handle(r, out):
        if out.get('status') == 'BUSY':
            log(f"q2check {out['task']}: work folder busy; no row")
            return
        append('q18_q2check', out)
        cpu_add('q2check', out['cpu_h'])
        ok = out.get('status') == 'CLOSED' and out.get('same_size') and out.get('hashes_equal') and out.get('closure_check', {}).get('ok') and out.get('python_agree', True)
        log(f"q2check {out['task']} ok {ok}")
        if not ok:
            open(RES + '/HALT', 'w').write(f"q2check failed: {out['task']}\n")

    reason = pool_loop(todo, lambda ex, r: ex.submit(q2check_task, r, preps[r['id']]), handle, W, Q2CHECK_RESERVE_H, 'q2check', CAP_H)
    log(f"q2check ended ({reason or 'all done'})")


if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    cmd = sys.argv[1]
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    assert 1 <= W <= 16
    lk = open(RES + '/q18.lock', 'w')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('another q18.py command holds the lock', file=sys.stderr)
        sys.exit(3)
    t0 = time.process_time()
    log(f"start {cmd} W={W} cap_h={CAP_H} dry={DRY} pid={os.getpid()}")
    {'q1': q1, 'dumps': dumps, 'q2': q2, 'q2check': q2check}[cmd](W)
    cpu_add('driver', (time.process_time() - t0) / 3600)
    log(f"end {cmd}")
