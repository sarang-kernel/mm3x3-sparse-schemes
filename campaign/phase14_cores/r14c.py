"""r14c.py -- Phase 14 (PREREG_phase14.md): the pattern-level rebuilds of r14x.py (Phase 13) with certificate-core
no-goods (core_nogoods.py).

r14x.py enumerates every admissible pattern of a freed set (cap CAP) and then decides each.  Here the enumeration child
is replaced by the cegar child: a pattern with an R17 certificate cell whose D is +-1 is excluded together with every
pattern that agrees with it, slot by slot, on the cells of that certificate (its core); only the other ('residual')
patterns are decided by r14x's steps (R17 child, then the pattern-solver child), at most CAP of them.  A core stands in
the row's detail for the pattern that produced it, with verdict infeasible_all_fields, its certificate cell, D and core
cells; 'patterns' therefore counts cores plus residual patterns, not admissible patterns.  The other differences from
r14x.close_set: the certificate of each enumerated pattern runs inside the cegar child (limit 900 s per pattern, then
the pattern is residual), so the enumeration limit covers certificate time; a freed set with more than MAX_PATTERNS
patterns seen is NOT_EXHAUSTED; SET_DECIDE_BUDGET applies to the residual decisions only; a set closed with at least one
core is re-solved by a second solver in its own child (core_nogoods.second_solver, limit 3,600 s): SAT makes it an ERROR,
a time-out UNDECIDED.  Everything else -- sets, orbit representatives, order, shards, headers, resume, STOP and
deadline, CPU files, the 1-in-100 second-solver sample of UNSAT sets, HIT files, statuses -- is r14x's own code.
install() replaces three attributes of the imported r14x module before r14x.run is called:
  close_set   -> close_set_c (below), so r14x.attempt and r14x.run use it;
  SCHEMES     -> adds the library patterns of library/library.json (name -> 0/1 pattern file); code_sha hashes them;
  INSTRUMENT  -> adds this file, core_nogoods.py, run_q14.sh, summarize14.py, c_sets.py, p14_driver.sh,
                 library/library.json, library/library_index.json and results/k5_counts.json, so r14x.code_sha (gate and
                 headers) covers the new code and data.
It first checks that the imported r14x.py and summarize13.py are the Phase 13 files pinned in the ledger and that
r14x.code_sha() of the uninstalled module (every deciding file and scheme file) is the value of Phase 13's controls.  r14x.py is
not changed.

Usage:  python r14c.py control OUT.json      (r14x.control on the uninstalled module, then install() and k1 to k16)
        python r14c.py run QDIR SCHEME K BUDGET SHARD NSHARDS CAP DEADLINE|- SEED|none [SETS.json]   (as r14x.py)
        python r14c.py code_sha
        python r14c.py cegar | xcore          (internal child steps: JSON on stdin, JSON line on stdout)
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "GOTO_NUM_THREADS"):
    os.environ.setdefault(_v, "1")                         # one thread per process (Phase 13, ledger 582)
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P13 = os.path.join(os.path.dirname(HERE), "phase13_patterns")
sys.path.insert(0, P13)
sys.path.insert(0, HERE)
import r14x as X  # noqa: E402
import core_nogoods as CN  # noqa: E402

PINNED = {"r14x.py": "0439f9ec61f09122d912463f83cacdf02d779842644a8d51c1baa4de92cc3411",
          "summarize13.py": "b147a8628f437b7c6e801315d18b94375eff10719c7ef1f22cc550fec0a8d514"}
SR, cnf_x, cpu_now, masks, run_child = X.SR, X.cnf_x, X.cpu_now, X.masks, X.run_child
DECIDE_TIMEOUT, SET_DECIDE_BUDGET = X.DECIDE_TIMEOUT, X.SET_DECIDE_BUDGET
LAST_CHILD, PROGRESS, _proc_cpu, _child_setup = X.LAST_CHILD, X.PROGRESS, X._proc_cpu, X._child_setup
CEGAR_TIMEOUT = 7200          # seconds, hard wall limit of the cegar child (as r14x.ENUM_TIMEOUT)
CEGAR_TIME_LIMIT = 6000       # the child's own limit, checked before each SAT call
CERT_LIMIT = 900              # seconds per R17 certificate inside the cegar child (as r14x.DECIDE_TIMEOUT), and never past
CERT_END = 7000               #   CERT_END seconds after the child started, so that the child reports before its hard limit
MAX_PATTERNS = 20000          # patterns seen (cores plus residual) per freed set; beyond: NOT_EXHAUSTED
XCORE_TIMEOUT = 3600          # seconds, hard limit of the second-solver child of a set closed with cores (as r14x's)
P13_GATE_CODE_SHA = "feadfa5163876b9c82aa2347f2c55b7635d6052c5ffaa4014e39108f3526c680"   # Phase 13 controls.json, ledger 579
LIB = os.path.join(HERE, "library", "library.json")
CLOSE_SET_PLAIN = X.close_set
INSTALLED = {"done": False}


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def install():
    """Check the Phase 13 files, then replace close_set and extend SCHEMES and INSTRUMENT of the r14x module (once)."""
    if INSTALLED["done"]:
        return
    for name, want in PINNED.items():
        got = sha_file(os.path.join(P13, name))
        if got != want:
            raise SystemExit("%s is not the pinned Phase 13 file: %s" % (name, got))
    if X.code_sha() != P13_GATE_CODE_SHA:                # every shared deciding file and scheme file is Phase 13's
        raise SystemExit("the Phase 13 instrument in this tree differs from the one pinned in ledger entry 579")
    X.close_set = close_set_c
    lib = json.load(open(LIB))
    for name, rel in sorted(lib.items()):
        assert name not in ("R", "S139"), "library name clashes with a Phase 13 scheme"
        X.SCHEMES[name] = os.path.join(HERE, "library", rel)
    for p in (os.path.abspath(__file__), os.path.join(HERE, "core_nogoods.py"), os.path.join(HERE, "run_q14.sh"),
              os.path.join(HERE, "summarize14.py"), os.path.join(HERE, "c_sets.py"), os.path.join(HERE, "p14_driver.sh"), LIB,
              os.path.join(HERE, "library", "library_index.json"), os.path.join(HERE, "results", "k5_counts.json")):
        if p not in X.INSTRUMENT:
            X.INSTRUMENT.append(p)
    INSTALLED["done"] = True


def close_set_c(s, freed, budget, cap, qdir=None, stop=None, scheme_path=None):
    """r14x.close_set with the enumeration child replaced by the cegar child (core no-goods); the residual patterns are
    decided as in r14x.  Returns the row; status
    INTERRUPTED if STOP or the deadline came first."""
    t0, c0 = time.time(), cpu_now()

    def row(**kw):
        kw.update(freed=list(freed), budget=budget, wall_s=round(time.time() - t0, 2), cpu_s=round(cpu_now() - c0, 2))
        return kw
    cl, y, _ = cnf_x(s, freed, budget)
    if cl is None:                                        # the kept supports alone exceed the budget
        return row(status="UNSAT", patterns=0, verdicts=[], excepted_primes=[], detail=[], trivial=True)
    e, why = run_child_c("cegar", {"s": masks(s), "freed": list(freed), "budget": budget, "cap": cap, "time_limit": CEGAR_TIME_LIMIT,
                                   "cert_limit": CERT_LIMIT, "cert_end": CERT_END, "max_patterns": MAX_PATTERNS}, CEGAR_TIMEOUT, stop)
    if why == "stopped":
        return row(status="INTERRUPTED")
    if why == "timeout":
        return row(status="UNDECIDED", reason="cegar_timeout_%d_s" % CEGAR_TIMEOUT, patterns=None, verdicts=[], detail=[], child=e)
    if why == "no_output":
        return row(status="ERROR", error="cegar child gave no output", child=e)
    if e["state"] == "INTERRUPTED":
        return row(status="INTERRUPTED")
    if e["state"] == "TIME":
        return row(status="UNDECIDED", reason="cegar_time_limit_%d_s" % CEGAR_TIME_LIMIT, patterns=None, verdicts=[], detail=[],
                   cores=len(e["cores"]), patterns_seen=e["patterns_seen"])
    xc = None
    if e["state"] == "EXHAUSTED" and e["cores"]:
        x, whyx = run_child_c("xcore", {"s": masks(s), "freed": list(freed), "budget": budget, "cores": e["cores"],
                                        "residual": e["residual"]}, XCORE_TIMEOUT, stop)
        if whyx == "stopped":
            return row(status="INTERRUPTED")
        xc = whyx.upper() if whyx else x["answer"]
        if xc == "SAT":
            return row(status="ERROR", error="second solver disagrees on a set closed with cores", cores=len(e["cores"]),
                       patterns_seen=e["patterns_seen"], xcheck_cores=xc)
        if xc != "UNSAT":
            return row(status="UNDECIDED", reason="second_solver_" + xc.lower(), patterns=None, verdicts=[], detail=[],
                       cores=len(e["cores"]), patterns_seen=e["patterns_seen"], xcheck_cores=xc)
    bits_list, state = e["residual"], e["state"]
    # every core no-good stands for the pattern that produced it, refuted over every field by its certificate cell (D = +-1)
    pats = [dict(verdict="infeasible_all_fields", core=True, cert_cell=c["cell"], cert_D=[c["D"]], core_cells=c["cells"],
                 freed_rows=c["freed_rows"]) for c in e["cores"]]
    spent = 0.0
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
               excepted_primes=sorted({q for p in pats for q in p.get("excepted_primes", [])}), detail=pats,
               cores=len(e["cores"]), residual=len(bits_list), patterns_seen=e["patterns_seen"], cert_errors=e.get("cert_errors", 0),
               cert_timeouts=e.get("cert_timeouts", 0), xcheck_cores=xc, cegar_s=e.get("seconds"), cap_reason=e.get("cap_reason"))


def run_child_c(step, payload, limit, stop=None):
    """r14x.run_child for the child steps of this file: run 'python r14c.py STEP' with PAYLOAD on stdin, in its own session, with a memory limit and a parent-death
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


def child_cegar(d):
    t0 = time.time()
    return CN.cegar(d["s"], d["freed"], d["budget"], d["cap"], d["time_limit"], cert_limit=d["cert_limit"],
                    max_patterns=d["max_patterns"], hard_end=t0 + d["cert_end"])


def child_xcore(d):
    return {"answer": CN.second_solver(d["s"], d["freed"], d["budget"], d["cores"], [[list(r) for r in b] for b in d["residual"]])}


def gone(pid):
    """True if PID has exited or is a zombie (as r14x control c17)."""
    try:
        st = open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()[0]
        return st == "Z"
    except FileNotFoundError:
        return True


def children_of(pid):
    return [int(x) for x in subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()]


def bits_of(rows):
    return [[int(ch) for ch in row] for row in rows]


def is_unit(D):
    """D is an integer equal to +1 or -1 (the predicate of core_nogoods.cert_cores)."""
    return (isinstance(D, int) or (hasattr(D, "denominator") and D.denominator == 1)) and abs(int(D)) == 1


def control_cores(outp):
    """Core controls k1 to k16 (PREREG_phase14.md Section 3), on the installed module.  Writes OUT, returns all_ok."""
    import signal
    global CEGAR_TIME_LIMIT, CERT_LIMIT, MAX_PATTERNS
    out, ok = {}, {}
    R = X.load_txt(X.SCHEMES["R"])
    S139 = X.load_txt(X.SCHEMES["S139"])
    res_dir = os.path.join(HERE, "results")
    os.makedirs(res_dir, exist_ok=True)
    tmp = os.path.join(res_dir, "ctl14_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
    os.makedirs(tmp)
    # k1: the four SAT freed sets of R14 are ALL_REFUTED with at least one core each, only infeasible_all_fields, no
    # certificate error, second solver UNSAT
    k1 = [close_set_c(R, list(fr), 137, 1000) for fr in X.PHASE11_SETS]
    out["k1"] = [{k: r.get(k) for k in ("freed", "status", "patterns", "cores", "residual", "verdicts", "cert_errors", "xcheck_cores")} for r in k1]
    ok["k1"] = all(r["status"] == "ALL_REFUTED" and r["cores"] >= 1 and r["verdicts"] == ["infeasible_all_fields"]
                   and r["cert_errors"] == 0 and r["xcheck_cores"] == "UNSAT" for r in k1)
    # k2: {3, 8, 9, 16, 22} (NOT_EXHAUSTED in Phase 13 Q1 at cap 1000) is ALL_REFUTED
    k2 = close_set_c(R, [3, 8, 9, 16, 22], 137, 1000)
    out["k2"] = {k: k2.get(k) for k in ("status", "patterns", "cores", "residual", "verdicts", "wall_s", "cert_errors", "xcheck_cores")}
    ok["k2"] = (k2["status"] == "ALL_REFUTED" and k2["cores"] >= 1 and k2["verdicts"] == ["infeasible_all_fields"]
                and k2["cert_errors"] == 0 and k2["xcheck_cores"] == "UNSAT")
    core_rows = [(tuple(x["freed"]), x) for x in k1] + [((3, 8, 9, 16, 22), k2)]
    # k3: sampled soundness: up to 20 other admissible patterns agreeing with each core of k1 and k2 carry its certificate
    checked, fails, ncores = 0, 0, 0
    for fr, r in core_rows:
        for p in r["detail"]:
            if p.get("core"):
                n, fl, _ = CN.verify_core(R, list(fr), 137, bits_of(p["freed_rows"]),
                                          (tuple(p["cert_cell"]), p["cert_D"][0], [tuple(c) for c in p["core_cells"]]), nsamples=20)
                checked += n
                fails += len(fl)
                ncores += 1
    out["k3"] = dict(cores=ncores, checked=checked, failures=fails)
    ok["k3"] = fails == 0 and checked >= 50
    # k4: the one admissible pattern of control c1 (R's own pattern) is residual and SOLVED, never a core
    s139s = X.load_txt(os.path.join(X.P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
    k4 = close_set_c(s139s, [1, 2, 9], 138, 50)
    out["k4"] = {k: k4.get(k) for k in ("status", "patterns", "cores", "residual")}
    ok["k4"] = k4["status"] == "SOLVED" and k4["cores"] == 0 and k4["residual"] == 1
    # k5: exact semantics on six sets with 14 to 197 admissible patterns (counts from Phase 13 rows, results/k5_counts.json):
    # plain enumeration gives the recorded counts; every plain pattern is residual or agrees with a core; the clause of
    # every core excludes exactly the plain patterns that agree with it (tested by a solver on the clause itself); every
    # excluded pattern has that core's certificate cell with D = +-1; the second solver answers UNSAT
    want = json.load(open(os.path.join(HERE, "results", "k5_counts.json")))["counts"]
    wantR = sorted(k for k, w in want.items() if w.get("scheme", "R") == "R")     # the six sets of R (k7 part B uses them)
    k5, core_bank = [], []
    for key, w in sorted(want.items()):
        fr = [int(x) for x in key.split(",")]
        sc = w.get("scheme", "R")
        s5 = {"R": R, "S139": S139}[sc]
        plain, st = X.enumerate_patterns(s5, fr, 137, 5000)
        cg = CN.cegar(s5, fr, 137, 5000, 3000, cert_limit=CERT_LIMIT)
        cores = [([tuple(c) for c in x["cells"]], bits_of(x["freed_rows"]), tuple(x["cell"])) for x in cg["cores"]]
        core_bank += [(fr, c, sc) for c in cores]
        resid = {json.dumps(b) for b in cg["residual"]}
        unacc, sem_bad, cert_bad, excluded = 0, 0, 0, 0
        for Q in plain:
            ag = [c for c in cores if CN.agrees(Q, c[0], c[1])]
            for c in cores:
                if CN.clause_excludes(c[0], c[1], Q) != CN.agrees(Q, c[0], c[1]):
                    sem_bad += 1
            if not ag and json.dumps(Q) not in resid:
                unacc += 1
            if ag:
                excluded += 1
                cert = CN.R17.certificate([tuple(p) for p in SR.positions(s5, fr, Q)])
                cells_ok = {tuple(ce["cell"]) for ce in cert.get("certificates", []) if is_unit(ce["D"])}
                if not all(c[2] in cells_ok for c in ag):
                    cert_bad += 1
        xs = CN.second_solver(s5, fr, 137, cg["cores"], cg["residual"]) if cg["cores"] else None
        k5.append(dict(scheme=sc, freed=fr, plain=len(plain), plain_state=st, want=w["patterns"], cegar_state=cg["state"], cores=len(cores),
                       residual=len(cg["residual"]), excluded=excluded, unaccounted=unacc, clause_mismatch=sem_bad, certificate_missing=cert_bad,
                       cert_errors=cg["cert_errors"], xcheck=xs))
    out["k5"] = k5
    ok["k5"] = (len(k5) == 7 and sum(1 for x in k5 if x["scheme"] == "S139") == 1 and all(x["plain"] == x["want"] and x["plain_state"] == "EXHAUSTED" and x["cegar_state"] == "EXHAUSTED"
                                     and x["unaccounted"] == 0 and x["clause_mismatch"] == 0 and x["certificate_missing"] == 0
                                     and x["cert_errors"] == 0 and x["excluded"] >= 1 and x["xcheck"] == "UNSAT" for x in k5))
    # k5b: the clause on patterns that do not agree: for every core of k5, 300 random assignments and every single-bit
    # change of the refuted pattern at a coordinate of a core cell; the clause must exclude exactly the agreeing ones,
    # with at least 1,000 non-agreeing assignments tested
    rng = random.Random(53)
    pairs, mism = 0, 0
    for fr, (cells, ref, _), _sc in core_bank:
        tests = [[[rng.randint(0, 1) for _ in range(27)] for _ in range(len(fr))] for _ in range(300)]
        coords = sorted({c for (i, j, k) in cells for c in (i, 9 + j, 18 + k)})
        for f in range(len(fr)):
            for c in coords:
                b = [row[:] for row in ref]
                b[f][c] ^= 1
                tests.append(b)
        for Q in tests:
            a_ = CN.agrees(Q, cells, ref)
            pairs += not a_
            mism += CN.clause_excludes(cells, ref, Q) != a_
    out["k5b"] = dict(cores=len(core_bank), non_agreeing_tested=pairs, mismatches=mism)
    ok["k5b"] = mism == 0 and pairs >= 1000
    # k6 (recorded, not gated): the power of k3's sampled check: with one binomial cell, or the certificate cell, dropped
    # from a core of k2 or of k5, how many sampled agreeing patterns lack the certificate (the development run found 0 of
    # 483 and 1 of 162: the sampled check has little power against a missing cell, so the exactness of the cores rests on
    # k5 and k5b)
    drop = {"binomial": [0, 0], "certificate_cell": [0, 0]}
    bank = [(fr, ([tuple(c) for c in p["core_cells"]], bits_of(p["freed_rows"]), tuple(p["cert_cell"])))
            for fr, r in core_rows[4:] for p in r["detail"] if p.get("core")] + [(fr, x) for fr, x, sc in core_bank if sc == "R"]
    try:
        for fr, (cells, ref, cell) in bank:
            for c in cells:
                kind = "certificate_cell" if c == cell else "binomial"
                rest = [x for x in cells if x != c]
                n, fl, _ = CN.verify_core(R, list(fr), 137, ref, (cell, 1, rest), nsamples=10)
                drop[kind][0] += n
                drop[kind][1] += len(fl)
        out["k6_recorded"] = {k: dict(checked=v[0], failures=v[1]) for k, v in drop.items()}   # power of k3's sampling; not gated
    except Exception as e:                                   # k6 is recorded only; its failure does not stop the controls
        out["k6_recorded"] = dict(error=repr(e)[:300])
    # k7: feasible patterns are never excluded: at the budget equal to a known scheme's support, its own pattern agrees
    # with no core found, and is residual whenever the set is exhausted: R at 138 on 20 freed quadruples, S139 at 139 on
    # 15 freed triples, and on one freed triple each the 27 library patterns of support at most 141 and every fifth of the
    # other 115 (50 patterns); gated for R, S139 and library patterns written from an exact scheme; at least 10 exhausted
    # tests, 3 of them library patterns
    rng = random.Random(57)
    tests = [("R", R, 138, fr, True) for fr in rng.sample(SR.orbit_reps(4, SR.automorphisms(R)), 20)]
    tests += [("S139", S139, 139, fr, True) for fr in rng.sample(SR.orbit_reps(3, SR.automorphisms(S139)), 15)]
    idx = json.load(open(os.path.join(HERE, "library", "library_index.json")))["patterns"]
    chosen = [x for x in idx if x["support"] <= 141] + [x for i, x in enumerate(x for x in idx if x["support"] > 141) if i % 5 == 0]
    for x in chosen:
        s = X.load_txt(X.SCHEMES[x["name"]])
        tests.append((x["name"], s, x["support"], tuple(sorted(rng.sample(range(23), 3))), bool(x.get("exact_scheme_source"))
                      and not x["file_from"].startswith("gpu_off_known")))
    def own_test(own, cores):
        """(own_excluded, drops): own_excluded is true if R17's own pattern agrees with a core or the core's clause excludes
        it (both are tested, so the result does not depend on when the own pattern was met); drops counts, over every
        core and every one of its cells, the cores with that cell removed that the own pattern would agree with (binomial
        cells and certificate cells apart), a record of how close the own pattern comes to each core."""
        hit, drops = False, {"binomial": [0, 0], "certificate_cell": [0, 0]}
        for x in cores:
            cells, ref = [tuple(c) for c in x["cells"]], bits_of(x["freed_rows"])
            if CN.agrees(own, cells, ref) or CN.clause_excludes(cells, ref, own):
                hit = True
            for cc in cells:
                kind = "certificate_cell" if cc == tuple(x["cell"]) else "binomial"
                drops[kind][0] += 1
                drops[kind][1] += CN.agrees(own, [y for y in cells if y != cc], ref)
        return hit, {k: dict(drops=v[0], own_would_agree=v[1]) for k, v in drops.items()}
    k7 = []
    for name, s, b, fr, gated in tests:
        own = sorted([[1 if s[t][c] else 0 for c in range(27)] for t in fr])
        cg = CN.cegar(s, list(fr), b, 1000, 120, cert_limit=CERT_LIMIT)
        hit, drops = own_test(own, cg["cores"])
        k7.append(dict(scheme=name, budget=b, freed=list(fr), gated=gated, state=cg["state"], cores=len(cg["cores"]),
                       residual=len(cg["residual"]), own_residual=own in cg["residual"], own_excluded=hit, drops=drops))
    # part B: R at budget 138 on the ten freed sets that have many refuted patterns at budget 137 (the six of k5 and the
    # four NOT_EXHAUSTED sets of Q1): cores are found there, and R's own pattern (feasible, support 138) must never agree
    # with one and must be residual whenever the set is exhausted
    k7b = []
    for key in wantR + ["3,8,9,16,22", "3,8,14,16,22", "3,8,11,16,22", "3,8,16,20,22"]:
        fr = [int(x) for x in key.split(",")]
        own = sorted([[1 if R[t][c] else 0 for c in range(27)] for t in fr])
        cg = CN.cegar(R, fr, 138, 1000, 900, cert_limit=CERT_LIMIT)
        hit, drops = own_test(own, cg["cores"])
        k7b.append(dict(scheme="R", budget=138, freed=fr, gated=True, state=cg["state"], cores=len(cg["cores"]), residual=len(cg["residual"]),
                        own_residual=own in cg["residual"], own_excluded=hit, drops=drops))
    out["k7"] = k7
    out["k7b"] = k7b
    g = [x for x in k7 + k7b if x["gated"]]
    ex = [x for x in g if x["state"] == "EXHAUSTED"]
    ok["k7"] = (len(k7) == 85 and len(k7b) == 10 and not any(x["own_excluded"] for x in g) and all(x["own_residual"] for x in ex)
                and len(ex) >= 10 and sum(1 for x in ex if x["scheme"] not in ("R", "S139")) >= 3
                and sum(1 for x in k7b if x["cores"] >= 1) >= 5
                and all(x["state"] == "EXHAUSTED" and x["own_residual"] for x in k7b))
    out["k7_drops_recorded"] = {k: dict(drops=sum(x["drops"][k]["drops"] for x in k7 + k7b),
                                        own_would_agree=sum(x["drops"][k]["own_would_agree"] for x in k7 + k7b))
                                for k in ("binomial", "certificate_cell")}   # recorded, not gated
    out["k7_ungated_own_excluded"] = [x for x in k7 if not x["gated"] and x["own_excluded"]]
    # k8: end-to-end runs of this file in subprocesses: the k1 sets on R, and three freed triples of library pattern L000;
    # headers carry the installed code SHA-256 and the scheme name, rows are decided
    q8, sf8 = os.path.join(tmp, "k8a"), os.path.join(tmp, "k8a.json")
    json.dump(X.PHASE11_SETS, open(sf8, "w"))
    subprocess.run([sys.executable, os.path.abspath(__file__), "run", q8, "R", "4", "137", "0", "1", "1000", "-", "none", sf8],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
    h8, r8, _ = X.read_shards(q8)
    q8b, sf8b = os.path.join(tmp, "k8b"), os.path.join(tmp, "k8b.json")
    json.dump([[0, 1, 2], [5, 9, 17], [10, 11, 22]], open(sf8b, "w"))
    subprocess.run([sys.executable, os.path.abspath(__file__), "run", q8b, "L000", "3", "137", "0", "1", "1000", "-", "none", sf8b],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
    h8b, r8b, _ = X.read_shards(q8b)
    cs = X.code_sha()
    out["k8"] = dict(a=dict(headers=len(h8), sha_ok=bool(h8) and h8[0].get("code_sha256") == cs, rows=[(r["status"], r.get("cores")) for r in r8]),
                     b=dict(headers=len(h8b), scheme=h8b[0].get("scheme") if h8b else None, sha_ok=bool(h8b) and h8b[0].get("code_sha256") == cs,
                            rows=[r["status"] for r in r8b]))
    ok["k8"] = (out["k8"]["a"]["sha_ok"] and len(r8) == 4 and all(r["status"] == "ALL_REFUTED" and (r.get("cores") or 0) >= 1 for r in r8)
                and out["k8"]["b"]["sha_ok"] and out["k8"]["b"]["scheme"] == "L000" and len(r8b) == 3
                and all(r["status"] in ("UNSAT", "ALL_REFUTED") for r in r8b))
    # k9 and k10: a shard killed while its cegar child runs leaves no child; a STOP written while it runs gives an
    # INTERRUPTED row with its CPU time and leaves no child (the c17 set, k = 6, about 100 s of SAT)
    res = {}
    for case in ("kill", "stop"):
        tk = os.path.join(tmp, "k9_" + case)
        os.makedirs(tk)
        sfk = os.path.join(tk, "sets.json")
        json.dump([[3, 5, 6, 7, 12, 21]], open(sfk, "w"))
        qk = os.path.join(tk, "q")
        pk = subprocess.Popen([sys.executable, os.path.abspath(__file__), "run", qk, "R", "6", "137", "0", "1", "1000", "-", "none", sfk],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        kids = []
        for _ in range(60):
            time.sleep(1)
            kids = children_of(pk.pid)
            if kids:
                break
        cmd = open("/proc/%d/cmdline" % kids[0]).read().replace("\0", " ") if kids else ""
        time.sleep(5)
        if case == "kill":
            pk.send_signal(signal.SIGKILL)
            pk.wait()
        else:
            open(os.path.join(qk, "STOP"), "w").write("control k10\n")
            try:
                pk.wait(timeout=60)
            except subprocess.TimeoutExpired:
                pk.kill()
                pk.wait()
        time.sleep(3)
        left = [k for k in kids if not gone(k)]
        rows = X.read_shards(qk)[1] if os.path.isdir(qk) else []
        res[case] = dict(children=len(kids), child_is_cegar=" cegar" in cmd, left=len(left), rows=[(r["status"], r.get("cpu_s")) for r in rows])
    out["k9_k10"] = res
    ok["k9"] = res["kill"]["children"] >= 1 and res["kill"]["child_is_cegar"] and res["kill"]["left"] == 0
    ok["k10"] = (res["stop"]["children"] >= 1 and res["stop"]["child_is_cegar"] and res["stop"]["left"] == 0 and len(res["stop"]["rows"]) == 1
                 and res["stop"]["rows"][0][0] == "INTERRUPTED" and (res["stop"]["rows"][0][1] or 0) > 0)
    # k11: the cegar child is killed at its hard limit (0.5 s here) and leaves no process
    e, why = run_child_c("cegar", {"s": masks(R), "freed": [3, 5, 6, 7, 12, 21], "budget": 137, "cap": 1000, "time_limit": CEGAR_TIME_LIMIT,
                                   "cert_limit": CERT_LIMIT, "cert_end": CERT_END, "max_patterns": MAX_PATTERNS}, 0.5)
    time.sleep(1)
    pid = LAST_CHILD.get("pid")
    out["k11"] = dict(why=why, child_gone=gone(pid) if pid else None)
    ok["k11"] = why == "timeout" and bool(pid) and gone(pid)
    # k12: the second solver in both directions: UNSAT on the 12 sets of k1, k2 and k5 with their cores; SAT on {3, 8, 16, 22}
    # without its core and on k2's set with any one of its cores withheld (for at least one core)
    xs = [r.get("xcheck_cores") for r in k1] + [k2.get("xcheck_cores")] + [x["xcheck"] for x in k5]
    sat_free = CN.second_solver(R, [3, 8, 16, 22], 137, [], [])
    k2c = [dict(cell=p["cert_cell"], D=p["cert_D"][0], cells=p["core_cells"], freed_rows=p["freed_rows"]) for p in k2["detail"] if p.get("core")]
    withheld = [CN.second_solver(R, [3, 8, 9, 16, 22], 137, k2c[:i] + k2c[i + 1:], []) for i in range(len(k2c))]
    out["k12"] = dict(unsat_side=xs, without_core=sat_free, k2_one_withheld=withheld)
    ok["k12"] = len(xs) == 12 and all(x == "UNSAT" for x in xs) and sat_free == "SAT" and "SAT" in withheld
    # k13 to k16: the result-bearing branches: residual cap (cap 0 -> NOT_EXHAUSTED), pattern cap (MAX_PATTERNS 3 on k2's
    # set, 7 patterns -> NOT_EXHAUSTED), cegar's own time limit (0 s -> UNDECIDED cegar_time_limit), certificate time-out
    # (1 ms -> the pattern is residual and decided by the R17 child: ALL_REFUTED without core)
    k13 = close_set_c(s139s, [1, 2, 9], 138, 0)
    saved = (CEGAR_TIME_LIMIT, CERT_LIMIT, MAX_PATTERNS)
    try:
        MAX_PATTERNS = 3
        k14 = close_set_c(R, [3, 8, 9, 16, 22], 137, 1000)
        MAX_PATTERNS = saved[2]
        CEGAR_TIME_LIMIT = 0
        k15 = close_set_c(R, [3, 8, 16, 22], 137, 1000)
        CEGAR_TIME_LIMIT = saved[0]
        CERT_LIMIT = 0.001
        k16 = close_set_c(R, [3, 8, 11, 16], 137, 1000)
    finally:
        CEGAR_TIME_LIMIT, CERT_LIMIT, MAX_PATTERNS = saved
    out["k13_k16"] = {n: {k: r.get(k) for k in ("status", "reason", "patterns", "cores", "residual", "cert_timeouts", "verdicts", "cap_reason")}
                      for n, r in (("k13", k13), ("k14", k14), ("k15", k15), ("k16", k16))}
    ok["k13"] = k13["status"] == "NOT_EXHAUSTED" and k13.get("cap_reason") == "residual"
    ok["k14"] = k14["status"] == "NOT_EXHAUSTED" and k14.get("cap_reason") == "patterns"
    ok["k15"] = k15["status"] == "UNDECIDED" and str(k15.get("reason", "")).startswith("cegar_time_limit")
    ok["k16"] = (k16["status"] == "ALL_REFUTED" and k16["cores"] == 0 and (k16.get("cert_timeouts") or 0) >= 1
                 and k16["verdicts"] == ["infeasible_all_fields"])
    res = dict(all_ok=all(ok.values()), ok=ok, out=out, control_dir=os.path.relpath(tmp, HERE))
    json.dump(res, open(outp, "w"), indent=1)
    return res["all_ok"]


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "control":
        a = X.control(sys.argv[2] + ".r14x.json")          # the frozen Phase 13 controls, on the uninstalled module
        install()
        b = control_cores(sys.argv[2] + ".cores.json")
        import platform
        import sympy
        import pysat
        res = dict(all_ok=bool(a and b), r14x_controls_ok=bool(a), core_controls_ok=bool(b), code_sha256=X.code_sha(),
                   python=os.path.realpath(sys.executable),
                   versions={"python": platform.python_version(), "sympy": sympy.__version__, "pysat": getattr(pysat, "__version__", "?")},
                   r14c_sha256=sha_file(os.path.abspath(__file__)), core_nogoods_sha256=sha_file(os.path.join(HERE, "core_nogoods.py")),
                   r14x_ok=json.load(open(sys.argv[2] + ".r14x.json")).get("ok"),
                   cores_ok=json.load(open(sys.argv[2] + ".cores.json")).get("ok"), at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        json.dump(res, open(sys.argv[2], "w"), indent=1)
        sys.exit(0 if res["all_ok"] else 3)
    install()
    if cmd in ("cegar", "xcore"):
        d = json.loads(sys.stdin.read())
        print(json.dumps(child_cegar(d) if cmd == "cegar" else child_xcore(d)))
    elif cmd == "code_sha":
        print(X.code_sha())
    elif cmd == "run":
        a = sys.argv
        X.run(a[2], a[3], int(a[4]), int(a[5]), int(a[6]), int(a[7]), int(a[8]), None if a[9] == "-" else float(a[9]),
              None if a[10] == "none" else int(a[10]), a[11] if len(a) > 11 else None)
    else:
        raise SystemExit("unknown command " + cmd)
