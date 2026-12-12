"""cert21.py -- the certificate pool of Phase 21 (PREREG_phase21.md Sections 2, 4 and 7).

One process beside the shards.  It makes a job of every final row of an E21_ folder with reason certificate_pending and
status_if_certified ALL_REFUTED (and, after the driver writes cert/SECTION7_GO, of the audit rows and the earlier closures),
and certifies it: xcore_build (the formula second_solver would solve, rebuilt from the row, with its clause digest checked
against second_solver's own clause list captured by a wrapping solver class, the row's detail rebuilt and compared with its
lists, the DIMACS file read back), solve (CaDiCaL 3.1.0 with LRAT output), check (lrat-check of the drat-trim repository),
digest (the proof's SHA-256 and size; the proof is then deleted, a rejected proof kept).  One record per attempt in
cert/xcert.jsonl; the last attempt's record is the job's outcome.

Usage (from campaign/phase21_cert):
  python cert21.py selftest [NAME]      the tools on small formulas (cert20's self-test) -> cert/NAME (default selftest.json)
  python cert21.py pool                 the pool (started and restarted by p21_driver.sh); exit 0 at cert/END with no job
                                        running, 5 at a halt (cert/POOL_HALT holds the reason)
  python cert21.py xcore_build JOB      internal step: the DIMACS file of a job (exit 0; 3 construction error; 1 failure)
  python cert21.py xcore_decode JOB     internal step: a model of a satisfiable formula decoded to a pattern and decided
Files the driver writes in cert/: pool_limit (an integer), other_used.json ({"cpu_s", "at"}: the CPU of the E21_ folders,
the rehearsal and the measurements), cap.json ({"cap_h"}), SECTION7_GO, sec7.json ({"limit_h", "at"}: the cap less the
reserve and the admitted term, Section 7), P20_ENDED, STOP (no job starts; running jobs finish), END (the pool ends when no
job runs and every queued job is kept back by a cap; those are recorded with outcome cap, not started).  Files the pool
writes: xcert.jsonl, cpu.json, POOL_DONE (at its normal end after END), state.json (with cap_blocked: queued jobs a cap keeps back; stalled: no job for 1 h while jobs wait for disk or memory), POOL_HALT,
ALERT_<stamp>_<kind>, selftest_run.json.
Environment (tests only): P21_CERT_DIR, P21_CORES, P21_QROOT, P21_PROOFS, P21_TOOLS, P21_P17D, P21_P20D, P21_MANIFEST,
P21_CODE21, P21_LIMITS (JSON overriding the limits), P21_POLL, P21_OURS.
"""
import glob, gzip, hashlib, json, os, re, resource, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.environ.get("P21_CERT_DIR") or os.path.join(HERE, "cert")
WORK = os.path.join(CERT, "work")
CORES = os.environ.get("P21_CORES") or os.path.join(HERE, "..", "phase21_cores")
QROOT = os.environ.get("P21_QROOT") or CORES                # the E21_ question folders (tests: a scratch folder)
PROOFS = os.environ.get("P21_PROOFS", "/ephemeral/sarang/p21cert")
TOOLS = os.environ.get("P21_TOOLS", "/ephemeral/sarang/p20tools/bin")
P17D = os.environ.get("P21_P17D") or os.path.join(HERE, "..", "phase17_cores")
P20D = os.environ.get("P21_P20D") or os.path.join(HERE, "..", "phase20_cores")
MANIFEST = os.environ.get("P21_MANIFEST") or os.path.join(HERE, "sets21", "manifest21.json")
PILOT = os.path.join(HERE, "..", "phase20_strata", "cert", "work")
CADICAL, LRATCHECK = os.path.join(TOOLS, "cadical"), os.path.join(TOOLS, "lrat-check")
CODE21 = os.environ.get("P21_CODE21") or "07bd5d96226e06c11fd7f9221ce09045c632076e356ada525b791dbea11e729b"     # the copy's code SHA-256, written at the pin
GB, H = 1 << 30, 3600
LIMITS = dict(main=dict(solve=12 * H, proof=100 * GB, check=3 * H, mem=16 * GB),
              tail=dict(solve=24 * H, proof=300 * GB, check=6 * H, mem=64 * GB))
LIMITS.update(json.loads(os.environ.get("P21_LIMITS", "{}")))
TAIL_MAX = 4
RESERVE_MAX = 4 * 1000 * GB                               # reservations of running jobs (4 TB; amendment 2, was 3 TB)
FREE_MIN, FREE_KILL = 1000 * GB, 750 * GB                 # free space of /ephemeral: start floor, watchdog
MEM_STOP, MEM_RESUME = 200, 250                           # GiB MemAvailable
MAXPROCS = 96
JOB_MAIN_H, JOB_TAIL_H = 15, 30                           # the most one job can use in a pass (solve + check)
POLL = float(os.environ.get("P21_POLL", "2"))
AUDIT_MOD = 50
SEC7_CAP_H = dict(audit=200, closure=400)                 # Section 7's caps of the audit and of the earlier closures
ORDER = (["E21_CTL", "E21_H", "E21_S42", "E21_S41", "E21_P20"] + ["E21_S40" + c for c in "abc"] + ["E21_S39" + c for c in "abcdef"]
         + ["E21_RH", "E21_RH_TC"])                       # the rehearsal's folders (its own copy and pool; none in phase21_cores)
E17_C = ["E17_T"] + ["E17_S%d" % s for s in range(27, 38)]   # the folders of Phase 17's 120 closures (cert20.plan)
E20_C = ["E20_CAL", "E20_S37", "E20_S38"]
PR_SET_PDEATHSIG = 1


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def append(path, obj):
    with open(path, "a") as f:
        f.write(json.dumps(obj) + "\n")
        f.flush()
        os.fsync(f.fileno())


def atomic_json(path, obj):
    with open(path + ".part", "w") as f:
        json.dump(obj, f)
    os.replace(path + ".part", path)


def key(F):
    return ",".join(map(str, F))


# ---------------------------------------------------------------------------------------------------- rows
def read_lines(qdir):
    """(headers, [(row, line_sha256)]) from the complete lines of a folder's shard files, in file order."""
    hdrs, rows = [], []
    for name in sorted(os.listdir(qdir)) if os.path.isdir(qdir) else []:
        if not (name.startswith("shard_") and name.endswith(".jsonl")):
            continue
        data = open(os.path.join(qdir, name), "rb").read()
        parts = data.split(b"\n")
        for raw in parts[:-1]:                             # the last part is empty or an incomplete line
            if not raw.strip():
                continue
            try:
                d = json.loads(raw)
            except ValueError:
                continue
            if d.get("header"):
                hdrs.append(d)
            else:
                rows.append((d, hashlib.sha256(raw).hexdigest()))
    return hdrs, rows


def final_rows(qdir):
    """summarize14.final_rows's rule on complete lines: {set: (row, line_sha256)}; the first final row of a set stands, an
    ERROR or INTERRUPTED row only while the set has no final row."""
    hdrs, rows = read_lines(qdir)
    by = {}
    for r, h in rows:
        k = tuple(r["freed"])
        if r.get("status") in ("ERROR", "INTERRUPTED"):
            if k not in by or by[k][0].get("status") in ("ERROR", "INTERRUPTED"):
                by[k] = (r, h)
            continue
        if k in by and by[k][0].get("status") not in ("ERROR", "INTERRUPTED"):
            continue
        by[k] = (r, h)
    return hdrs, by


def detail_lists(row):
    """Cores and residual patterns rebuilt from a row's detail (control k12's construction)."""
    cores = [dict(cell=list(p["cert_cell"]), D=p["cert_D"][0], cells=[list(c) for c in p["core_cells"]], freed_rows=list(p["freed_rows"]))
             for p in row.get("detail") or [] if p.get("core")]
    resid = [[[int(ch) for ch in r] for r in p["freed_rows"]] for p in row.get("detail") or [] if not p.get("core")]
    return cores, resid


def norm_cores(cores):
    return [dict(cell=list(c["cell"]), D=c["D"], cells=[list(x) for x in c["cells"]], freed_rows=list(c["freed_rows"])) for c in cores]


# ---------------------------------------------------------------------------------------------------- build and decode steps
def instrument():
    sys.path.insert(0, os.path.realpath(CORES))
    import r14c as RC
    RC.install()
    return RC, RC.X, RC.CN


class _Captured(BaseException):
    pass


def clause_digest(cl):
    h = hashlib.sha256()
    for c in sorted(" ".join(map(str, sorted(c))) for c in cl):
        h.update(c.encode() + b"\n")
    return h.hexdigest()


def write_dimacs(path, cl):
    nv = max((abs(l) for c in cl for l in c), default=0)
    with open(path + ".part", "w") as f:
        f.write("p cnf %d %d\n" % (nv, len(cl)))
        for c in cl:
            f.write(" ".join(map(str, c)) + " 0\n")
    os.replace(path + ".part", path)
    return nv


def read_dimacs(path):
    cl, head = [], None
    with open(path) as f:
        for line in f:
            if line.startswith("p "):
                head = tuple(int(x) for x in line.split()[2:4])
                continue
            if not line.strip() or line.startswith("c"):
                continue
            v = [int(x) for x in line.split()]
            assert v[-1] == 0
            cl.append(v[:-1])
    return head, cl


def captured_formula(CN, s, F, budget, cores, residual):
    """The clauses second_solver passes to its solver for these cores and residual patterns (captured; no solve)."""
    cap = {}

    class Capture:
        def __init__(self, name=None, bootstrap_with=None, **kw):
            cap["name"] = name
            cap["clauses"] = [list(c) for c in (bootstrap_with or [])]

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def add_clause(self, c):
            cap["clauses"].append(list(c))

        def solve(self, *a, **kw):
            raise _Captured()
    saved = CN.Solver
    CN.Solver = Capture
    try:
        CN.second_solver(s, F, budget, cores, residual)
    except _Captured:
        pass
    finally:
        CN.Solver = saved
    return cap.get("clauses"), cap.get("name")


def step_build(jobf):
    j = json.load(open(jobf))
    d = os.path.dirname(jobf)
    RC, X, CN = instrument()
    sch = X.load_txt(X.SCHEMES[j["scheme"]])
    s = json.loads(json.dumps(X.masks(sch)))              # as the xcore child would receive it
    F, budget, mode = j["freed"], j["budget"], j["mode"]
    row = j["row"]
    out = dict(mode=mode)
    base, y, _ = X.cnf_x(s, F, budget, lex=True, redundant=False)   # second_solver's pattern formula and its variables
    assert base is not None, "trivial set"
    if mode == "audit":                                    # the pattern formula alone (cert20's build --sat)
        cl = base
        dc = clause_digest(cl)
        out.update(captured_digest=dc, rebuild_equal=None)
    else:
        dcores, dresid = detail_lists(row)
        if mode == "pending":
            cores, resid = norm_cores(row["cores_list"]), [[list(b) for b in r] for r in row["residual_list"]]
            out["rebuild_equal"] = (dcores == cores and dresid == resid)
        else:                                              # earlier closures: from the detail only
            cores, resid = dcores, dresid
            out["rebuild_equal"] = None
        cl, name = captured_formula(CN, s, F, budget, cores, resid)
        assert cl is not None and name == "glucose4", "second_solver did not reach its solver"
        top = [CN.maxvar(base)]                            # the construction again, as cert20 did

        def newvar():
            top[0] += 1
            return top[0]
        mine = list(base)
        for c in cores:
            bits = [[int(ch) for ch in r] for r in c["freed_rows"]]
            clause, ex = CN.core_clause([tuple(x) for x in c["cells"]], y, bits, newvar)
            mine += ex + [clause]
        for bits in resid:
            mine.append(X.nogood(y, bits))
        dc = clause_digest(cl)
        out.update(captured_digest=dc, own_digest=clause_digest(mine), cores=len(cores), residual=len(resid))
    p = os.path.join(d, "formula.cnf")
    nv = write_dimacs(p, cl)
    head, back = read_dimacs(p)
    out.update(vars=nv, clauses=len(cl), readback_digest=clause_digest(back), readback_header=list(head) if head else None,
               dimacs_sha256=sha(p), y=y)
    ok = out["readback_digest"] == dc and head == (nv, len(cl)) and (mode == "audit" or out["own_digest"] == dc)
    if mode == "pending" and not out["rebuild_equal"]:
        ok = False
    out["ok"] = ok
    atomic_json(os.path.join(d, "build.json"), out)
    return 0 if ok else 3


def step_decode(jobf):
    """A satisfiable formula: the model, checked against the DIMACS file, decoded to the freed products' bits, and that
    pattern decided by the R17 and pattern-solver steps of close_set_c (Section 5)."""
    j = json.load(open(jobf))
    d = os.path.dirname(jobf)
    b = json.load(open(os.path.join(d, "build.json")))
    lits = set()
    for line in open(os.path.join(d, "solve.log")):
        if line.startswith("v "):
            lits.update(int(x) for x in line.split()[1:] if x != "0")
    _, cl = read_dimacs(os.path.join(d, "formula.cnf"))
    model_ok = all(any(l in lits for l in c) for c in cl)
    bits = [[1 if y in lits else 0 for y in row] for row in b["y"]]
    out = dict(model_ok=model_ok, freed_rows=["".join(map(str, r)) for r in bits])
    RC, X, CN = instrument()
    sch = X.load_txt(X.SCHEMES[j["scheme"]])
    P = [list(p) for p in RC.SR.positions(sch, j["freed"], bits)]
    steps = []
    for step, payload in (("r17", {"P": P}), ("ps", {"P": P, "budget": j["budget"]})):
        r, why = RC.run_child(step, payload, RC.DECIDE_TIMEOUT, None)
        steps.append(dict(step=step, why=why, verdict=(r or {}).get("verdict"), result={k: v for k, v in (r or {}).items() if k != "scheme"},
                          scheme=(r or {}).get("scheme")))
        if why is None and (r or {}).get("verdict") != "open":
            break
    out["steps"] = steps
    out["verdict"] = next((x["verdict"] for x in steps if x["verdict"] not in (None, "open")), "undecided")
    atomic_json(os.path.join(d, "decode.json"), out)
    return 0


# ---------------------------------------------------------------------------------------------------- processes
def _ticks():
    return os.sysconf("SC_CLK_TCK")


def _procs():
    out = {}
    for p in os.listdir("/proc"):
        if not p.isdigit():
            continue
        try:
            st = open("/proc/%s/stat" % p).read().rsplit(")", 1)[1].split()
            uid = os.stat("/proc/%s" % p).st_uid
            cmd = open("/proc/%s/cmdline" % p, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError:
            continue
        out[int(p)] = (int(st[1]), sum(int(x) for x in st[11:15]) / _ticks(), uid, cmd)
    return out


def tree(pid, P=None):
    P = P if P is not None else _procs()
    kids = {}
    for p, v in P.items():
        kids.setdefault(v[0], []).append(p)
    out, todo = [], [pid]
    while todo:
        p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out


def tree_cpu(pid, P=None):
    P = P if P is not None else _procs()
    return sum(P[p][1] for p in tree(pid, P) if p in P)


OURS = os.environ.get("P21_OURS", "(/data/ruchita-v2/runs/|/ephemeral/sarang/)")
PROGS = (r"(r14x\.py run |r14c\.py (run|cegar|xcore)|cert20\.py (cegar|build)|/fbp[0-9]|bfsdy|exc19|z19\.py|t19\.py|cadical|kissat|"
         r"drat-trim|lrat-check|xcore)")                     # p20_driver.sh's PROGS (cert20.our_processes)


def our_processes():
    """Phase 20's count (p20_driver.sh procs, as cert20.our_processes): our processes whose command line names our trees and a
    registered program, counted once per process-tree root among them."""
    P = _procs(); me = os.getuid()
    s = {p: v[0] for p, v in P.items() if v[2] == me and re.search(PROGS, v[3]) and re.search(OURS, v[3])}
    return sum(1 for p, pp in s.items() if pp not in s)


def mem_available_gib():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / (1 << 20)
    return 0.0


def free_bytes(path):
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize


class Step:
    """One child with RLIMIT_CPU and RLIMIT_AS, its own session, nice 19, a parent-death signal, and its rusage at exit."""
    def __init__(self, argv, log, cpu_limit=None, mem_limit=None, cwd=None):
        def pre():
            os.setsid()
            try:
                import ctypes
                ctypes.CDLL("libc.so.6", use_errno=True).prctl(PR_SET_PDEATHSIG, signal.SIGKILL)
            except Exception:
                pass
            if cpu_limit:
                resource.setrlimit(resource.RLIMIT_CPU, (int(cpu_limit), int(cpu_limit) + 60))
            if mem_limit:
                resource.setrlimit(resource.RLIMIT_AS, (int(mem_limit), int(mem_limit)))
            if os.nice(0) < 19:
                os.nice(19 - os.nice(0))
        self.logf = open(log, "w")
        self.p = subprocess.Popen(argv, stdout=self.logf, stderr=subprocess.STDOUT, preexec_fn=pre, cwd=cwd)
        self.t0, self.rc, self.cpu, self.sig, self.rss = time.time(), None, 0.0, None, None

    def poll(self):
        if self.rc is not None:
            return self.rc
        pid, status, ru = os.wait4(self.p.pid, os.WNOHANG)
        if pid == 0:
            return None
        self._done(status, ru)
        return self.rc

    def _done(self, status, ru):
        self.p.returncode = self.rc = os.waitstatus_to_exitcode(status)
        self.sig = os.WTERMSIG(status) if os.WIFSIGNALED(status) else None
        self.cpu = ru.ru_utime + ru.ru_stime
        self.rss = ru.ru_maxrss                             # kB
        self.logf.close()

    def reap(self):
        if self.rc is None:
            pid, status, ru = os.wait4(self.p.pid, 0)
            self._done(status, ru)
        return self.rc

    def live_cpu(self, P=None):
        return self.cpu if self.rc is not None else tree_cpu(self.p.pid, P)

    def kill(self):
        if self.rc is not None:
            return
        for p in tree(self.p.pid):
            try:
                os.kill(p, signal.SIGKILL)
            except ProcessLookupError:
                pass
        try:
            os.killpg(self.p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


# ---------------------------------------------------------------------------------------------------- self-test
def php(n, m):
    v = lambda i, j: i * m + j + 1
    cl = [[v(i, j) for j in range(m)] for i in range(n)]
    for j in range(m):
        for a in range(n):
            for b in range(a + 1, n):
                cl.append([-v(a, j), -v(b, j)])
    return cl


def run_tool(argv, log, cpu=600):
    s = Step(argv, log, cpu)
    while s.poll() is None:
        time.sleep(0.2)
    return s.rc, open(log).read()


def verified(text):
    return any(l.strip() == "c VERIFIED" for l in text.splitlines())


def rejected(text):
    return any(l.strip() == "c NOT VERIFIED" for l in text.splitlines())


def selftest(outname="selftest.json"):
    os.makedirs(CERT, exist_ok=True)
    d = os.path.join(CERT, outname[:-5]); os.makedirs(d, exist_ok=True)
    res = dict(tools={os.path.basename(t): (sha(t) if os.path.isfile(t) else None) for t in (CADICAL, LRATCHECK)})
    write_dimacs(os.path.join(d, "php.cnf"), php(6, 5))
    lg = os.path.join(d, "tool.log")
    rc, _ = run_tool([CADICAL, "--lrat=true", "--binary=false", "-q", os.path.join(d, "php.cnf"), os.path.join(d, "php.lrat")], lg)
    res["unsat_rc"] = rc
    rc2, out2 = run_tool([LRATCHECK, os.path.join(d, "php.cnf"), os.path.join(d, "php.lrat")], lg)
    res["check_rc"], res["check_verified"] = rc2, verified(out2)
    lines = open(os.path.join(d, "php.lrat")).read().splitlines()
    bad = None
    for i, l in enumerate(lines):                           # change one hint of the first addition line with hints
        f = l.split()
        if len(f) > 4 and f[1] != "d" and "0" in f[1:-1]:
            z = f.index("0", 1)
            if z + 1 < len(f) - 1:
                f[z + 1] = str(int(f[z + 1]) + 1 if int(f[z + 1]) > 0 else int(f[z + 1]) - 1)
                bad = i; lines[i] = " ".join(f)
                break
    open(os.path.join(d, "bad.lrat"), "w").write("\n".join(lines) + "\n")
    rc3, out3 = run_tool([LRATCHECK, os.path.join(d, "php.cnf"), os.path.join(d, "bad.lrat")], lg)
    res["bad_line"], res["bad_rc"], res["bad_verified"], res["bad_rejected"] = bad, rc3, verified(out3), rejected(out3)
    lines = open(os.path.join(d, "php.lrat")).read().splitlines()     # the proof cut before its empty clause (a short write)
    empty = [i for i, l in enumerate(lines) if len(l.split()) > 2 and l.split()[1] == "0"]
    cut = empty[-1] if empty else None
    if cut is not None:
        open(os.path.join(d, "cut.lrat"), "w").write("\n".join(lines[:cut]) + "\n")
        rc5, out5 = run_tool([LRATCHECK, os.path.join(d, "php.cnf"), os.path.join(d, "cut.lrat")], lg)
    else:
        rc5, out5 = None, ""
    res["cut_line"], res["cut_rc"], res["cut_verified"] = cut, rc5, verified(out5)
    write_dimacs(os.path.join(d, "sat.cnf"), php(5, 5))
    rc4, out4 = run_tool([CADICAL, "-q", os.path.join(d, "sat.cnf")], lg)
    res["sat_rc"], res["sat_witness"] = rc4, any(l.startswith("v ") for l in out4.splitlines())
    res["ok"] = (res["unsat_rc"] == 20 and res["check_verified"] and res["check_rc"] == 0 and bad is not None and not res["bad_verified"]
                 and res["bad_rejected"] and cut is not None and not res["cut_verified"] and res["sat_rc"] == 10 and res["sat_witness"])
    atomic_json(os.path.join(CERT, outname), res)
    print(json.dumps(res))
    return 0 if res["ok"] else 1


# ---------------------------------------------------------------------------------------------------- the pool
class Pool:
    def __init__(self):
        os.makedirs(WORK, exist_ok=True); os.makedirs(PROOFS, exist_ok=True)
        self.resf = os.path.join(CERT, "xcert.jsonl")
        self.records = [json.loads(l) for l in open(self.resf)] if os.path.exists(self.resf) else []
        self.last = {}
        for r in self.records:
            self.last[r["job"]] = r
        base = sum(r.get("cpu_s", 0) for r in self.records)
        cpuf = os.path.join(CERT, "cpu.json")
        if os.path.exists(cpuf):                            # CPU of steps lost in a crash stays counted
            base = max(base, json.load(open(cpuf))["cpu_s"])
        self.spent = base
        self.jobs = []
        self.halt = None
        self.tools = None
        self.t_close = 0.0
        self.t_progress = time.time()                      # the last start or end of a job (stall detection)
        self.stall_alerted = False
        self.other_last = None
        self.mem_low = False
        self.t_scan = self.t_digest = self.t_cpu = self.t_disk = 0.0
        self.queue = []
        self.manifest = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
        self.roles = self.manifest.get("roles", {})
        self.cache = {}

    # ------------------------------------------------------------------ files of the driver
    def flag(self, name):
        return os.path.exists(os.path.join(CERT, name))

    def pool_limit(self):
        try:
            return int(open(os.path.join(CERT, "pool_limit")).read().strip())
        except (OSError, ValueError):
            return 8

    def cap_s(self):
        try:
            return float(json.load(open(os.path.join(CERT, "cap.json")))["cap_h"]) * H
        except (OSError, ValueError, KeyError):
            return None

    def other_used_s(self):
        try:
            o = json.load(open(os.path.join(CERT, "other_used.json")))
            return o["cpu_s"] if time.time() - o["at"] < H else None
        except (OSError, ValueError, KeyError):
            return None

    def sec7_limit_s(self):
        try:
            o = json.load(open(os.path.join(CERT, "sec7.json")))
            return float(o["limit_h"]) * H if time.time() - o["at"] < 2 * H else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def cpu_now(self):
        P = _procs()
        return self.spent + sum(j["step"].live_cpu(P) for j in self.jobs if j.get("step"))

    def context(self):
        """The admission terms of one round: the cap files and the CPU, in total and by mode (one /proc scan)."""
        P = _procs()
        live = {}
        for j in self.jobs:
            if j.get("step"):
                live[j["mode"]] = live.get(j["mode"], 0.0) + j["step"].live_cpu(P)
        spent = {}
        for r in self.records:
            spent[r["mode"]] = spent.get(r["mode"], 0.0) + (r.get("cpu_s") or 0)
        other = self.other_used_s()
        if other is not None:
            self.other_last = other
        return dict(cap=self.cap_s(), other=other, other_kill=other if other is not None else self.other_last, sec7=self.sec7_limit_s(),
                    cpu=self.spent + sum(live.values()), mode={m: spent.get(m, 0.0) + live.get(m, 0.0) for m in set(spent) | set(live)})

    def alert(self, kind, text):
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        open(os.path.join(CERT, "ALERT_%s_%s" % (stamp, kind)), "w").write(text + "\n")

    def do_halt(self, reason):
        if self.halt:
            return
        self.halt = reason
        open(os.path.join(CERT, "POOL_HALT"), "w").write(reason + "\n")
        self.alert("HALT", reason)
        for j in list(self.jobs):
            self.kill_job(j, "halt")

    # ------------------------------------------------------------------ jobs
    def source_jobs(self):
        """Jobs in priority order: E21 pending rows by block, then tail retries, then Section 7 (audit, Phase 17's and Phase
        20's closures) after SECTION7_GO."""
        main, tail, sec7 = [], [], []
        for q in ORDER:
            qd = os.path.join(QROOT, q)
            if not os.path.isdir(qd):
                continue
            hdrs, by = self.rows_of(qd)
            budget, scheme = (hdrs[0].get("budget"), hdrs[0].get("scheme")) if hdrs else (None, None)
            for F, (r, h) in by.items():                       # file order
                if r.get("reason") == "certificate_pending" and r.get("status_if_certified") == "ALL_REFUTED":
                    main.append(self.job(q, F, r, h, "pending", budget, scheme))
        if self.flag("SECTION7_GO"):
            for q in ORDER:
                qd = os.path.join(QROOT, q)
                if not os.path.isdir(qd):
                    continue
                hdrs, by = self.rows_of(qd)
                budget, scheme = (hdrs[0].get("budget"), hdrs[0].get("scheme")) if hdrs else (None, None)
                for F, (r, h) in sorted(by.items()):
                    if r.get("status") == "UNSAT" and not r.get("trivial") and int(hashlib.sha256(key(F).encode()).hexdigest(), 16) % AUDIT_MOD == 0:
                        sec7.append(self.job(q, F, r, h, "audit", budget, scheme))
            for base, names, need in ((P17D, E17_C, None), (P20D, E20_C, "P20_ENDED")):
                if need and not self.flag(need):
                    continue
                for q in names:
                    qd = os.path.join(base, q)
                    if not os.path.isdir(qd):
                        continue
                    hdrs, by = self.rows_of(qd)
                    budget, scheme = (hdrs[0].get("budget"), hdrs[0].get("scheme")) if hdrs else (None, None)
                    for F, (r, h) in sorted(by.items()):
                        if r.get("status") not in ("UNSAT", "ALL_REFUTED") or not (r.get("cores") or 0) or r.get("cap_reason") is not None:
                            continue
                        if base == P20D:                   # Phase 20's second-solver or cegar class (summarize20.classes_of)
                            cg = r.get("cegar_s")
                            after = (r.get("wall_s") or 0) - (cg or 0) if cg is not None else None
                            if not ((after is not None and after > 3600) or (cg or 0) > 6000):
                                continue
                        sec7.append(self.job(q, F, r, h, "closure", budget, scheme, src=base))
        out = []
        for j in main + sec7:
            last = self.last.get(j["id"])
            if last is None:
                out.append(j)
            elif last["outcome"] in ("limit", "crash", "disk", "rejected") and last["attempt"] == 1:
                tail.append(dict(j, attempt=2, pass_="tail", prev=last))
            elif last["outcome"] == "halt":                # killed by a pool halt: the same attempt again once the halt is cleared
                first = next((r for r in self.records if r["job"] == j["id"] and r["attempt"] == 1 and r["outcome"] != "halt"), None)
                again = dict(j, attempt=last["attempt"], pass_=last["pass_"], prev=first) if last["attempt"] == 2 else dict(j)
                (tail if last["attempt"] == 2 else out).append(again)
        prio = [j for j in out if j["mode"] == "pending"] + tail + [j for j in out if j["mode"] != "pending"]
        return prio

    def rows_of(self, qd):
        st = tuple((n, os.path.getsize(os.path.join(qd, n))) for n in sorted(os.listdir(qd)) if n.startswith("shard_"))
        c = self.cache.get(qd)
        if c and c[0] == st:
            return c[1]
        v = final_rows(qd)
        self.cache[qd] = (st, v)
        return v

    def job(self, q, F, r, h, mode, budget, scheme, src=None):
        jid = "%s:%s:%s:%s" % (mode, q, key(F), h[:16])
        return dict(id=jid, q=q, F=list(F), row_sha=h, mode=mode, budget=budget, scheme=scheme, attempt=1, pass_="main",
                    src=os.path.relpath(src, HERE) if src else os.path.relpath(QROOT, HERE), row=r,
                    control=q == "E21_CTL")

    # ------------------------------------------------------------------ admission
    def reservations(self):
        return sum(LIMITS[j["pass_"]]["proof"] for j in self.jobs)

    def proof_sizes(self):
        return sum(os.path.getsize(j["proof"]) for j in self.jobs if os.path.exists(j["proof"]))

    def capped(self, j, c):
        """A cap keeps the job back: Section 4's (used + the most one more job can use in its pass > cap) or, for the audit
        and the closures, Section 7's limit and caps."""
        if c["cap"] is None or c["other"] is None:
            return False                                   # the driver's files are missing or stale: no job starts, no cap
        need = (JOB_TAIL_H if j["pass_"] == "tail" else JOB_MAIN_H) * H
        if c["other"] + c["cpu"] + need > c["cap"]:
            return True
        if j["mode"] in SEC7_CAP_H:
            if c["sec7"] is not None and c["other"] + c["cpu"] + need > c["sec7"]:
                return True
            if c["mode"].get(j["mode"], 0.0) + need > SEC7_CAP_H[j["mode"]] * H:
                return True
        return False

    def may_start(self, j, c):
        if c["cap"] is None or c["other"] is None or self.capped(j, c):
            return False
        if j["mode"] in SEC7_CAP_H and c["sec7"] is None:
            return False
        if j["pass_"] == "tail" and sum(1 for x in self.jobs if x["pass_"] == "tail") >= TAIL_MAX:
            return False
        lim = LIMITS[j["pass_"]]["proof"]
        if self.reservations() + lim > RESERVE_MAX:
            return False
        return free_bytes(PROOFS) - (self.reservations() - self.proof_sizes()) - lim >= FREE_MIN

    def admit(self, c):
        """Queued jobs start in priority order while the pool limit, the count (our processes + 1 <= 96) and memory allow; a
        job that a cap, the tail limit or the disk keeps back is passed over."""
        if self.halt or self.flag("STOP") or self.mem_low or c["cap"] is None or c["other"] is None:
            if not self.mem_low:
                self.t_progress = time.time()                  # a STOP, a halt or the driver's files missing or stale: not a stall
            return
        for j in list(self.queue):
            if len(self.jobs) >= self.pool_limit() or our_processes() + 1 > MAXPROCS:
                if not self.jobs:
                    self.t_progress = time.time()              # the count keeps the queue back: a wait, not a stall
                return
            if self.may_start(j, c):
                self.queue.remove(j)
                self.start(j)

    def stall_state(self, c, now):
        """(queued jobs a cap keeps back, stalled): stalled when no job runs, a queued job no cap keeps back waits, and no job
        has started or ended for 1 h (admit restarts the clock while the count keeps the queue back)."""
        capb = sum(1 for j in self.queue if self.capped(j, c))
        held = sum(1 for j in self.queue if self.capped(j, c) or (j["mode"] in SEC7_CAP_H and c["sec7"] is None))   # a cap, or the
        return capb, bool(not self.jobs and self.queue and held < len(self.queue) and now - self.t_progress > H)   # driver's sec7.json

    def not_started(self, j):
        """At END, a queued job that a cap keeps back while no job runs: recorded with outcome cap (not certified)."""
        rec = dict(job=j["id"], q=j["q"], key=key(j["F"]), freed=j["F"], row_sha256=j["row_sha"], mode=j["mode"], src=j["src"],
                   control=j["control"], attempt=j["attempt"], pass_=j["pass_"], outcome="cap", answer=None, check=None, cpu_s=0.0,
                   steps=[], rss_kb={}, proof_size=None, proof_kept=False, proof=None, dir=None, reused_dimacs=False, build={},
                   build_ok=False, tools=self.tools, code21=CODE21, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   note="not started: a cap keeps it back")
        append(self.resf, rec)
        self.records.append(rec); self.last[j["id"]] = rec
        self.t_close = time.time()

    def start(self, j):
        d = os.path.join(WORK, j["q"], key(j["F"]).replace(",", "_"), "%s_a%d" % (j["mode"], j["attempt"]))
        os.makedirs(d, exist_ok=True)
        j.update(dir=d, log=[], cpu=0.0, rss={}, t0=time.time(),
                 proof=os.path.join(PROOFS, "xcore_%s_%s_%s_a%d.lrat" % (j["q"], key(j["F"]).replace(",", "_"), j["mode"], j["attempt"])))
        jf = os.path.join(d, "job.json")
        jd = {k: j[k] for k in ("id", "q", "row_sha", "mode", "budget", "scheme", "attempt", "src", "row")}
        jd["freed"] = j["F"]
        atomic_json(jf, jd)
        j["jobf"] = jf
        self.jobs.append(j)
        self.t_progress = time.time()
        prev = j.get("prev") or {}
        pd = prev.get("dir")
        if j["attempt"] == 2 and prev.get("build_ok") and pd and os.path.exists(os.path.join(pd, "formula.cnf.gz")):
            with gzip.open(os.path.join(pd, "formula.cnf.gz"), "rb") as fi, open(os.path.join(d, "formula.cnf"), "wb") as fo:
                fo.write(fi.read())                         # the tail pass reuses the kept DIMACS file
            if sha(os.path.join(d, "formula.cnf")) == prev["build"]["dimacs_sha256"]:
                open(os.path.join(d, "build.json"), "w").write(open(os.path.join(pd, "build.json")).read())
                j["build"] = json.load(open(os.path.join(d, "build.json")))
                j["reused_dimacs"] = True
                self.step(j, "solve")
                return
        self.step(j, "xcore_build")

    def step(self, j, name):
        lim = LIMITS[j["pass_"]]
        d = j["dir"]
        if name == "xcore_build":
            argv, cpu, mem = [sys.executable, os.path.abspath(__file__), "xcore_build", j["jobf"]], 2 * H, lim["mem"]
        elif name == "solve":
            argv, cpu, mem = [CADICAL, "--lrat=true", "--binary=false", "-q", os.path.join(d, "formula.cnf"), j["proof"]], lim["solve"], lim["mem"]
        elif name == "check":
            argv, cpu, mem = [LRATCHECK, os.path.join(d, "formula.cnf"), j["proof"]], lim["check"], lim["mem"]
        elif name == "digest":
            argv, cpu, mem = ["sha256sum", j["proof"]], 4 * H, None
        elif name == "xcore_decode":                       # no address-space limit: r14x's R17 and pattern-solver children set
            argv, cpu, mem = [sys.executable, os.path.abspath(__file__), "xcore_decode", j["jobf"]], 2 * H, None   # their own (32 GB)
        j["name"] = name
        j["step"] = Step(argv, os.path.join(d, name + ".log"), cpu, mem, cwd=HERE)

    def kill_job(self, j, outcome):
        s = j.get("step")
        if s is not None and s.rc is None:
            s.kill(); s.reap()
            self.account(j, killed=True)
        self.close(j, outcome)

    def account(self, j, killed=False):
        s = j["step"]
        j["cpu"] += s.cpu; self.spent += s.cpu
        j["rss"][j["name"]] = s.rss
        j["log"].append(dict(step=j["name"], rc=s.rc, signal=s.sig, cpu_s=round(s.cpu, 1), wall_s=round(time.time() - s.t0, 1),
                             rss_kb=s.rss, killed=killed))

    def close(self, j, outcome, **kw):
        size = os.path.getsize(j["proof"]) if os.path.exists(j["proof"]) else kw.pop("proof_size", None)
        keep = outcome == "rejected" and sum(1 for r in self.records if r.get("proof_kept")) < 2
        if os.path.exists(j["proof"]) and not keep:
            os.remove(j["proof"])
        fp = os.path.join(j["dir"], "formula.cnf")
        if os.path.exists(fp):                              # the DIMACS file is kept compressed
            with open(fp, "rb") as fi, gzip.open(fp + ".gz", "wb") as fo:
                fo.write(fi.read())
            os.remove(fp)
        b = j.get("build") or {}
        rec = dict(job=j["id"], q=j["q"], key=key(j["F"]), freed=j["F"], row_sha256=j["row_sha"], mode=j["mode"], src=j["src"],
                   control=j["control"], attempt=j["attempt"], pass_=j["pass_"], outcome=outcome, answer=kw.pop("answer", None),
                   check=kw.pop("check", None), cpu_s=round(j["cpu"], 1), steps=j["log"], rss_kb=j["rss"],
                   proof_size=size, proof_kept=keep and os.path.exists(j["proof"]), proof=j["proof"], dir=j["dir"],
                   reused_dimacs=bool(j.get("reused_dimacs")),
                   build={k: b.get(k) for k in ("vars", "clauses", "captured_digest", "own_digest", "readback_digest", "dimacs_sha256",
                                                "rebuild_equal", "cores", "residual", "ok")},
                   build_ok=bool(b.get("ok")), tools=self.tools, code21=CODE21, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **kw)
        if j["mode"] == "audit":                           # Section 7: r = (solve + check CPU) / the row's CPU
            sc = sum(s["cpu_s"] for s in j["log"] if s["step"] in ("solve", "check"))
            rc_ = (j.get("row") or {}).get("cpu_s") or 0
            rec["audit_r"] = round(sc / rc_, 3) if rc_ else None
        append(self.resf, rec)
        self.records.append(rec); self.last[j["id"]] = rec
        self.t_close = self.t_progress = time.time()
        if j in self.jobs:
            self.jobs.remove(j)
        self.after_record(rec)

    def after_record(self, rec):
        """Section 5's faults."""
        if rec["outcome"] == "sat":
            self.do_halt("sat outcome on %s (decode: %s)" % (rec["job"], rec.get("decode", {}).get("verdict")))
        elif rec["outcome"] == "construction":
            self.do_halt("construction error on " + rec["job"])
        elif rec["outcome"] == "checked" and rec["attempt"] == 2:
            first = next((r for r in self.records if r["job"] == rec["job"] and r["attempt"] == 1 and r["outcome"] != "halt"), None)
            if first and first["outcome"] == "rejected":
                if first.get("proof_sha256") and first.get("proof_sha256") == rec.get("proof_sha256"):
                    self.do_halt("the checker gave two verdicts on the same proof bytes: " + rec["job"])
                else:
                    self.alert("REJECTED_THEN_CHECKED", rec["job"] + " (different proof SHA-256)")
        elif rec["outcome"] == "rejected":
            self.alert("REJECTED", rec["job"])
            final = [r for r in self.records if r["outcome"] == "rejected" and r["attempt"] == 2]
            if rec["control"] or len({r["job"] for r in final}) >= 2:
                self.do_halt("rejected proof: " + rec["job"])

    # ------------------------------------------------------------------ the loop
    def advance(self, j):
        s, d, name = j["step"], j["dir"], j["name"]
        lim = LIMITS[j["pass_"]]
        if name == "solve" and s.rc is None and os.path.exists(j["proof"]) and os.path.getsize(j["proof"]) > lim["proof"]:
            s.kill(); j["proof_killed"] = True
        if s.poll() is None:
            return
        self.account(j)
        if name == "xcore_build":
            b = json.load(open(os.path.join(d, "build.json"))) if os.path.exists(os.path.join(d, "build.json")) else None
            j["build"] = b
            if s.rc == 3 or (b is not None and not b.get("ok")):
                self.close(j, "construction")
            elif s.rc != 0 or b is None:
                self.close(j, "crash", note="build rc %s signal %s" % (s.rc, s.sig))
            else:
                self.step(j, "solve")
        elif name == "solve":
            if s.rc == 20 and os.path.exists(j["proof"]) and os.path.getsize(j["proof"]) > lim["proof"]:
                self.close(j, "limit", limit="proof", answer="UNSAT", note="the finished proof exceeds the proof limit")
            elif s.rc == 20:
                self.step(j, "check")
            elif s.rc == 10:                                  # satisfiable: a fault (Section 5); the model's pattern is decided
                self.step(j, "xcore_decode")
            elif j.get("disk_killed"):
                self.close(j, "disk", note="solve rc %s signal %s" % (s.rc, s.sig))
            else:
                why = "proof" if j.get("proof_killed") else "solve" if s.sig == signal.SIGXCPU else "memory_or_failure"
                self.close(j, "limit", limit=why, note="solve rc %s signal %s" % (s.rc, s.sig))
        elif name == "xcore_decode":
            dec = json.load(open(os.path.join(d, "decode.json"))) if os.path.exists(os.path.join(d, "decode.json")) else {"verdict": "decode failed"}
            self.close(j, "sat", answer="SAT", decode=dec)
        elif name == "check":
            text = open(os.path.join(d, "check.log")).read()
            if verified(text) and s.rc == 0:
                j["check"] = "verified"
                self.step(j, "digest")
            elif rejected(text) and s.sig is None:
                j["check"] = "rejected"
                self.step(j, "digest")
            elif s.sig in (signal.SIGXCPU, signal.SIGKILL):
                self.close(j, "limit", limit="check", answer="UNSAT", check="time-out or memory", check_tail=text[-2000:])
            else:
                self.close(j, "crash", answer="UNSAT", check="checker failure (rc %s, signal %s)" % (s.rc, s.sig), check_tail=text[-2000:])
        elif name == "digest":
            txt = open(os.path.join(d, "digest.log")).read().split()
            chk = j["check"]
            self.close(j, "checked" if chk == "verified" else "rejected", answer="UNSAT", check=chk, proof_sha256=txt[0] if txt else None,
                       check_tail=open(os.path.join(d, "check.log")).read()[-2000:])

    def watchdog(self):
        if time.time() - self.t_disk < 60:
            return
        self.t_disk = time.time()
        if free_bytes(PROOFS) < FREE_KILL:
            sol = [j for j in self.jobs if j.get("name") == "solve" and j["step"].rc is None]
            if sol:
                j = max(sol, key=lambda x: x["step"].t0)
                j["disk_killed"] = True
                j["step"].kill()
        m = mem_available_gib()
        if m < MEM_STOP and not self.mem_low:
            self.mem_low = True; self.alert("MEMORY", "MemAvailable %.0f GiB" % m)
        elif m > MEM_RESUME:
            self.mem_low = False

    def digests_ok(self):
        st = json.load(open(os.path.join(CERT, "selftest.json")))["tools"]
        now = {os.path.basename(t): (sha(t) if os.path.isfile(t) else None) for t in (CADICAL, LRATCHECK)}
        if now != st:
            return "tools differ from cert/selftest.json"
        try:
            c = subprocess.run([sys.executable, os.path.join(CORES, "r14c.py"), "code_sha"], capture_output=True, text=True, cwd=CORES,
                               timeout=600).stdout.strip()
        except Exception as e:
            return "code_sha failed: %r" % (e,)
        if c != CODE21:
            return "the copy's code SHA-256 is %s, not %s" % (c, CODE21)
        pin = os.path.join(HERE, "pinned21.sha256")             # after the pin: every pinned file
        if os.path.exists(pin):
            for line in open(pin):
                h, p = line.rstrip("\n").split("  ", 1)
                q = os.path.join(HERE, p)
                if not os.path.isfile(q) or sha(q) != h:
                    return "a file differs from pinned21.sha256: " + p
        return None

    def orphans(self):
        """At start: processes naming the proof folder are killed; proof files are then removed."""
        P = _procs(); me = os.getuid()
        marks = (PROOFS.rstrip("/") + "/", WORK.rstrip("/") + "/")    # the proof folder and the work folder (xcore_build, xcore_decode)
        other = []
        for p, v in P.items():
            if v[2] == me and any(m in v[3] for m in marks) and p != os.getpid():
                a0 = os.path.basename(v[3].split()[0]) if v[3].split() else ""
                step = a0 in ("cadical", "lrat-check", "sha256sum") or "cert21.py xcore_" in v[3]
                print("start-up kill: pid %d (%s): %s" % (p, "step program" if step else "OTHER PROGRAM", v[3][:300]), flush=True)
                if not step:
                    other.append("%d %s" % (p, v[3][:300]))
                try:
                    os.kill(p, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        if other:
            self.alert("ORPHANS", "the start-up kill ended programs other than the pool's steps:\n" + "\n".join(other))
        time.sleep(1)
        kept = {r.get("proof") for r in self.records if r.get("proof_kept")}
        for f in glob.glob(os.path.join(PROOFS, "xcore_*.lrat")):
            if f not in kept:
                os.remove(f)

    def run(self):
        import fcntl
        self.lockf = open(os.path.join(CERT, "pool.lock"), "w")     # one pool per cert folder
        try:
            fcntl.flock(self.lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("another pool runs on " + CERT)
            return 4
        rc = selftest("selftest_run.json")
        self.tools = json.load(open(os.path.join(CERT, "selftest_run.json")))["tools"]
        bad = None if rc == 0 else "tool self-test failed"
        bad = bad or self.digests_ok()
        if bad:
            self.do_halt(bad)
            return 5
        self.orphans()
        self.t_digest = time.time()
        while True:
            now = time.time()
            if self.halt:
                return 5
            c = self.context()                             # the kills use the last known other_used (a stale file still kills)
            if c["cap"] is not None and c["other_kill"] is not None and c["other_kill"] + c["cpu"] >= c["cap"]:
                for j in list(self.jobs):
                    self.kill_job(j, "cap")
            for j in list(self.jobs):                      # Section 7's limit and caps
                if j["mode"] in SEC7_CAP_H and (c["mode"].get(j["mode"], 0.0) >= SEC7_CAP_H[j["mode"]] * H or (
                        c["sec7"] is not None and c["other_kill"] is not None and c["other_kill"] + c["cpu"] >= c["sec7"])):
                    self.kill_job(j, "cap")
            if now - self.t_digest > H:
                self.t_digest = now
                bad = self.digests_ok()
                if bad:
                    self.do_halt(bad); return 5
            self.watchdog()
            if now - self.t_scan > 30:
                self.t_scan = now
                running = {j["id"] for j in self.jobs}
                self.queue = [j for j in self.source_jobs() if j["id"] not in running]
            c = self.context()
            self.admit(c)
            for j in list(self.jobs):
                if j in self.jobs and j.get("step") is not None:
                    self.advance(j)
            if now - self.t_cpu > 60:
                self.t_cpu = now
                c = self.context()
                atomic_json(os.path.join(CERT, "cpu.json"), dict(cpu_s=round(c["cpu"], 1), at=now))
                capb, stalled = self.stall_state(c, now)
                if stalled and not self.stall_alerted:             # no job ran for 1 h while jobs wait for disk or memory
                    self.alert("STALLED", "no job for 1 h; %d queued, %d of them kept back by a cap; mem_low %s; free %.0f GB"
                               % (len(self.queue), capb, self.mem_low, free_bytes(PROOFS) / GB))
                self.stall_alerted = stalled
                atomic_json(os.path.join(CERT, "state.json"), dict(at=now, running=[dict(job=j["id"], step=j.get("name"), pass_=j["pass_"]) for j in self.jobs],
                                                                   queued=len(self.queue), cap_blocked=capb, stalled=stalled,
                                                                   reservations=self.reservations(), pool_limit=self.pool_limit(),
                                                                   mem_low=self.mem_low, cpu_by_mode={k: round(v, 1) for k, v in c["mode"].items()}))
            if self.flag("END") and not self.jobs:
                if self.t_scan <= self.t_close:            # a job ended after the last scan: scan again (a tail retry)
                    self.t_scan = 0.0
                else:
                    c = self.context()
                    if all(self.capped(j, c) for j in self.queue):
                        for j in list(self.queue):
                            self.not_started(j)
                        self.queue = []
                        atomic_json(os.path.join(CERT, "cpu.json"), dict(cpu_s=round(self.cpu_now(), 1), at=time.time()))
                        atomic_json(os.path.join(CERT, "POOL_DONE"), dict(at=time.time(), records=len(self.records)))   # the normal end
                        return 0
            if self.flag("STOP") and not self.jobs:
                atomic_json(os.path.join(CERT, "cpu.json"), dict(cpu_s=round(self.cpu_now(), 1), at=time.time()))
                return 0
            time.sleep(POLL)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "selftest":
        sys.exit(selftest(a[2] if len(a) > 2 else "selftest.json"))
    if a[1] == "pool":
        sys.exit(Pool().run())
    if a[1] == "xcore_build":
        sys.exit(step_build(a[2]))
    if a[1] == "xcore_decode":
        sys.exit(step_decode(a[2]))
    sys.exit("usage: see the docstring")
