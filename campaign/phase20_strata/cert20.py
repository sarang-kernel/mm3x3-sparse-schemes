"""cert20.py -- the certificate pilot of Phase 20 (PREREG_phase20.md Section 10; unscored, beside the phase).

Whether a proof of the core-closed formula, checked independently, can replace the glucose4 re-solve where that re-solve
times out.  It certifies only that formula (cnf_x without the redundant clauses, the core clauses and the residual no-goods
of a cegar run), not the pattern enumeration or the core construction.

Usage (from campaign/phase20_strata):
  python cert20.py plan P17D        cert/plan.json: V1's 7 undecided sets; 10 closed Phase 17 sets (5 random with seed 224, 5
                                    with the longest time after the cegar step); 3 SAT controls (the first 3 random controls);
                                    the order of Section 10.
  python cert20.py selftest         the tools on small formulas: a pigeonhole formula is UNSAT with a verified LRAT proof, the
                                    same proof with one hint changed is not verified, a satisfiable formula is SAT.
  python cert20.py run              the pilot: selftest, then the plan with at most 4 sets at a time; writes cert/results.jsonl,
                                    cert/cpu.json (CPU so far, running steps included, every minute), cert/pilot20.json and
                                    cert/ENDED.  Exit 0.
  python cert20.py evaluate         the outcome of cert/results.jsonl by Section 10's criterion (printed).
  python cert20.py cegar KEY        internal step: the cegar child of ../phase20_cert (r14c.run_child_c with the raised
                                    limits) -> cert/work/KEY/cegar.json
  python cert20.py build KEY [--sat] internal step: DIMACS of core_nogoods.second_solver's formula for that cegar output
                                    (formula.cnf) with its clause digest checked against the clauses second_solver passes to
                                    its solver class (captured by a wrapper); with --sat the formula of cnf_x alone (sat.cnf).
Per set: cegar, build, solve (CaDiCaL with LRAT output, CPU limit 24 h, proof killed above 300 GB), check (lrat-check of the
drat-trim repository, CPU limit 48 h), proof digest and deletion (its SHA-256, size and the checker log are kept).  At most 4
sets at a time (one process each, so at most 8 of our processes with the waiting step processes), at most 600 CPU-h (then
the running steps are killed and no set starts), proofs on /ephemeral/sarang/p20cert (at most 2 TB with the running ones).
Criterion: pass if every control run is UNSAT with a checked proof, every SAT control is SAT, and at least 5 of V1's 7 sets
are UNSAT with a checked proof, with at least the first 3 controls and the 3 SAT controls completed; fail if a control is
SAT, a SAT control is UNSAT, a proof is rejected, or fewer than 5 of V1's sets can still pass; any other outcome is
inconclusive.  Precedence: fail, then pass, then inconclusive.
"""
import glob, hashlib, json, os, random, resource, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.environ.get("P20_CERT_DIR") or os.path.join(HERE, "cert")     # P20_CERT_DIR: t20_cert.py's scratch folders only
WORK = os.path.join(CERT, "work")
COPY = os.path.join(HERE, "..", "phase20_cert")
PROOFS = os.environ.get("P20_PROOFS", "/ephemeral/sarang/p20cert")
TOOLS = os.environ.get("P20_TOOLS", "/ephemeral/sarang/p20tools/bin")
CADICAL, LRATCHECK = os.path.join(TOOLS, "cadical"), os.path.join(TOOLS, "lrat-check")
SEED, BUDGET = 224, 137
CAP_H = float(os.environ.get("P20_CERT_CAP_H", "600"))
SOLVE_CPU, CHECK_CPU = int(os.environ.get("P20_SOLVE_CPU", "86400")), int(os.environ.get("P20_CHECK_CPU", "172800"))
PROOF_MAX, DISK_MAX = float(os.environ.get("P20_PROOF_MAX", "3e11")), float(os.environ.get("P20_DISK_MAX", "2e12"))
MAXJOBS, POLL = 4, float(os.environ.get("P20_CERT_POLL", "10"))
MAXPROCS = 96                                                # our compute processes on the node (the driver's count)
BUILD_WALL = 7200
E17_C = ["E17_T"] + ["E17_S%d" % s for s in range(27, 38)]


def key(F):
    return ",".join(map(str, F))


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


def instrument():
    sys.path.insert(0, os.path.realpath(COPY))
    import r14c as RC
    RC.install()
    return RC, RC.X, RC.CN


# ---------------------------------------------------------------------------------------------------- plan
def plan(p17d):
    sys.path.insert(0, os.path.join(HERE, "..", "phase17_cores"))
    import summarize14 as S14
    v1 = sorted(F for F, r in S14.final_rows(os.path.join(p17d, "E17_V1"))[1].items() if r["status"] == "UNDECIDED")
    assert len(v1) == 7, len(v1)
    closed = {}
    for n in E17_C:
        q = os.path.join(p17d, n)
        if not glob.glob(os.path.join(q, "shard_*.jsonl")):
            continue
        for F, r in S14.final_rows(q)[1].items():
            if r["status"] in ("UNSAT", "ALL_REFUTED") and r.get("cap_reason") is None and (r.get("cores") or 0) > 0:
                closed[F] = (n, r["status"], (r.get("wall_s") or 0) - (r.get("cegar_s") or 0))   # closures with core clauses
    assert len(closed) == 120, len(closed)                  # all 120 Phase 17 closures have cores
    rnd = random.Random(SEED).sample(sorted(closed), 5)
    longest = sorted((F for F in closed if F not in rnd), key=lambda F: -closed[F][2])[:5]
    entry = lambda F, role: dict(key=key(F), freed=list(F), role=role, phase17=closed.get(F, (None, None))[:2] if F in closed else None)
    order = ([entry(F, "control") for F in rnd[:3]] + [entry(F, "sat_control") for F in rnd[:3]] + [entry(F, "v1") for F in v1]
             + [entry(F, "control") for F in rnd[3:] + longest])
    os.makedirs(CERT, exist_ok=True)
    out = dict(seed=SEED, budget=BUDGET, order=order, random_controls=[key(F) for F in rnd], longest_controls=[key(F) for F in longest],
               v1=[key(F) for F in v1])
    json.dump(out, open(os.path.join(CERT, "plan.json"), "w"), indent=1)
    print(json.dumps(dict(sets=len(order), v1=len(v1), controls=10, sat_controls=3)))
    return 0


# ---------------------------------------------------------------------------------------------------- internal steps
def step_cegar(k):
    RC, X, CN = instrument()
    F = [int(x) for x in k.split(",")]
    R = X.load_txt(X.SCHEMES["R"])
    e, why = RC.run_child_c("cegar", {"s": X.masks(R), "freed": F, "budget": BUDGET, "cap": 5000, "time_limit": RC.CEGAR_TIME_LIMIT,
                                      "cert_limit": RC.CERT_LIMIT, "cert_end": RC.CERT_END, "max_patterns": RC.MAX_PATTERNS},
                            RC.CEGAR_TIMEOUT)
    d = os.path.join(WORK, k); os.makedirs(d, exist_ok=True)
    out = dict(why=why, state=(e or {}).get("state"), cores=(e or {}).get("cores", []), residual=(e or {}).get("residual", []),
               seconds=(e or {}).get("seconds"), child_cpu_s=(e or {}).get("child_cpu_s"), code_sha256=X.code_sha() if hasattr(X, "code_sha") else None,
               limits=dict(CEGAR_TIME_LIMIT=RC.CEGAR_TIME_LIMIT, CERT_LIMIT=RC.CERT_LIMIT, CERT_END=RC.CERT_END, CEGAR_TIMEOUT=RC.CEGAR_TIMEOUT))
    json.dump(out, open(os.path.join(d, "cegar.json.part"), "w"))
    os.replace(os.path.join(d, "cegar.json.part"), os.path.join(d, "cegar.json"))
    return 0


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


def step_build(k, sat=False):
    RC, X, CN = instrument()
    F = [int(x) for x in k.split(",")]
    R = X.load_txt(X.SCHEMES["R"])
    s = json.loads(json.dumps(X.masks(R)))                  # as the xcore child receives it
    d = os.path.join(WORK, k); os.makedirs(d, exist_ok=True)
    if sat:
        cl, y, _ = X.cnf_x(s, F, BUDGET, lex=True, redundant=False)
        assert cl is not None, "trivial set"
        nv = write_dimacs(os.path.join(d, "sat.cnf"), cl)
        json.dump(dict(vars=nv, clauses=len(cl), digest=clause_digest(cl), dimacs_sha256=sha(os.path.join(d, "sat.cnf"))),
                  open(os.path.join(d, "build_sat.json"), "w"))
        return 0
    e = json.load(open(os.path.join(d, "cegar.json")))
    cores, residual = e["cores"], [[list(r) for r in b] for b in e["residual"]]
    cl, y, _ = X.cnf_x(s, F, BUDGET, lex=True, redundant=False)    # second_solver's construction
    assert cl is not None, "trivial set"
    top = [CN.maxvar(cl)]

    def newvar():
        top[0] += 1
        return top[0]
    extra = []
    for c in cores:
        bits = [[int(ch) for ch in row] for row in c["freed_rows"]]
        clause, ex = CN.core_clause([tuple(x) for x in c["cells"]], y, bits, newvar)
        extra += ex + [clause]
    for bits in residual:
        extra.append(X.nogood(y, bits))
    mine = cl + extra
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
        CN.second_solver(s, F, BUDGET, cores, residual)
    except _Captured:
        pass
    finally:
        CN.Solver = saved
    dm, dc = clause_digest(mine), clause_digest(cap.get("clauses", []))
    nv = write_dimacs(os.path.join(d, "formula.cnf"), mine)
    out = dict(vars=nv, clauses=len(mine), core_clauses=len(cores), residual=len(residual), digest=dm, captured_digest=dc,
               captured_solver=cap.get("name"), digest_equal=dm == dc, dimacs_sha256=sha(os.path.join(d, "formula.cnf")))
    json.dump(out, open(os.path.join(d, "build.json"), "w"))
    return 0 if dm == dc else 3


# ---------------------------------------------------------------------------------------------------- processes and CPU
def _ticks():
    return os.sysconf("SC_CLK_TCK")


def _procs():
    """{pid: (ppid, cpu seconds incl. reaped children (utime+stime+cutime+cstime), uid, command line)} from /proc."""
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
    """The pids of a process and its descendants."""
    P = P if P is not None else _procs()
    kids = {}
    for p, v in P.items():
        kids.setdefault(v[0], []).append(p)
    out, todo = [], [pid]
    while todo:
        p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out


def tree_cpu(pid):
    """CPU seconds of a running process and its descendants (from /proc; reaped grandchildren included via cutime/cstime)."""
    P = _procs()
    return sum(P[p][1] for p in tree(pid, P) if p in P)


OURS = os.environ.get("P20_OURS", "(/data/ruchita-v2/runs/|/ephemeral/sarang/)")
PROGS = (r"(r14x\.py run |r14c\.py (run|cegar|xcore)|cert20\.py (cegar|build)|/fbp[0-9]|bfsdy|exc19|z19\.py|t19\.py|cadical|kissat|"
         r"drat-trim|lrat-check|xcore)")                     # as p20_driver.sh's PROGS


def our_processes():
    """The driver's count (p20_driver.sh procs): our processes whose command line names our trees and a registered
    program, counted once per process-tree root among them."""
    import re
    P = _procs(); me = os.getuid()
    s = {p: v[0] for p, v in P.items() if v[2] == me and re.search(PROGS, v[3]) and re.search(OURS, v[3])}
    return sum(1 for p, pp in s.items() if pp not in s)


class Step:
    """One child process with a CPU limit (RLIMIT_CPU), its own session, and its rusage at exit (os.wait4)."""
    def __init__(self, argv, log, cpu_limit=None, cwd=None):
        def pre():
            os.setsid()
            if cpu_limit:
                resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit + 60))
            os.nice(19 - os.nice(0)) if os.nice(0) < 19 else None
        self.logf = open(log, "w")
        self.p = subprocess.Popen(argv, stdout=self.logf, stderr=subprocess.STDOUT, preexec_fn=pre, cwd=cwd)
        self.t0, self.rc, self.cpu, self.sig = time.time(), None, 0.0, None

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
        self.logf.close()

    def reap(self):
        """Blocking wait (after kill)."""
        if self.rc is None:
            pid, status, ru = os.wait4(self.p.pid, 0)
            self._done(status, ru)
        return self.rc

    def live_cpu(self):
        return self.cpu if self.rc is not None else tree_cpu(self.p.pid)

    def kill(self):
        """SIGKILL to the step's process group and to every descendant (a child in its own session included)."""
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


# ---------------------------------------------------------------------------------------------------- selftest
def php(n, m):
    v = lambda i, j: i * m + j + 1
    cl = [[v(i, j) for j in range(m)] for i in range(n)]
    for j in range(m):
        for a in range(n):
            for b in range(a + 1, n):
                cl.append([-v(a, j), -v(b, j)])
    return cl


def run_tool(argv, cpu=600):
    s = Step(argv, os.path.join(CERT, "selftest.log.part"), cpu)
    while s.poll() is None:
        time.sleep(0.2)
    return s.rc, open(os.path.join(CERT, "selftest.log.part")).read()


def verified(text):
    return any(l.strip() == "c VERIFIED" for l in text.splitlines())


def rejected(text):
    return any(l.strip() == "c NOT VERIFIED" for l in text.splitlines())


def selftest(outname="selftest.json"):
    os.makedirs(CERT, exist_ok=True)
    d = os.path.join(CERT, outname[:-5]); os.makedirs(d, exist_ok=True)
    res = dict(tools={t: (sha(t) if os.path.isfile(t) else None) for t in (CADICAL, LRATCHECK)})
    write_dimacs(os.path.join(d, "php.cnf"), php(6, 5))
    rc, out = run_tool([CADICAL, "--lrat=true", "--binary=false", "-q", os.path.join(d, "php.cnf"), os.path.join(d, "php.lrat")])
    res["unsat_rc"] = rc
    rc2, out2 = run_tool([LRATCHECK, os.path.join(d, "php.cnf"), os.path.join(d, "php.lrat")])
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
    rc3, out3 = run_tool([LRATCHECK, os.path.join(d, "php.cnf"), os.path.join(d, "bad.lrat")])
    res["bad_line"], res["bad_rc"], res["bad_verified"], res["bad_rejected"] = bad, rc3, verified(out3), rejected(out3)
    write_dimacs(os.path.join(d, "sat.cnf"), php(5, 5))
    rc4, out4 = run_tool([CADICAL, "-q", os.path.join(d, "sat.cnf")])
    res["sat_rc"] = rc4
    res["ok"] = (res["unsat_rc"] == 20 and res["check_verified"] and res["check_rc"] == 0 and bad is not None and not res["bad_verified"]
                 and res["bad_rejected"] and res["sat_rc"] == 10)
    json.dump(res, open(os.path.join(CERT, outname), "w"), indent=1)
    print(json.dumps(res))
    return 0 if res["ok"] else 1


# ---------------------------------------------------------------------------------------------------- the pilot
def evaluate(results, order):
    """Section 10's criterion.  fail: a control SAT, a SAT control UNSAT, a proof rejected (the checker's explicit 'c NOT
    VERIFIED' on a normal exit), or fewer than 5 of V1's sets can still pass, where a V1 set that ended SAT or with a
    rejected proof cannot pass, and a set not run or ended inconclusive (cap, disk, build, time-out, proof size, checker
    failure) is not counted against it (Section 10 calls those outcomes inconclusive).  pass: every control run UNSAT with a
    checked proof, every SAT control SAT, at least 5 of V1's 7 sets UNSAT with a checked proof, the first 3 controls and the
    3 SAT controls completed, and no construction error (DIMACS clauses differing from second_solver's, which stops the pilot).
    Otherwise inconclusive.  Precedence: fail, pass, inconclusive.  A V1 set SAT is also listed
    under alerts (a SAT core-closed formula contradicts the cegar step's EXHAUSTED)."""
    last = {}
    for r in results:
        last[(r["key"], r["role"])] = r
    get = lambda e: last.get((e["key"], e["role"]))
    ctrl = [e for e in order if e["role"] == "control"]
    satc = [e for e in order if e["role"] == "sat_control"]
    v1 = [e for e in order if e["role"] == "v1"]
    run_ctrl = [get(e) for e in ctrl if get(e) is not None]
    fail, alerts = [], []
    for r in run_ctrl:
        if r["answer"] == "SAT":
            fail.append("control SAT: " + r["key"])
        if r.get("check") == "rejected":
            fail.append("proof rejected: " + r["key"])
    for e in satc:
        r = get(e)
        if r is not None and r["answer"] == "UNSAT":
            fail.append("SAT control UNSAT: " + e["key"])
    cannot = 0
    for e in v1:
        r = get(e)
        if r is not None and r.get("check") == "rejected":
            fail.append("proof rejected: " + e["key"]); cannot += 1
        elif r is not None and r["answer"] == "SAT":
            alerts.append("V1 set SAT: " + e["key"]); cannot += 1
    v1_pass = sum(1 for e in v1 if (get(e) or {}).get("certified"))
    if len(v1) - cannot < 5:
        fail.append("fewer than 5 of V1's sets can still pass (%d ended SAT or with a rejected proof)" % cannot)
    first3 = all((get(e) or {}).get("certified") for e in ctrl[:3])
    sat3 = all((get(e) or {}).get("answer") == "SAT" for e in satc)
    ctrl_ok = all(r.get("certified") for r in run_ctrl)
    construction = any(str(r.get("outcome", "")).startswith("inconclusive: the DIMACS clauses differ") for r in results)
    outcome = "fail" if fail else ("pass" if (ctrl_ok and first3 and sat3 and v1_pass >= 5 and not construction) else "inconclusive")
    return dict(outcome=outcome, fail=fail, alerts=alerts, construction_error=construction, v1_certified=v1_pass, v1_cannot_pass=cannot,
                v1_not_run=sum(1 for e in v1 if get(e) is None), controls_run=len(run_ctrl),
                controls_certified=sum(1 for r in run_ctrl if r.get("certified")), first3_certified=first3, sat_controls_sat=sat3)


def run():
    os.makedirs(WORK, exist_ok=True); os.makedirs(PROOFS, exist_ok=True)
    order = json.load(open(os.path.join(CERT, "plan.json")))["order"]
    resf = os.path.join(CERT, "results.jsonl")
    done = {(r["key"], r["role"]) for r in (json.loads(l) for l in open(resf))} if os.path.exists(resf) else set()
    base_cpu = sum(r.get("cpu_s", 0) for r in (json.loads(l) for l in open(resf))) if os.path.exists(resf) else 0.0
    if os.path.exists(os.path.join(CERT, "cpu.json")):        # after a restart: the CPU of steps that did not finish counts
        base_cpu = max(base_cpu, json.load(open(os.path.join(CERT, "cpu.json")))["cpu_s"])
    if os.path.exists(os.path.join(CERT, "ENDED")):
        print("the pilot has ended"); return 0
    rc = selftest("selftest_run.json")                      # selftest.json (pinned) is the self-test before the pin
    st = json.load(open(os.path.join(CERT, "selftest_run.json")))
    pinned = json.load(open(os.path.join(CERT, "selftest.json")))["tools"]
    if rc != 0 or st["tools"] != pinned:
        append(resf, dict(key="selftest", role="tools", answer=None, selftest=st, cpu_s=0.0,
                          outcome="inconclusive: tool self-test failed" if rc != 0 else "inconclusive: tools differ from the pinned self-test"))
        return finish(order)
    queue = [e for e in order if (e["key"], e["role"]) not in done]
    jobs, last_cpu_write = [], 0.0
    spent = [base_cpu]
    state = dict(halt=None)                                   # set at the CPU cap or at a construction error: no step starts

    def cpu_now():
        return spent[0] + sum(j["step"].live_cpu() for j in jobs if j.get("step"))

    def rm_proofs(j):
        for p in glob.glob(os.path.join(PROOFS, j["e"]["key"].replace(",", "_") + "*")):
            os.remove(p)

    def start(j, name, argv, cpu_limit=None):
        if state["halt"]:                                     # no step starts after the cap or a stop
            rm_proofs(j); close(j, outcome=state["halt"])
            return
        j["name"] = name
        j["step"] = Step(argv, os.path.join(WORK, j["e"]["key"], "%s%s.log" % (name, "_sat" if j["e"]["role"] == "sat_control" else "")),
                         cpu_limit, cwd=HERE)

    def close(j, **kw):
        r = dict(key=j["e"]["key"], role=j["e"]["role"], freed=j["e"]["freed"], cpu_s=round(j["cpu"], 1), steps=j["log"], **kw)
        r.setdefault("answer", None); r.setdefault("certified", False)
        append(resf, r); jobs.remove(j)

    def stop_all(outcome):
        """Kill every step still running (all first, then reap) and close its set; a step that has already ended is left
        to the loop, which records it (a finished check keeps its result)."""
        state["halt"] = outcome
        running = [j for j in jobs if j["step"].poll() is None]
        for j in running:
            j["step"].kill()
        for j in running:
            s = j["step"]; s.reap(); j["cpu"] += s.cpu; spent[0] += s.cpu
            j["log"].append(dict(step=j["name"], rc=s.rc, signal=s.sig, cpu_s=round(s.cpu, 1), wall_s=round(time.time() - s.t0, 1), killed=True))
            rm_proofs(j); close(j, outcome=outcome)

    def disk_used():
        return sum(os.path.getsize(p) for p in glob.glob(os.path.join(PROOFS, "*")) if os.path.isfile(p))
    while queue or jobs:
        now_cpu = cpu_now()
        if not state["halt"] and now_cpu >= CAP_H * 3600:
            queue = []
            stop_all("inconclusive: the pilot's CPU cap")
        while (queue and len(jobs) < MAXJOBS and not state["halt"] and disk_used() + PROOF_MAX * (len(jobs) + 1) <= DISK_MAX
               and our_processes() + 1 <= MAXPROCS):
            e = queue.pop(0)
            j = dict(e=e, cpu=0.0, log=[])
            os.makedirs(os.path.join(WORK, e["key"]), exist_ok=True)
            jobs.append(j)
            if e["role"] == "sat_control":
                start(j, "build", [sys.executable, os.path.abspath(__file__), "build", e["key"], "--sat"])
            elif os.path.exists(os.path.join(WORK, e["key"], "cegar.json")):
                start(j, "build", [sys.executable, os.path.abspath(__file__), "build", e["key"]])
            else:
                start(j, "cegar", [sys.executable, os.path.abspath(__file__), "cegar", e["key"]])
        for j in list(jobs):
            if j not in jobs:                                    # closed by stop_all in this pass
                continue
            s, e, k = j["step"], j["e"], j["e"]["key"]
            proof = os.path.join(PROOFS, k.replace(",", "_") + ".lrat")
            if j["name"] == "solve" and e["role"] != "sat_control" and s.rc is None and os.path.exists(proof) and os.path.getsize(proof) > PROOF_MAX:
                s.kill(); j["proof_killed"] = True
            if j["name"] == "build" and s.rc is None and time.time() - s.t0 > BUILD_WALL:
                s.kill()
            if s.poll() is None:
                continue
            j["cpu"] += s.cpu; spent[0] += s.cpu
            j["log"].append(dict(step=j["name"], rc=s.rc, signal=s.sig, cpu_s=round(s.cpu, 1), wall_s=round(time.time() - s.t0, 1)))
            d = os.path.join(WORK, k)
            if j["name"] == "cegar":
                c = json.load(open(os.path.join(d, "cegar.json"))) if s.rc == 0 and os.path.exists(os.path.join(d, "cegar.json")) else None
                if c is None or c["why"] is not None or c["state"] != "EXHAUSTED":
                    close(j, outcome="inconclusive: cegar %s" % ((c or {}).get("why") or (c or {}).get("state") or "failed (rc %s)" % s.rc))
                elif not c["cores"]:
                    close(j, outcome="inconclusive: no core clauses (nothing for the second solver to certify)", cores=0, residual=len(c["residual"]))
                else:
                    start(j, "build", [sys.executable, os.path.abspath(__file__), "build", k])
            elif j["name"] == "build":
                bj = os.path.join(d, "build_sat.json" if e["role"] == "sat_control" else "build.json")
                b = json.load(open(bj)) if os.path.exists(bj) else None
                if s.rc == 3:                                # a construction error, not evidence on the route: the pilot stops
                    close(j, outcome="inconclusive: the DIMACS clauses differ from second_solver's (pilot stopped)", build=b)
                    queue = []
                    stop_all("inconclusive: the pilot stopped at a construction error")
                elif s.rc != 0 or b is None:
                    close(j, outcome="inconclusive: build failed (rc %s)" % s.rc)
                elif e["role"] == "sat_control":
                    j["build"] = b
                    start(j, "solve", [CADICAL, "-q", os.path.join(d, "sat.cnf")], SOLVE_CPU)
                else:
                    j["build"] = b
                    start(j, "solve", [CADICAL, "--lrat=true", "--binary=false", "-q", os.path.join(d, "formula.cnf"), proof], SOLVE_CPU)
            elif j["name"] == "solve":
                ans = "UNSAT" if s.rc == 20 else "SAT" if s.rc == 10 else None
                if e["role"] == "sat_control":
                    close(j, answer=ans, outcome=("completed" if ans else "inconclusive: solver time-out or failure (rc %s, signal %s)" % (s.rc, s.sig)),
                          build=j["build"])
                elif ans == "UNSAT":
                    j["answer"] = "UNSAT"
                    start(j, "check", [LRATCHECK, os.path.join(d, "formula.cnf"), proof], CHECK_CPU)
                else:
                    if os.path.exists(proof):
                        j["proof_size"] = os.path.getsize(proof); os.remove(proof)
                    why = ("proof size" if j.get("proof_killed") else "solver time-out or failure (rc %s, signal %s)" % (s.rc, s.sig))
                    close(j, answer=ans, outcome=("completed" if ans == "SAT" else "inconclusive: " + why), build=j["build"],
                          proof_size=j.get("proof_size"))
            elif j["name"] == "check":
                text = open(os.path.join(d, "check.log")).read()
                if verified(text) and s.rc == 0:
                    j["check"] = "verified"
                elif rejected(text) and s.sig is None:
                    j["check"] = "rejected"
                elif s.sig in (signal.SIGXCPU, signal.SIGKILL):
                    j["check"] = "time-out"
                else:
                    j["check"] = "checker failure (rc %s, signal %s)" % (s.rc, s.sig)
                j["check_tail"] = text[-2000:]
                if state["halt"]:                            # the check's result stands; the proof digest is not taken
                    size = os.path.getsize(proof) if os.path.exists(proof) else None
                    rm_proofs(j)
                    close(j, answer="UNSAT", check=j["check"], certified=j["check"] == "verified", proof_sha256=None, proof_size=size,
                          check_tail=j["check_tail"], build=j["build"], note="proof digest not taken (" + state["halt"] + ")",
                          outcome="completed" if j["check"] in ("verified", "rejected") else "inconclusive: checker " + j["check"])
                else:
                    start(j, "digest", ["sha256sum", proof])
            elif j["name"] == "digest":
                txt = open(os.path.join(d, "digest.log")).read().split()
                size = os.path.getsize(proof) if os.path.exists(proof) else None
                if os.path.exists(proof):
                    os.remove(proof)
                close(j, answer="UNSAT", check=j["check"], certified=j["check"] == "verified", proof_sha256=txt[0] if txt else None,
                      proof_size=size, check_tail=j["check_tail"], build=j["build"],
                      outcome="completed" if j["check"] in ("verified", "rejected") else "inconclusive: checker " + j["check"])
        if time.time() - last_cpu_write > 60 or not (queue or jobs):
            json.dump(dict(cpu_s=round(cpu_now(), 1), at=time.time(), running=[j["e"]["key"] for j in jobs]), open(os.path.join(CERT, "cpu.json.part"), "w"))
            os.replace(os.path.join(CERT, "cpu.json.part"), os.path.join(CERT, "cpu.json"))
            last_cpu_write = time.time()
        if queue or jobs:
            time.sleep(POLL)
    return finish(order)


def finish(order):
    resf = os.path.join(CERT, "results.jsonl")
    results = [json.loads(l) for l in open(resf)] if os.path.exists(resf) else []
    ev = evaluate([r for r in results if r["role"] != "tools"], order)
    if any(r["role"] == "tools" for r in results):
        ev = dict(ev, outcome="inconclusive" if ev["outcome"] != "fail" else "fail", tools="self-test failed")
    cpu = sum(r.get("cpu_s", 0) for r in results)
    if os.path.exists(os.path.join(CERT, "cpu.json")):        # CPU of steps lost in a crash stays counted
        cpu = max(cpu, json.load(open(os.path.join(CERT, "cpu.json")))["cpu_s"])
    json.dump(dict(evaluation=ev, results=results, cpu_h=round(cpu / 3600, 2)), open(os.path.join(CERT, "pilot20.json"), "w"), indent=1)
    json.dump(dict(cpu_s=round(cpu, 1), at=time.time(), running=[]), open(os.path.join(CERT, "cpu.json"), "w"))
    open(os.path.join(CERT, "ENDED"), "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + ev["outcome"] + "\n")
    print(json.dumps(ev))
    return 0


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "plan":
        sys.exit(plan(a[2]))
    if a[1] == "selftest":
        sys.exit(selftest())
    if a[1] == "run":
        sys.exit(run())
    if a[1] == "evaluate":
        order = json.load(open(os.path.join(CERT, "plan.json")))["order"]
        print(json.dumps(evaluate([json.loads(l) for l in open(os.path.join(CERT, "results.jsonl"))], order))); sys.exit(0)
    if a[1] == "cegar":
        sys.exit(step_cegar(a[2]))
    if a[1] == "build":
        sys.exit(step_build(a[2], sat="--sat" in a))
    sys.exit("usage: see the docstring")
