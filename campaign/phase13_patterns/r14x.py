"""r14x.py -- Phase 13 pattern-level rebuilds (PREREG_phase13.md), an extension of way R14 of Phase 11
(campaign/phase11_methods/track2/sat_rebuild.py) to more freed products and to the support-139 pattern.

Question for one freed set: keep the supports of the other products of SCHEME (their values are free), let the k freed
products take any supports or vanish (so the rank is at most that of SCHEME), and ask whether the resulting pattern meets
the necessary cell conditions (every target cell has a term, no zero cell has exactly one term) within the support budget.
Every admissible pattern of the freed set is enumerated (incremental CaDiCaL, one no-good per solution, freed rows in
lexicographic order) until the encoding is UNSAT or CAP patterns are found, and each pattern is decided exactly: the
integer certificate of way R17, the moduli Groebner test of way R17, the exact pattern solver of Phase 10.  The
enumeration, each decision and the second-solver check run in child processes (own session, memory limit) with hard
wall limits; STOP and the deadline are polled while a child runs.

Pattern verdicts:
  infeasible_all_fields   R17 certificate whose D values have gcd 1 (some contradiction holds in every characteristic)
  infeasible_char0_except R17 certificate with gcd g > 1: no scheme over characteristic 0 or over p not dividing g; the
                          primes dividing g are recorded (excepted_primes)
  infeasible_char0        R17 Groebner test: basis {1} with a saturated lattice (no scheme over any field of char. 0)
  infeasible_R            R17 binomial signs unsolvable over F_2 (no real scheme, hence no rational scheme)
  infeasible_Q            the pattern solver finds no rational scheme on the pattern
  SOLVED                  the pattern solver returned a scheme that valid_exact accepts with support <= budget
  undecided               none of the above, a solver inconsistency, a time-out or an error (reason recorded)
Freed-set status: SOLVED (some pattern SOLVED; takes priority), NOT_EXHAUSTED (cap reached), UNDECIDED (an undecided
pattern, or the enumeration hit its limit), ALL_REFUTED, UNSAT (no admissible pattern), ERROR (an exception; not counted
as done until it has occurred twice), INTERRUPTED (STOP or deadline; written with its CPU, never counted as done).

Usage:  python r14x.py control OUT.json
        python r14x.py run QDIR SCHEME K BUDGET SHARD NSHARDS CAP DEADLINE_UNIX|- ORDER_SEED|none [SETS.json]
        python r14x.py r17 | ps | enum | xcheck | sleeper   (internal child steps: JSON on stdin, JSON line on stdout)
SCHEME: R (campaign/phase10_search/rebuild/R.txt) or S139 (campaign/phase10_search/states/Smirnov.txt).
QDIR/shard_<i>.jsonl gets a header line and one line per freed set; resumable (the done set is read from every shard
file of QDIR, and a header that differs from the arguments stops the run); a file QDIR/STOP ends every shard at the next
check (between SAT calls and between patterns); hits are written at once to QDIR/HIT_<freed>.json.
SETS.json (optional): an explicit list of freed sets, run in the given order instead of the orbit representatives.
"""
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
T2 = os.path.join(os.path.dirname(HERE), "phase11_methods", "track2")
sys.path.insert(0, T2)
import sat_rebuild as SR  # noqa: E402
from t2core import TGT, CELLS, P10, load_txt, load_R, pattern  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402
from pysat.formula import IDPool  # noqa: E402

SCHEMES = {"R": os.path.join(P10, "rebuild", "R.txt"), "S139": os.path.join(P10, "states", "Smirnov.txt")}
PHASE11_SETS = [[3, 8, 11, 16], [3, 8, 16, 20], [3, 8, 16, 22], [8, 16, 20, 22]]
DECIDE_TIMEOUT = 900          # seconds per decision step (R17 child, pattern-solver child), hard, wall clock
SET_DECIDE_BUDGET = 14400     # seconds of pattern decisions per freed set; patterns beyond it are undecided
ENUM_TIMEOUT = 7200           # seconds for the enumeration of one freed set, hard (child process)
XCHECK_TIMEOUT = 3600         # seconds for the second-solver check, hard (child process)
CHILD_MEM_GB = 32             # address-space limit of each child process
SIGN_CAP = 4096               # sign-pattern cap of the Phase 10 pattern solver, passed explicitly
XCHECK_MOD = 100              # one UNSAT freed set in 100 (by a hash of the set) is re-solved with glucose4, no redundancy
INSTRUMENT = [os.path.abspath(__file__), os.path.join(T2, "sat_rebuild.py"), os.path.join(T2, "t2core.py"),
              os.path.join(T2, "r17_decide.py"), os.path.join(P10, "pattern_solver.py"), os.path.join(P10, "pv_tools.py"),
              os.path.join(P10, "pattern_canon.py"), os.path.join(os.path.dirname(P10), "phase9_more138", "family138.py"),
              os.path.join(os.path.dirname(P10), "phase9_more138", "classify138.py"),
              os.path.join(os.path.dirname(os.path.dirname(P10)), "reverification", "gl_equivalence", "gl_full_test.py"),
              os.path.join(HERE, "summarize13.py"), os.path.join(HERE, "run_q.sh"),
              os.path.join(os.path.dirname(HERE), "phase11_methods", "verify.py"),
              os.path.join(os.path.dirname(HERE), "phase11_methods", "audit", "classify_hits.py")]


def sha_self():
    return hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()


def code_sha():
    """SHA-256 over the instrument files and the scheme files (path name and content), for the gate and the headers."""
    h = hashlib.sha256()
    names = INSTRUMENT + sorted(SCHEMES.values()) + [os.path.join(P10, "states", n + ".txt") for n in ("LaneA", "C235e", "ClassD")] + \
        [os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt")]
    for p in names:
        h.update(os.path.basename(p).encode())
        h.update(open(p, "rb").read())
    return h.hexdigest()


def cpu_now():
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


def cnf_x(s, freed, budget, nogoods=(), lex=True, redundant=True):
    """sat_rebuild.cnf_for (support mode) with the lexicographic clauses and the redundant clauses optional.
    Returns (clauses, y, fixed support) or (None, None, fixed support) when the kept supports alone exceed the budget."""
    kept = [t for t in range(len(s)) if t not in freed]
    fc, fsup = {}, 0
    for t in kept:
        r = s[t]
        fsup += sum(1 for x in r if x)
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                fc[(i, j, k)] = fc.get((i, j, k), 0) + 1
    B = budget - fsup
    if B < 0:
        return None, None, fsup
    nf = len(freed)
    pool = IDPool()
    y = [[pool.id(("y", f, c)) for c in range(27)] for f in range(nf)]
    a = [pool.id(("a", f)) for f in range(nf)]
    cl = []
    for f in range(nf):
        for c in range(27):
            cl.append([-y[f][c], a[f]])
        for sl in range(3):
            cl.append([-a[f]] + [y[f][9 * sl + e] for e in range(9)])
    zc = {}

    def z(f, cell):
        key = (f, cell)
        if key not in zc:
            i, j, k = cell
            v = pool.id(("z", f, cell))
            cl.extend([[-v, y[f][i]], [-v, y[f][9 + j]], [-v, y[f][18 + k]], [v, -y[f][i], -y[f][9 + j], -y[f][18 + k]]])
            zc[key] = v
        return zc[key]
    for cell in CELLS:
        c0 = fc.get(cell, 0)
        tg = cell in TGT
        if (tg and c0 == 0) or (not tg and c0 == 1):
            cl.append([z(f, cell) for f in range(nf)])
            if redundant:
                i, j, k = cell
                cl.append([y[f][i] for f in range(nf)])
                cl.append([y[f][9 + j] for f in range(nf)])
                cl.append([y[f][18 + k] for f in range(nf)])
        elif not tg and c0 == 0:
            zs = [z(f, cell) for f in range(nf)]
            for f in range(nf):
                cl.append([-zs[f]] + [zs[g] for g in range(nf) if g != f])
    if lex:
        for f in range(nf - 1):
            X, Y = y[f], y[f + 1]
            q = [pool.id(("q", f, i)) for i in range(28)]
            cl.append([q[0]])
            for i in range(27):
                cl.append([-q[i], -X[i], Y[i]])
                cl.append([-q[i], X[i], Y[i], q[i + 1]])
                cl.append([-q[i], -X[i], -Y[i], q[i + 1]])
    cl.extend(CardEnc.atmost(lits=[v for row in y for v in row], bound=B, vpool=pool, encoding=EncType.totalizer).clauses)
    for ng in nogoods:
        cl.append(nogood(y, ng))
    return cl, y, fsup


def nogood(y, bits):
    return [-y[f][c] if bits[f][c] else y[f][c] for f in range(len(y)) for c in range(27)]


def enumerate_patterns(s, freed, budget, cap, lex=True, stop=None, solver="cadical153", redundant=True):
    """All admissible freed-row assignments (sorted rows when lex), with one incremental solver.
    Returns (list of bit rows, state) with state EXHAUSTED, CAP or INTERRUPTED."""
    cl, y, _ = cnf_x(s, freed, budget, lex=lex, redundant=redundant)
    if cl is None:
        return [], "EXHAUSTED"
    out = []
    with Solver(name=solver, bootstrap_with=cl) as S:
        while True:
            if stop is not None and stop():
                return out, "INTERRUPTED"
            if not S.solve():
                return out, "EXHAUSTED"
            if len(out) >= cap:
                return out, "CAP"
            m = set(v for v in S.get_model() if v > 0)
            bits = [[1 if y[f][c] in m else 0 for c in range(27)] for f in range(len(y))]
            out.append(bits)
            S.add_clause(nogood(y, bits))


def primes_of(n):
    n, ps, p = abs(int(n)), [], 2
    while p * p <= n:
        if n % p == 0:
            ps.append(p)
            while n % p == 0:
                n //= p
        p += 1
    if n > 1:
        ps.append(n)
    return ps


def verdict_from_cert(D):
    """R17 certificate cells with values D (r17_decide.certificate: each cell reduces, on every solution of the binomial
    cells over any field, to D = 0 with D a nonzero integer); a cell is a contradiction in characteristic 0 and in every
    p not dividing its D, and one cell suffices, so the excepted primes are those dividing every D, the primes of gcd(D).
    Returns (verdict, primes) or (None, []) when no usable value is present."""
    g = 0
    for x in D:
        g = math.gcd(g, abs(int(x)))
    if g == 0:
        return None, []
    if g == 1:
        return "infeasible_all_fields", []
    return "infeasible_char0_except", primes_of(g)


def verdict_from_qbar(q):
    if q.get("status") == "infeasible_over_C" and q.get("binomial_lattice_saturated") is True:
        return "infeasible_char0"
    if q.get("status") == "no_real_signs":
        return "infeasible_R"
    return None


def verdict_from_ps(r, budget, valid=None, sup=None):
    if r.get("status") == "solved":
        return ("SOLVED", None) if (valid is True and sup is not None and sup <= budget) else ("undecided", "solver_inconsistent")
    if r.get("status") == "infeasible":
        return "infeasible_Q", None
    return "undecided", "pattern_solver_" + str(r.get("status"))


def step_r17(P):
    """Child step 1: R17 certificate, then the R17 moduli Groebner test."""
    import r17_decide as R17
    out = {"support": len(P), "products_present": len({t for t, _ in P})}
    t0 = time.time()
    c = R17.certificate(P)
    out["cert"] = c["status"]
    Draw = list(c.get("D_values") or [])
    D = [int(x) for x in Draw if isinstance(x, int) or (hasattr(x, "denominator") and x.denominator == 1)]
    if len(D) != len(Draw):
        D = []                                             # a non-integer value: no verdict from the certificate
    out["cert_D"] = D
    out["cert_cells"] = c.get("certificate_cells")
    v, primes = verdict_from_cert(D) if c["status"] == "infeasible_char0" else (None, [])
    out["cert_s"] = round(time.time() - t0, 2)
    if v:
        out["verdict"] = v
        if primes:
            out["excepted_primes"] = primes
        return out
    t1 = time.time()
    q = R17.qbar(P, "grow", 600)
    out["qbar"] = q.get("status")
    out["qbar_saturated"] = q.get("binomial_lattice_saturated")
    out["qbar_s"] = round(time.time() - t1, 2)
    v = verdict_from_qbar(q)
    out["verdict"] = v if v else "open"
    return out


def step_ps(P, budget):
    """Child step 2: the Phase 10 pattern solver."""
    import pattern_solver as PS
    t0 = time.time()
    r = PS.solve_pattern(P, max_sign_patterns=SIGN_CAP)
    out = {"ps": r["status"], "ps_reason": str(r.get("reason", ""))[:200]}
    valid = sup = None
    if r["status"] == "solved":
        from t2core import valid_exact, support, to_hill
        x = r["schemes"][0]
        valid, sup = valid_exact(x), support(x)
        out.update(valid=valid, scheme_support=sup, scheme=to_hill(x), products_nonzero=sum(1 for row in x if any(row)))
    v, why = verdict_from_ps(r, budget, valid, sup)
    out["verdict"] = v
    if why:
        out["reason"] = why
    out["ps_s"] = round(time.time() - t0, 2)
    return out


def _child_setup():
    import ctypes
    import resource
    import signal
    lim = CHILD_MEM_GB * (1 << 30)
    resource.setrlimit(resource.RLIMIT_AS, (lim, lim))
    try:                                                   # the child dies with its parent shard (Linux)
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGKILL)
    except Exception:
        pass


LAST_CHILD = {}
PROGRESS = {"fn": None}


def _proc_cpu(pid):
    """CPU seconds of a live process from /proc (0 if unavailable)."""
    try:
        f = open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()
        return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")
    except Exception:
        return 0.0


def run_child(step, payload, limit, stop=None):
    """Run 'python r14x.py STEP' with PAYLOAD on stdin, in its own session, with a memory limit and a parent-death
    signal.  Returns (dict, why) with why None, 'timeout', 'stopped' or 'no_output'; on time-out or stop the process
    group is killed.  Wall-clock limit; the child's CPU and wall time are recorded."""
    import signal
    import tempfile
    data = json.dumps(payload)
    errf = tempfile.TemporaryFile(mode="w+")
    p = subprocess.Popen([sys.executable, os.path.abspath(__file__), step], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=errf, text=True, start_new_session=True, preexec_fn=_child_setup)
    LAST_CHILD["pid"] = p.pid
    t0, why, out = time.time(), None, None
    last_cpu = 0.0
    ct0 = os.times()
    try:
        try:
            out, _ = p.communicate(input=data, timeout=min(2.0, limit))
        except subprocess.TimeoutExpired:
            while True:
                last_cpu = _proc_cpu(p.pid) or last_cpu
                if PROGRESS["fn"]:
                    PROGRESS["fn"](last_cpu)
                if time.time() - t0 > limit:
                    why = "timeout"
                elif stop is not None and stop():
                    why = "stopped"
                if why:
                    break
                try:
                    out, _ = p.communicate(timeout=max(0.1, min(2.0, limit - (time.time() - t0))))
                    break
                except subprocess.TimeoutExpired:
                    continue
    finally:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
        if PROGRESS["fn"]:
            PROGRESS["fn"](0.0)
    ct1 = os.times()
    meta = {"child_wall_s": round(time.time() - t0, 2),
            "child_cpu_s": round((ct1.children_user - ct0.children_user) + (ct1.children_system - ct0.children_system), 2)}
    if why:
        return meta, why
    lines = [l for l in (out or "").splitlines() if l.startswith("{")]
    if not lines:
        errf.seek(0)
        meta.update(child_no_output=True, stderr=errf.read()[-300:], rc=p.returncode)
        return meta, "no_output"
    d = json.loads(lines[-1])
    d.update(meta)
    return d, None


def masks(s):
    return [[1 if x else 0 for x in row] for row in s]


def close_set(s, freed, budget, cap, qdir=None, stop=None, scheme_path=None):
    """Enumerate (child) and decide (children) every admissible pattern of one freed set.  Returns the row; status
    INTERRUPTED if STOP or the deadline came first."""
    t0, c0 = time.time(), cpu_now()

    def row(**kw):
        kw.update(freed=list(freed), budget=budget, wall_s=round(time.time() - t0, 2), cpu_s=round(cpu_now() - c0, 2))
        return kw
    cl, y, _ = cnf_x(s, freed, budget)
    if cl is None:                                        # the kept supports alone exceed the budget
        return row(status="UNSAT", patterns=0, verdicts=[], excepted_primes=[], detail=[], trivial=True)
    e, why = run_child("enum", {"s": masks(s), "freed": list(freed), "budget": budget, "cap": cap}, ENUM_TIMEOUT, stop)
    if why == "stopped":
        return row(status="INTERRUPTED")
    if why == "timeout":
        return row(status="UNDECIDED", reason="enumeration_timeout_%d_s" % ENUM_TIMEOUT, patterns=None, verdicts=[], detail=[], child=e)
    if why == "no_output":
        return row(status="ERROR", error="enumeration child gave no output", child=e)
    bits_list, state = e["bits"], e["state"]
    pats, spent = [], 0.0
    for bits in bits_list:
        if stop is not None and stop():
            return row(status="INTERRUPTED")
        P = [list(p) for p in SR.positions(s, freed, bits)]
        d = {"support": len(P), "products_present": len({t for t, _ in P})}
        for step, payload in (("r17", {"P": P}), ("ps", {"P": P, "budget": budget})):
            if spent >= SET_DECIDE_BUDGET:
                d.update(verdict="undecided", reason="set_decision_budget")
                break
            lim = min(DECIDE_TIMEOUT, max(1.0, SET_DECIDE_BUDGET - spent))
            t1 = time.time()
            r, why = run_child(step, payload, lim, stop)
            spent += time.time() - t1
            if why == "stopped":
                return row(status="INTERRUPTED")
            if why in ("timeout", "no_output"):
                if step == "r17":                         # R17 gave nothing: the pattern solver still decides
                    d["r17_child"] = r
                    d["r17_note"] = "r17_%s" % why
                    continue
                d.update(verdict="undecided", reason="ps_%s" % why, ps_child=r)
                break
            d.update(r)
            if r.get("verdict") != "open":
                break
        if d.get("verdict") in (None, "open"):
            d.update(verdict="undecided", reason=d.get("reason") or "no_decision")
        d["freed_rows"] = ["".join(map(str, b)) for b in bits]
        if d.get("verdict") == "SOLVED" and qdir:
            with open(os.path.join(qdir, "HIT_" + "_".join(map(str, freed)) + ".json"), "a") as f:
                f.write(json.dumps({"freed": list(freed), "budget": budget, "scheme_file": scheme_path, "scheme": d.get("scheme"),
                                    "support": d.get("scheme_support"), "products_nonzero": d.get("products_nonzero"),
                                    "freed_rows": d["freed_rows"]}) + "\n")
        if d.get("verdict") != "SOLVED":
            d.pop("scheme", None)
        pats.append(d)
    vs = [p["verdict"] for p in pats]
    if "SOLVED" in vs:
        status = "SOLVED"
    elif state == "CAP":
        status = "NOT_EXHAUSTED"
    elif "undecided" in vs:
        status = "UNDECIDED"
    elif pats:
        status = "ALL_REFUTED"
    else:
        status = "UNSAT"
    return row(status=status, patterns=len(pats), verdicts=sorted(set(vs)),
               excepted_primes=sorted({q for p in pats for q in p.get("excepted_primes", [])}), detail=pats)


def automorphisms_checked(s):
    perms = SR.automorphisms(s)
    rows = [sum(1 << c for c in range(27) if s[t][c]) for t in range(len(s))]
    assert len(set(rows)) == len(rows), "two products with equal support"
    n = len(s)
    ps = set(perms)
    assert tuple(range(n)) in ps, "identity missing"
    for p in perms:
        assert sorted(p) == list(range(n)), "not a permutation"
        for q in perms:
            assert tuple(p[q[i]] for i in range(n)) in ps, "not closed under composition"
    return perms


def class_check():
    """The four support-139 classes share Smirnov's support pattern up to the pattern maps (Phase 10)."""
    keys = {name: SR.canon_key(pattern(load_txt(os.path.join(P10, "states", name + ".txt"))))
            for name in ("Smirnov", "LaneA", "C235e", "ClassD")}
    return len(set(keys.values())) == 1


def xcheck(s, freed, budget, stop=None):
    """Second solver: glucose4 on sat_rebuild.cnf_for without the redundant clauses (the Phase 11 encoder), in a child
    with a hard limit.  Returns UNSAT, SAT, TIMEOUT, STOPPED or NO_OUTPUT."""
    e, why = run_child("xcheck", {"s": masks(s), "freed": list(freed), "budget": budget}, XCHECK_TIMEOUT, stop)
    if why:
        return why.upper()
    return e["answer"]


def read_shards(qdir):
    hdrs, rows, bad = [], [], 0
    for name in sorted(os.listdir(qdir)):
        if name.startswith("shard_") and name.endswith(".jsonl"):
            for line in open(os.path.join(qdir, name)):
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    bad += 1                       # a truncated line of a killed shard
                    continue
                (hdrs if d.get("header") else rows).append(d)
    return hdrs, rows, bad


def append_line(path, obj):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, "rb") as f:
            f.seek(-1, 2)
            last = f.read(1)
        if last != b"\n":
            with open(path, "a") as f:
                f.write("\n")
    with open(path, "a") as f:
        f.write(json.dumps(obj) + "\n")


def run(qdir, scheme, K, budget, shard, nshards, cap, deadline, order_seed, sets_file=None):
    os.makedirs(qdir, exist_ok=True)
    spath = SCHEMES[scheme]
    s = load_txt(spath)
    perms = automorphisms_checked(s)
    if sets_file:
        reps = [tuple(x) for x in json.load(open(sets_file))]
        assert all(len(set(x)) == K and all(0 <= t < len(s) for t in x) for x in reps), \
            "a freed set of the sets file does not have K distinct products"
    else:
        reps = [tuple(x) for x in SR.orbit_reps(K, perms)]
    order = list(range(len(reps)))
    if order_seed is not None:
        random.Random(order_seed).shuffle(order)
    params = {"scheme": scheme, "K": K, "budget": budget, "nshards": nshards, "cap": cap, "order_seed": order_seed,
              "reps": len(reps), "sets_file": os.path.basename(sets_file) if sets_file else None,
              "sets_sha256": hashlib.sha256(json.dumps(reps).encode()).hexdigest(),
              "order_sha256": hashlib.sha256(json.dumps(order).encode()).hexdigest(), "code_sha256": code_sha()}
    hdrs, rows, _ = read_shards(qdir)
    for h in hdrs:
        if {k: h.get(k) for k in params} != params:
            raise SystemExit("header mismatch in %s: %s" % (qdir, {k: (h.get(k), params[k]) for k in params if h.get(k) != params[k]}))
    if scheme == "S139" and not class_check():
        raise SystemExit("the four support-139 classes do not share one pattern: the question would be Smirnov-only")
    outp = os.path.join(qdir, "shard_%d.jsonl" % shard)
    if not any(h.get("shard") == shard for h in hdrs):
        import pysat
        hdr = dict(header=True, shard=shard, automorphisms=len(perms), python=platform.python_version(),
                   pysat=getattr(pysat, "__version__", "?"), **params)
        if scheme == "S139":
            hdr["four_139_classes_share_pattern"] = True
        append_line(outp, hdr)
    errors = {}
    for r in rows:
        if r.get("status") == "ERROR":
            errors[tuple(r["freed"])] = errors.get(tuple(r["freed"]), 0) + 1
    done = {tuple(r["freed"]) for r in rows if r.get("status") not in ("ERROR", "INTERRUPTED")} | \
        {k for k, v in errors.items() if v >= 2}
    stopf = os.path.join(qdir, "STOP")
    if os.path.exists(stopf):
        print("STOP file present at start; nothing run", file=sys.stderr)
        return
    cpuf = os.path.join(qdir, "cpu_%d.json" % shard)
    base = json.load(open(cpuf))["cpu_s"] if os.path.exists(cpuf) else 0.0
    c_start = cpu_now()
    last = {"t": 0.0}

    def write_cpu(live=0.0, force=False):
        if not force and time.time() - last["t"] < 30:
            return
        last["t"] = time.time()
        with open(cpuf + ".tmp", "w") as f:
            json.dump({"cpu_s": round(base + cpu_now() - c_start + live, 2), "at": time.time()}, f)
        os.replace(cpuf + ".tmp", cpuf)
    PROGRESS["fn"] = write_cpu

    def stop():
        return os.path.exists(stopf) or (deadline is not None and time.time() > deadline)
    for pos, n in enumerate(order):
        if pos % nshards != shard:
            continue
        fr = list(reps[n])
        if tuple(fr) in done:
            continue
        if stop():
            break
        r = attempt(s, fr, budget, cap, qdir, stop, spath)
        if r["status"] == "ERROR" and errors.get(tuple(fr), 0) == 0:              # retried once in the same pass
            r["rep_index"], r["order_pos"] = n, pos
            append_line(outp, r)
            r = attempt(s, fr, budget, cap, qdir, stop, spath)
        r["rep_index"] = n
        r["order_pos"] = pos
        append_line(outp, r)
        write_cpu(force=True)
        if r["status"] == "INTERRUPTED":
            break
    write_cpu(force=True)
    PROGRESS["fn"] = None


def attempt(s, fr, budget, cap, qdir, stop, spath):
    t0, c0 = time.time(), cpu_now()
    try:
        if os.environ.get("R14X_CONTROL") == "1" and os.environ.get("R14X_FAIL_SET") == ",".join(map(str, fr)):
            raise RuntimeError("injected failure for control c16")
        r = close_set(s, fr, budget, cap, qdir=qdir, stop=stop, scheme_path=os.path.relpath(spath, os.path.dirname(HERE)))
        if r["status"] == "UNSAT" and not r.get("trivial") and int(hashlib.sha256(json.dumps(fr).encode()).hexdigest(), 16) % XCHECK_MOD == 0:
            x = xcheck(s, fr, budget, stop)
            r["xcheck_glucose4_noredundant"] = x
            if x == "SAT":
                r["status"] = "ERROR"
                r["error"] = "second solver disagrees"
            elif x == "STOPPED":
                r["status"] = "INTERRUPTED"
            r["wall_s"] = round(time.time() - t0, 2)
            r["cpu_s"] = round(cpu_now() - c0, 2)
    except Exception as e:
        r = {"freed": fr, "budget": budget, "status": "ERROR", "error": repr(e)[:300],
             "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu_now() - c0, 2)}
    return r


def child_enum(d):
    bits, state = enumerate_patterns(d["s"], d["freed"], d["budget"], d["cap"], lex=d.get("lex", True),
                                     solver=d.get("solver", "cadical153"), redundant=d.get("redundant", True))
    return {"bits": bits, "state": state}


def child_xcheck(d):
    cl, y, _ = SR.cnf_for(d["s"], d["freed"], d["budget"], redundant=False)
    if cl is None:
        return {"answer": "UNSAT"}
    return {"answer": "UNSAT" if SR.solve(cl, y, name="glucose4") is None else "SAT"}


def control(outp):
    import collections
    import signal
    out, ok = {}, {}
    R = load_R()
    cR = SR.canon_key(pattern(R))
    from t2core import from_hill
    tmp = os.path.join(HERE, "results", "ctl_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    os.makedirs(tmp, exist_ok=True)

    def canon_of_solved(r):
        return [SR.canon_key(pattern(from_hill(p["scheme"]))) for p in r["detail"] if p.get("verdict") == "SOLVED" and p.get("scheme")]
    # c1: one sorted pattern, SOLVED on R's pattern; 3! ordered solutions; the HIT file passes verify.py
    s139s = load_txt(os.path.join(P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
    q1 = os.path.join(tmp, "c1")
    os.makedirs(q1, exist_ok=True)
    r1 = close_set(s139s, [1, 2, 9], 138, 50, qdir=q1)
    hit = [json.loads(l) for f in os.listdir(q1) if f.startswith("HIT_") for l in open(os.path.join(q1, f))]
    vf_ok = False
    if hit:
        hp = os.path.join(q1, "hit_scheme.json")
        json.dump(hit[0]["scheme"], open(hp, "w"))
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase11_methods"))
        import verify as VF
        v = VF.check(hp)
        vf_ok = bool(v.get("identities")) and bool(v.get("products")) and v.get("support") == 138
        out["c1_verify"] = v
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase11_methods", "audit"))
        import classify_hits as CH
        cl_ = CH.classify(hp, CH.r_key())
        out["c1_classify"] = cl_
        vf_ok = vf_ok and cl_.get("valid") is True and cl_.get("on_R_pattern") is True
    out["c1"] = dict(status=r1["status"], patterns=r1["patterns"], hit_files=len(hit))
    ok["c1"] = r1["status"] == "SOLVED" and r1["patterns"] == 1 and canon_of_solved(r1) == [cR] and len(hit) == 1 and vf_ok
    unl, st = enumerate_patterns(s139s, [1, 2, 9], 138, 1000, lex=False)
    out["c1_unsorted_count"] = len(unl)
    ok["c1_unsorted"] = st == "EXHAUSTED" and len(unl) == 6           # 3! orderings (R08, entry 258: 5 of 6 at its cap of 5)
    # c2: admissible at budget 138 with 5 and 6 freed products; cap 0 reports CAP
    for k, fr in (("c2_k5", [2, 7, 11, 16, 20]), ("c2_k6", [0, 5, 9, 14, 18, 21])):
        b, st = enumerate_patterns(R, fr, 138, 0)
        ok[k] = st == "CAP"
    # c3: the pattern solver solves R's pattern
    d, why = run_child("ps", {"P": [list(p) for p in sorted(pattern(R))], "budget": 138}, DECIDE_TIMEOUT)
    out["c3"] = dict(verdict=d.get("verdict"), why=why, ps_s=d.get("ps_s"))
    ok["c3"] = why is None and d.get("verdict") == "SOLVED" and d.get("valid") is True and SR.canon_key(pattern(from_hill(d["scheme"]))) == cR
    b, st = enumerate_patterns(R, [0, 1, 2, 3], 137, 1)
    ok["c5"] = (not b) and st == "EXHAUSTED"
    d, why = run_child("r17", {"P": [list(p) for p in sorted(pattern(R))[1:]]}, DECIDE_TIMEOUT)
    out["c6_R_minus_first"] = d.get("verdict")
    ok["c6"] = why is None and d.get("verdict") == "infeasible_all_fields"
    d2, why2 = run_child("ps", {"P": [list(p) for p in sorted(pattern(R))[1:]], "budget": 138}, DECIDE_TIMEOUT)
    out["c6_ps"] = d2.get("verdict") if d2 else why2
    ok["c6_ps"] = d2 is not None and d2.get("verdict") != "SOLVED"
    c7 = {}
    for fr in ([3, 8, 11, 16], [3, 8, 16, 20], [8, 16, 20, 22]):
        r = close_set(R, fr, 137, 100)
        c7[str(fr)] = (r["status"], r["patterns"], r["verdicts"])
    out["c7"] = c7
    ok["c7"] = all(v[0] == "ALL_REFUTED" and v[1] == 1 and v[2] == ["infeasible_all_fields"] for v in c7.values())
    r8 = close_set(R, [3, 8, 16, 22], 137, 1)
    b16, st16 = enumerate_patterns(R, [3, 8, 16, 22], 137, 100000)
    bun, stun = enumerate_patterns(R, [3, 8, 16, 22], 137, 100000, lex=False)
    orderings = sum(math.factorial(4) // math.prod(math.factorial(c) for c in collections.Counter(tuple(x) for x in bits).values())
                    for bits in b16)
    out["c8"] = dict(cap1_status=r8["status"], sorted=len(b16), unsorted=len(bun), sum_orderings=orderings)
    ok["c8"] = r8["status"] == "NOT_EXHAUSTED" and st16 == "EXHAUSTED" and len(b16) == 16 and stun == "EXHAUSTED" and len(bun) == orderings
    S = load_txt(SCHEMES["S139"])
    pS = automorphisms_checked(S)
    cS = SR.canon_key(pattern(S))
    out["c9_class_check"] = class_check()
    q9 = os.path.join(tmp, "c9")
    os.makedirs(q9, exist_ok=True)
    r9 = close_set(S, [0, 7, 15], 139, 50, qdir=q9)
    out["c9"] = dict(automorphisms=len(pS), status=r9["status"], patterns=r9["patterns"],
                     hit_files=len([f for f in os.listdir(q9) if f.startswith("HIT_")]))
    ok["c9"] = out["c9_class_check"] and len(pS) == 2 and r9["status"] == "SOLVED" and cS in canon_of_solved(r9) and out["c9"]["hit_files"] == 1
    rng = random.Random(41)
    reps4 = SR.orbit_reps(4, SR.automorphisms(R))
    tests = [(list(fr), 137) for fr in rng.sample(reps4, 200)] + [(fr, 137) for fr in PHASE11_SETS] + \
        [(list(fr), 138) for fr in rng.sample(reps4, 10)]
    agree, sat = 0, 0
    for fr, bud in tests:
        cl1, y1, _ = SR.cnf_for(R, fr, bud, redundant=True)
        a1 = cl1 is not None and SR.solve(cl1, y1) is not None
        b2, _ = enumerate_patterns(R, fr, bud, 1)
        agree += (a1 == bool(b2))
        sat += a1
    out["c10"] = dict(tested=len(tests), agree=agree, sat=sat)
    ok["c10"] = agree == len(tests) and sat >= 14
    m = [verdict_from_cert([2, 4]) == ("infeasible_char0_except", [2]), verdict_from_cert([2, 3]) == ("infeasible_all_fields", []),
         verdict_from_cert([6]) == ("infeasible_char0_except", [2, 3]), verdict_from_cert([3, -1]) == ("infeasible_all_fields", []),
         verdict_from_cert([0]) == (None, []), verdict_from_cert([0, 2]) == ("infeasible_char0_except", [2]), verdict_from_cert([]) == (None, []),
         verdict_from_qbar({"status": "infeasible_over_C", "binomial_lattice_saturated": True}) == "infeasible_char0",
         verdict_from_qbar({"status": "infeasible_over_C", "binomial_lattice_saturated": False}) is None,
         verdict_from_qbar({"status": "infeasible_on_this_torus"}) is None,
         verdict_from_qbar({"status": "no_real_signs"}) == "infeasible_R", verdict_from_qbar({"status": "undecided"}) is None,
         verdict_from_ps({"status": "solved"}, 137, True, 137) == ("SOLVED", None),
         verdict_from_ps({"status": "solved"}, 137, True, 138) == ("undecided", "solver_inconsistent"),
         verdict_from_ps({"status": "solved"}, 137, False, 120) == ("undecided", "solver_inconsistent"),
         verdict_from_ps({"status": "infeasible"}, 137) == ("infeasible_Q", None),
         verdict_from_ps({"status": "undecided"}, 137)[0] == "undecided"]
    out["c11_mapping"] = m
    ok["c11"] = all(m)
    import r17_decide as R17
    b1, _ = enumerate_patterns(R, [3, 8, 11, 16], 137, 10)
    q = R17.qbar([tuple(p) for p in SR.positions(R, [3, 8, 11, 16], b1[0])], "grow", 600)
    out["c12_qbar"] = dict(status=q.get("status"), saturated=q.get("binomial_lattice_saturated"))
    ok["c12"] = verdict_from_qbar(q) == "infeasible_char0"
    pidfile = os.path.join(tmp, "c13_grandchild.pid")
    d, why = run_child("sleeper", {"seconds": 120, "fork": True, "pidfile": pidfile}, 5)
    gpid = int(open(pidfile).read()) if os.path.exists(pidfile) else None
    time.sleep(1)

    def gone(pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        st_ = open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()[0] if os.path.exists("/proc/%d/stat" % pid) else "X"
        return st_ in ("Z", "X")
    out["c13"] = dict(why=why, grandchild_pid=gpid, grandchild_gone=gone(gpid) if gpid else None)
    ok["c13"] = why == "timeout" and gpid is not None and gone(gpid)
    d, why = run_child("enum", {"s": masks(R), "freed": [3, 5, 6, 7, 12, 21], "budget": 137, "cap": 10}, 0.5)
    out["c14"] = why
    ok["c14"] = why == "timeout"
    out["c15"] = [xcheck(R, [3, 8, 16, 22], 137), xcheck(R, [0, 1, 2, 3], 137)]
    ok["c15"] = out["c15"] == ["SAT", "UNSAT"]
    # c16: run, resume, refusal, ERROR retry, STOP during a child, CPU monitor
    import summarize13 as S13
    tq = os.path.join(tmp, "c16")
    os.makedirs(tq, exist_ok=True)
    pool = [list(fr) for fr in reps4 if list(fr) not in PHASE11_SETS]
    sets = [list(fr) for fr in random.Random(3).sample(pool, 40)] + [[3, 8, 11, 16]]
    sf = os.path.join(tq, "sets.json")
    json.dump(sets, open(sf, "w"))
    run(tq, "R", 4, 137, 0, 2, 1000, None, 5, sf)
    run(tq, "R", 4, 137, 1, 2, 1000, None, 5, sf)
    s1 = S13.summarize(tq)
    n_before = sum(1 for _ in open(os.path.join(tq, "shard_0.jsonl")))
    run(tq, "R", 4, 137, 0, 2, 1000, None, 5, sf)
    n_after = sum(1 for _ in open(os.path.join(tq, "shard_0.jsonl")))
    try:
        run(tq, "R", 4, 137, 0, 2, 999, None, 5, sf)
        mismatch = False
    except SystemExit:
        mismatch = True
    out["c16_run"] = dict(complete=s1["complete"], decided=s1["all"]["decided"], status=s1["all"]["status"], m=s1["sample_prefix_m"],
                          resume_added=n_after - n_before, header_mismatch_refused=mismatch)
    ok["c16_run"] = s1["complete"] and s1["all"]["decided"] == 41 and s1["sample_prefix_m"] == 41 and n_after == n_before \
        and mismatch and s1["all"]["status"].get("ALL_REFUTED") == 1
    te = os.path.join(tmp, "c16_error")
    os.makedirs(te, exist_ok=True)
    sfe = os.path.join(te, "sets.json")
    json.dump([[0, 1, 2, 3], [3, 8, 11, 16]], open(sfe, "w"))
    os.environ["R14X_CONTROL"], os.environ["R14X_FAIL_SET"] = "1", "0,1,2,3"
    run(te, "R", 4, 137, 0, 1, 1000, None, None, sfe)
    run(te, "R", 4, 137, 0, 1, 1000, None, None, sfe)
    os.environ.pop("R14X_FAIL_SET")
    os.environ.pop("R14X_CONTROL")
    se = S13.summarize(te)
    errs = sum(1 for l in open(os.path.join(te, "shard_0.jsonl")) if '"ERROR"' in l)
    out["c16_error"] = dict(error_rows=errs, status=se["all"]["status"], complete=se["complete"], open=se["all"]["open"])
    ok["c16_error"] = errs == 2 and not se["complete"] and se["all"]["status"].get("ALL_REFUTED") == 1 and \
        any(o["status"] == "ERROR" for o in se["all"]["open"]) and se["all"]["processed"] == 2
    ti = os.path.join(tmp, "c16_stop")
    os.makedirs(ti, exist_ok=True)
    sfi = os.path.join(ti, "sets.json")
    json.dump([[3, 5, 6, 7, 12, 21]], open(sfi, "w"))
    pr = subprocess.Popen([sys.executable, os.path.abspath(__file__), "run", ti, "R", "6", "137", "0", "1", "1000", "-", "none", sfi],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(20)
    open(os.path.join(ti, "STOP"), "w").write("control\n")
    pr.wait(timeout=120)
    rows_i = [json.loads(l) for l in open(os.path.join(ti, "shard_0.jsonl")) if '"freed"' in l]
    interrupted = len(rows_i) == 1 and rows_i[0]["status"] == "INTERRUPTED" and rows_i[0].get("cpu_s") is not None
    cpu_i = json.load(open(os.path.join(ti, "cpu_0.json")))["cpu_s"]
    subprocess.run([sys.executable, os.path.join(HERE, "summarize13.py"), ti, "--monitor", "0.0001"], capture_output=True)
    os.remove(os.path.join(ti, "STOP"))
    subprocess.run([sys.executable, os.path.join(HERE, "summarize13.py"), ti, "--monitor", "0.0001"], capture_output=True)
    monitor_stop = os.path.exists(os.path.join(ti, "STOP"))
    run(ti, "R", 6, 137, 0, 1, 1000, None, None, sfi)
    rows_after = sum(1 for l in open(os.path.join(ti, "shard_0.jsonl")) if '"freed"' in l)
    os.remove(os.path.join(ti, "STOP"))
    open(os.path.join(ti, "cpu_0.json"), "w").write("{not json")
    subprocess.run([sys.executable, os.path.join(HERE, "summarize13.py"), ti, "--monitor", "1000"], capture_output=True)
    out["c16_monitor_failsafe"] = os.path.exists(os.path.join(ti, "STOP"))
    ok["c16_monitor_failsafe"] = out["c16_monitor_failsafe"]
    out["c16_stop"] = dict(interrupted_row=interrupted, cpu_file=cpu_i, monitor_wrote_stop=monitor_stop, rows_after_stopped_run=rows_after)
    ok["c16_stop"] = interrupted and cpu_i > 0 and monitor_stop and rows_after == 1
    # c17: children die with a killed shard
    tk = os.path.join(tmp, "c17")
    os.makedirs(tk, exist_ok=True)
    sfk = os.path.join(tk, "sets.json")
    json.dump([[3, 5, 6, 7, 12, 21]], open(sfk, "w"))
    pk = subprocess.Popen([sys.executable, os.path.abspath(__file__), "run", tk, "R", "6", "137", "0", "1", "1000", "-", "none", sfk],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    kids = []
    for _ in range(60):
        time.sleep(1)
        kids = subprocess.run(["pgrep", "-P", str(pk.pid)], capture_output=True, text=True).stdout.split()
        if kids:
            break
    time.sleep(3)
    pk.send_signal(signal.SIGKILL)
    pk.wait()
    time.sleep(3)
    left = [k for k in kids if not gone(int(k))]
    out["c17"] = dict(children_before_kill=len(kids), children_left=len(left))
    ok["c17"] = len(kids) >= 1 and not left
    import sympy
    import pysat
    out["ok"] = ok
    out["all_ok"] = all(ok.values())
    out["r14x_sha256"] = sha_self()
    out["code_sha256"] = code_sha()
    out["python"] = os.path.realpath(sys.executable)
    out["versions"] = {"python": platform.python_version(), "sympy": sympy.__version__, "pysat": getattr(pysat, "__version__", "?")}
    out["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out["control_dir"] = os.path.relpath(tmp, HERE)
    with open(outp, "w") as f:
        f.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"all_ok": out["all_ok"], "ok": ok}))
    return out["all_ok"]


def child_main(step):
    d = json.loads(sys.stdin.read())
    try:
        if step == "r17":
            o = step_r17([tuple(p) for p in d["P"]])
        elif step == "ps":
            o = step_ps([tuple(p) for p in d["P"]], d["budget"])
        elif step == "enum":
            o = child_enum(d)
        elif step == "xcheck":
            o = child_xcheck(d)
        elif step == "sleeper":                              # control c13: a child that forks a sleeping grandchild
            if d.get("fork"):
                pid = os.fork()
                if pid == 0:
                    time.sleep(d["seconds"])
                    os._exit(0)
                open(d["pidfile"], "w").write(str(pid))
            time.sleep(d["seconds"])
            o = {}
        else:
            raise SystemExit("unknown step " + step)
    except Exception as e:
        o = {"verdict": "open" if step == "r17" else "undecided", "error": repr(e)[:300]}
        if step in ("enum", "xcheck"):
            raise
    print(json.dumps(o))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("r17", "ps", "enum", "xcheck", "sleeper"):
        child_main(cmd)
    elif cmd == "control":
        sys.exit(0 if control(sys.argv[2]) else 3)
    elif cmd == "run":
        qdir, scheme, K, budget, shard, nshards, cap = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
        deadline = None if sys.argv[9] == "-" else float(sys.argv[9])
        seed = None if sys.argv[10] == "none" else int(sys.argv[10])
        sets_file = sys.argv[11] if len(sys.argv) > 11 else None
        run(qdir, scheme, K, budget, shard, nshards, cap, deadline, seed, sets_file)
