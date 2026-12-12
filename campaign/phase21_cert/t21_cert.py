"""t21_cert.py -- checks of the Phase 21 switch in the copy and of cert21.py with the real tools and the real copy
(PREREG_phase21.md Section 8; not scored).  Prints one line per check and CERT21_OK if all pass; exit 1 otherwise.
  python t21_cert.py      (from campaign/phase21_cert, after make_cores21.sh built ../phase21_cores and its controls passed;
                           writes only under /ephemeral/sarang/t21/<stamp>/, removed at the end when every check passes)
A  the tools' self-test (cert21.selftest) in a scratch cert folder.
B  the switch, in process (r14c.P21_PENDING off, then on): k1's four sets and k2's set give pending rows whose cores_list and
   residual_list equal the cores and residual patterns of the switch-off rows; k4 its SOLVED row; k13 to k15 their
   NOT_EXHAUSTED and UNDECIDED rows; k16 a pending row with no cores; an UNSAT set its UNSAT row; every row equal to the
   switch-off row apart from times and the P3 and P4 fields.  k1's four sets through 'r14c.py run' with P21_CERT_PENDING=1
   in the environment (the driver's way): a shard header and four pending rows equal to the in-process ones.
C  the pool on those rows (E21_CTL: k1's four from the run; E21_H: k2's, k16's and an UNSAT row whose key is 0 mod 50) and,
   with SECTION7_GO and sec7.json, the audit job of the UNSAT row and closure jobs of the switch-off k1 rows in a scratch
   Phase 17 folder: every job checked; clause digests equal to second_solver's capture, to the formula rebuilt from the row
   and to the DIMACS file read back; detail rebuild equal to the lists; a closure's digest equal to the pending digest of the
   same set; no proof left; summarize21's join gives ALL_REFUTED, tier III.
D  faults: k2's set with one core withheld (lists and detail alike) is sat, decoded to a pattern, and halts the pool; a
   checker wrapper that rejects one proof: the tail pass solves again, the same proof bytes are checked, the pool halts (two
   verdicts on the same bytes); in process: rejected then checked with other bytes is an alert, a rejected control proof a
   halt, two final rejections a halt.
E  limits: a proof limit of 1 KB (real tools: the proof outcome); tool wrappers that burn CPU in the solve and in the check,
   and exceed the memory limit in the solve (solve, check and memory outcomes); each job then checked in the tail pass, which
   reuses the kept DIMACS file; END set from the start (the tail retries are found after the last scan).
F  processes: a pool killed with SIGKILL leaves no tool process (parent-death signal); its restart kills an orphan naming the
   proof folder, removes a partial proof, and certifies the job.
G  earlier closures: the 10 Phase 17 closures of the pilot rebuilt from their rows (mode closure) have the pilot's clause
   digests (build.json) and the pattern formulas of the 3 SAT controls (mode audit) the pilot's (build_sat.json); Phase 20's
   time rule selects closures from a scratch Phase 20 folder only after P20_ENDED.
H  the caps: a cap that keeps back every job ends the pool at END with outcome cap records (not started), joined UNDECIDED
   certificate_cap; in process, the audit's cap and the Section 7 limit keep audit jobs back, not pending jobs.
"""
import glob, hashlib, json, os, re, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CORES = os.path.realpath(os.path.join(HERE, "..", "phase21_cores"))
P17REAL = os.path.realpath(os.path.join(HERE, "..", "phase17_cores"))
PILOT = os.path.realpath(os.path.join(HERE, "..", "phase20_strata", "cert"))
TOOLS_REAL = "/ephemeral/sarang/p20tools/bin"
PY = sys.executable
CERT21 = os.path.join(HERE, "cert21.py")
TMP = os.path.join("/ephemeral/sarang/t21", time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
os.makedirs(TMP)
UNIT = os.path.join(TMP, "unit")
for sub in ("cert", "proofs", "q", "p17", "p20"):
    os.makedirs(os.path.join(UNIT, sub))
os.environ.update(P21_CERT_DIR=os.path.join(UNIT, "cert"), P21_PROOFS=os.path.join(UNIT, "proofs"), P21_QROOT=os.path.join(UNIT, "q"),
                  P21_P17D=os.path.join(UNIT, "p17"), P21_P20D=os.path.join(UNIT, "p20"), P21_CORES=CORES,
                  P21_MANIFEST=os.path.join(UNIT, "none.json"), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
sys.path.insert(0, HERE)
import cert21 as C21  # noqa: E402
import summarize21 as S21  # noqa: E402

fails = []


def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name, flush=True)
    if not cond:
        fails.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


print("DIGEST cert21.py " + sha(CERT21))
print("DIGEST t21_cert.py " + sha(os.path.abspath(__file__)))
print("SCRATCH " + TMP)

# ---------------------------------------------------------------------------------------------------- A: self-test
ok("A: the tools' self-test passes (UNSAT and verified, one changed hint rejected, SAT with a witness)", C21.selftest("selftest.json") == 0)
_st = json.load(open(os.path.join(C21.CERT, "selftest.json")))
ok("A: the proof cut before its empty clause is not verified (a short write is not accepted)", _st.get("cut_line") is not None
   and _st.get("cut_verified") is False)

# ---------------------------------------------------------------------------------------------------- B: the switch
RC, X, CN = C21.instrument()
R = X.load_txt(X.SCHEMES["R"])
S139S = X.load_txt(os.path.join(X.P10, "states", "R_den8_cap142", "minsup_cap142_s139.txt"))
TIMEY = re.compile(r"(_s|seconds|_time|wall|elapsed)$")
P34 = {"p21_switch", "cores_list", "residual_list", "xcheck_skipped", "status_if_certified"}
VARY = {"status", "reason", "xcheck_cores", "rep_index", "order_pos"}
NEST = {"r17_child", "ps_child", "child"}                      # child process records (pids, times), at any level


def norm(x, drop=frozenset()):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items() if k not in drop and k not in NEST and not TIMEY.search(k)}
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x


def both(s, F, b, cap, **over):
    out = {}
    for sw in (False, True):
        saved = {k: getattr(RC, k) for k in over}
        RC.P21_PENDING = sw
        for k, v in over.items():
            setattr(RC, k, v)
        try:
            out[sw] = RC.close_set_c(s, list(F), b, cap)
        finally:
            for k, v in saved.items():
                setattr(RC, k, v)
            RC.P21_PENDING = False
    return out[False], out[True]


def same(off, on):
    return norm(off, VARY) == norm(on, VARY | P34)


def lists_equal_detail(on, off):
    dc, dr = C21.detail_lists(off)
    return (C21.norm_cores(on.get("cores_list") or []) == dc and [[list(b) for b in r] for r in on.get("residual_list") or []] == dr
            and len(on.get("cores_list") or []) == on.get("cores") and len(on.get("residual_list") or []) == on.get("residual"))


def pending_ok(on):
    return (on["status"] == "UNDECIDED" and on.get("reason") == "certificate_pending" and on.get("status_if_certified") == "ALL_REFUTED"
            and on.get("xcheck_cores") is None and on.get("xcheck_skipped") is True and on.get("p21_switch") is True)


K1 = [list(F) for F in X.PHASE11_SETS]
K2 = [3, 8, 9, 16, 22]
UNSAT_SET = [0, 1, 2, 5]                                       # UNSAT with no pattern; int(SHA-256("0,1,2,5"), 16) mod 50 = 0
assert int(hashlib.sha256(C21.key(UNSAT_SET).encode()).hexdigest(), 16) % C21.AUDIT_MOD == 0
rows = {}
for F in K1:
    rows[C21.key(F)] = both(R, F, 137, 1000)
rows["k2"] = both(R, K2, 137, 1000)
rows["k4"] = both(S139S, [1, 2, 9], 138, 50)
rows["k13"] = both(S139S, [1, 2, 9], 138, 0)
rows["k14"] = both(R, K2, 137, 1000, MAX_PATTERNS=3)
rows["k15"] = both(R, [3, 8, 16, 22], 137, 1000, CEGAR_TIME_LIMIT=0)
rows["k16"] = both(R, [3, 8, 11, 16], 137, 1000, CERT_LIMIT=0.001)
rows["unsat"] = both(R, UNSAT_SET, 137, 1000)
for n in [C21.key(F) for F in K1] + ["k2"]:
    off, on = rows[n]
    ok("B %s: switch off ALL_REFUTED with cores and second solver UNSAT; on a pending row (lists, no second solver)" % n,
       off["status"] == "ALL_REFUTED" and off["cores"] >= 1 and off.get("xcheck_cores") == "UNSAT" and "p21_switch" not in off and pending_ok(on))
    ok("B %s: cores_list and residual_list equal the switch-off row's cores and residual patterns" % n, lists_equal_detail(on, off))
    ok("B %s: the rows are equal apart from times and the P3 and P4 fields" % n, same(off, on))
off, on = rows["k4"]
ok("B k4: SOLVED both ways (one residual pattern, no core); the switch-on row carries the lists, no pending reason",
   off["status"] == on["status"] == "SOLVED" and on["cores"] == 0 and on["residual"] == 1 and on.get("reason") is None
   and on.get("xcheck_skipped") is True and lists_equal_detail(on, off) and same(off, on))
for n, st, why in (("k13", "NOT_EXHAUSTED", "residual"), ("k14", "NOT_EXHAUSTED", "patterns"), ("k15", "UNDECIDED", None)):
    off, on = rows[n]
    ok("B %s: %s both ways, no lists, the switch recorded" % (n, st),
       off["status"] == on["status"] == st and (why is None or off.get("cap_reason") == on.get("cap_reason") == why)
       and "cores_list" not in on and on.get("p21_switch") is True and same(off, on)
       and (n != "k15" or str(on.get("reason", "")).startswith("cegar_time_limit")))
off, on = rows["k16"]
ok("B k16: switch off ALL_REFUTED with no core (residual decided by R17); on a pending row with no cores",
   off["status"] == "ALL_REFUTED" and off["cores"] == 0 and off.get("xcheck_cores") is None and pending_ok(on) and on["cores_list"] == []
   and on["residual"] >= 1 and lists_equal_detail(on, off) and same(off, on))
off, on = rows["unsat"]
ok("B unsat: UNSAT both ways with no pattern, no lists", off["status"] == on["status"] == "UNSAT" and not off.get("trivial")
   and on["patterns"] == 0 and "cores_list" not in on and on.get("p21_switch") is True and same(off, on))
# the driver's way: r14c.py run with P21_CERT_PENDING=1
RUNB = os.path.join(TMP, "runB")
os.makedirs(RUNB)
sf = os.path.join(TMP, "k1_sets.json")
json.dump(K1, open(sf, "w"))
env = dict(os.environ, P21_CERT_PENDING="1")
p = subprocess.run(["nice", "-n", "19", PY, os.path.join(CORES, "r14c.py"), "run", os.path.join(RUNB, "E21_CTL"), "R", "4", "137", "0", "1",
                    "1000", "-", "none", sf], cwd=CORES, env=env, capture_output=True, text=True, timeout=3600)
hdrs, by = C21.final_rows(os.path.join(RUNB, "E21_CTL"))
ok("B run: exit 0, one header (scheme R, budget 137, the copy's code SHA-256), four pending rows",
   p.returncode == 0 and len(hdrs) == 1 and hdrs[0].get("scheme") == "R" and hdrs[0].get("budget") == 137
   and hdrs[0].get("code_sha256") == C21.CODE21 and len(by) == 4 and all(pending_ok(r) for r, h in by.values()))
ok("B run: the rows equal the in-process switch-on rows apart from times",
   all(norm(r, {"rep_index", "order_pos"}) == norm(rows[C21.key(F)][1]) for F, (r, h) in by.items()))
HDR = {k: v for k, v in hdrs[0].items() if k != "shard"} if hdrs else dict(header=True, scheme="R", budget=137)


# ---------------------------------------------------------------------------------------------------- pool scenarios
def scenario(name):
    d = os.path.join(TMP, name)
    for sub in ("cert", "q", "proofs", "p17", "p20"):
        os.makedirs(os.path.join(d, sub))
    return d


def write_q(base, q, rws, header=None):
    os.makedirs(os.path.join(base, q), exist_ok=True)
    with open(os.path.join(base, q, "shard_0.jsonl"), "w") as f:
        f.write(json.dumps(dict(header or HDR, shard=0)) + "\n")
        for r in rws:
            f.write(json.dumps(r) + "\n")


def wrappers(d, modes):
    """Tool wrappers (test only): for a proof path naming a key listed in T21_MODES at attempt 1, the selected fault."""
    t = os.path.join(d, "tools")
    os.makedirs(t)
    for tool in ("cadical", "lrat-check"):
        body = """#!/bin/bash
REAL=%s/%s
P="${@: -1}"
for kv in ${T21_MODES//;/ }; do
  k=${kv%%%%=*}; m=${kv#*=}
  if [[ "$P" == *"_${k}_"*"_a1.lrat" ]]; then
    case "$m" in
      burn_solve) [ "%s" = cadical ] && while :; do :; done ;;
      alloc_solve) [ "%s" = cadical ] && exec %s -c 'b = bytearray(8 << 30)' ;;
      hang_solve) [ "%s" = cadical ] && exec %s -c 'import time; time.sleep(3600)' "$@" ;;
      burn_check) [ "%s" = lrat-check ] && while :; do :; done ;;
      reject_check) [ "%s" = lrat-check ] && { echo "c NOT VERIFIED"; exit 1; } ;;
    esac
  fi
done
exec "$REAL" "$@"
""" % (TOOLS_REAL, tool, tool, tool, PY, tool, PY, tool, tool)
        open(os.path.join(t, tool), "w").write(body)
        os.chmod(os.path.join(t, tool), 0o755)
    return t, ";".join("%s=%s" % (C21.key(F).replace(",", "_"), m) for F, m in modes)


def pool_env(d, tools=TOOLS_REAL, limits=None, modes=""):
    env = dict(os.environ, P21_CERT_DIR=os.path.join(d, "cert"), P21_QROOT=os.path.join(d, "q"), P21_PROOFS=os.path.join(d, "proofs"),
               P21_TOOLS=tools, P21_POLL="1", P21_P17D=os.path.join(d, "p17"), P21_P20D=os.path.join(d, "p20"),
               P21_MANIFEST=os.path.join(d, "none.json"), P21_CORES=CORES, T21_MODES=modes)
    if limits:
        env["P21_LIMITS"] = json.dumps(limits)
    return env


def prepare(d, env, cap_h=50.0, plimit=6, flags=("END",), sec7_h=None):
    cd = os.path.join(d, "cert")
    subprocess.run([PY, CERT21, "selftest"], env=env, cwd=HERE, capture_output=True, timeout=600)
    json.dump({"cap_h": cap_h}, open(os.path.join(cd, "cap.json"), "w"))
    json.dump({"cpu_s": 0.0, "at": time.time()}, open(os.path.join(cd, "other_used.json"), "w"))
    open(os.path.join(cd, "pool_limit"), "w").write("%d\n" % plimit)
    if sec7_h is not None:
        json.dump({"limit_h": sec7_h, "at": time.time()}, open(os.path.join(cd, "sec7.json"), "w"))
    for f in flags:
        open(os.path.join(cd, f), "w").write("test\n")


def run_pool(d, env, timeout=5400):
    with open(os.path.join(d, "pool.out"), "a") as lg:
        p = subprocess.Popen(["nice", "-n", "19", PY, CERT21, "pool"], env=env, cwd=HERE, stdout=lg, stderr=subprocess.STDOUT)
        try:
            rc = p.wait(timeout)
        except subprocess.TimeoutExpired:
            p.kill(); p.wait(); rc = "timeout"
    return rc, recs(d)


def recs(d):
    f = os.path.join(d, "cert", "xcert.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def left(pd):
    out = subprocess.run(["pgrep", "-f", pd.rstrip("/") + "/"], capture_output=True, text=True).stdout.split()
    return [x for x in out if int(x) != os.getpid()]


def digest_of_row(r):
    s = json.loads(json.dumps(X.masks(R)))
    cl, _ = C21.captured_formula(CN, s, r["freed"], 137, C21.norm_cores(r["cores_list"]), [[list(b) for b in x] for x in r["residual_list"]])
    return C21.clause_digest(cl)


def build_good(b):
    return (b.get("ok") and b.get("captured_digest") and b.get("captured_digest") == b.get("readback_digest")
            and (b.get("own_digest") in (None, b.get("captured_digest"))))


ctl_rows = [r for F, (r, h) in sorted(by.items())]
on = {n: rows[n][1] for n in rows}
# C: the main pool
dC = scenario("C")
write_q(os.path.join(dC, "q"), "E21_CTL", ctl_rows)
write_q(os.path.join(dC, "q"), "E21_H", [on["k2"], on["k16"], on["unsat"]])
write_q(os.path.join(dC, "p17"), "E17_T", [rows[C21.key(F)][0] for F in K1])
envC = pool_env(dC)
prepare(dC, envC, flags=("END", "SECTION7_GO"), sec7_h=40.0)
rc, rr = run_pool(dC, envC)
pend = [x for x in rr if x["mode"] == "pending"]
ok("C: exit 0; 6 pending jobs, 1 audit job and 4 closure jobs, every one checked at the first attempt",
   rc == 0 and len(pend) == 6 and sum(1 for x in rr if x["mode"] == "audit") == 1 and sum(1 for x in rr if x["mode"] == "closure") == 4
   and len(rr) == 11 and all(x["outcome"] == "checked" and x["attempt"] == 1 and x["check"] == "verified" for x in rr))
ok("C: builds: captured = own = read-back digest, the DIMACS header read back, rebuild equal to the lists (pending)",
   all(build_good(x["build"]) for x in rr) and all(x["build"]["rebuild_equal"] is True for x in pend))
byrow = {(x["q"], x["key"]): x for x in pend}                 # k16's set is also one of k1's: keyed by folder and set
ok("C: each pending digest equals the formula rebuilt in this process from the row",
   all(byrow.get((q, C21.key(r["freed"])), {}).get("build", {}).get("captured_digest") == digest_of_row(r)
       for q, r in [("E21_CTL", r) for r in ctl_rows] + [("E21_H", on["k2"]), ("E21_H", on["k16"])]))
clo = {x["key"]: x for x in rr if x["mode"] == "closure"}
ok("C: a closure (switch-off row's detail) has the digest of the pending job of the same set",
   all(clo.get(C21.key(F), {}).get("build", {}).get("captured_digest") == byrow.get(("E21_CTL", C21.key(F)), {}).get("build", {}).get("captured_digest")
       for F in K1))
aud = [x for x in rr if x["mode"] == "audit"]
base, _, _ = X.cnf_x(json.loads(json.dumps(X.masks(R))), UNSAT_SET, 137, lex=True, redundant=False)
ok("C: the audit job is the UNSAT row's pattern formula alone", len(aud) == 1 and aud[0]["key"] == C21.key(UNSAT_SET)
   and aud[0]["build"]["captured_digest"] == C21.clause_digest(base))
ok("C: no proof left, every DIMACS file kept compressed, k16's formula with no core clause",
   not os.listdir(os.path.join(dC, "proofs")) and all(os.path.exists(os.path.join(x["dir"], "formula.cnf.gz")) for x in rr)
   and byrow.get(("E21_H", C21.key([3, 8, 11, 16])), {}).get("build", {}).get("cores") == 0)
recsC = S21.records(os.path.join(dC, "cert"))
J = [S21.join_row(q, tuple(r["freed"]), r, h, recsC, None, 137, "R") for q in ("E21_CTL", "E21_H")
     for F, (r, h) in C21.final_rows(os.path.join(dC, "q", q))[1].items() if r.get("reason") == "certificate_pending"]
ok("C: summarize21's join: every pending row ALL_REFUTED, tier III, ended", len(J) == 6 and all(
   j["status"] == "ALL_REFUTED" and j["tier"] == S21.TIER_III and j["ended"] for j in J))
st = json.load(open(os.path.join(dC, "cert", "state.json"))) if os.path.exists(os.path.join(dC, "cert", "state.json")) else {}
ok("C: the CPU of the pool is recorded (cpu.json = the records' sum within a second per job)",
   abs(json.load(open(os.path.join(dC, "cert", "cpu.json")))["cpu_s"] - sum(x["cpu_s"] for x in rr)) <= 1.0 * len(rr) + 1)

# D1: one core withheld
k2off, k2on = rows["k2"]
k2c = C21.detail_lists(k2off)[0]
wi = next((i for i in range(len(k2c)) if CN.second_solver(R, K2, 137, k2c[:i] + k2c[i + 1:], []) == "SAT"), None)
ok("D1: k2 has a core whose removal leaves second_solver's formula satisfiable (control k12)", wi is not None)
if wi is not None:
    w = json.loads(json.dumps(k2on))
    w["cores_list"] = [c for i, c in enumerate(w["cores_list"]) if i != wi]
    cores_seen = [i for i, x in enumerate(w["detail"]) if x.get("core")]
    w["detail"] = [x for i, x in enumerate(w["detail"]) if i != cores_seen[wi]]
    w["cores"] -= 1; w["patterns"] -= 1
    dD = scenario("D1")
    write_q(os.path.join(dD, "q"), "E21_H", [w])
    envD = pool_env(dD)
    prepare(dD, envD)
    rc, rr = run_pool(dD, envD)
    x = rr[0] if rr else {}
    dec = x.get("decode") or {}
    ok("D1: the pool halts (exit 5, POOL_HALT 'sat outcome'), outcome sat, build ok and rebuild equal",
       rc == 5 and len(rr) == 1 and x.get("outcome") == "sat" and x.get("build_ok") and x["build"]["rebuild_equal"] is True
       and "sat outcome" in open(os.path.join(dD, "cert", "POOL_HALT")).read())
    ok("D1: the model satisfies the DIMACS file, is decoded to %d freed rows and decided (%s)" % (len(K2), dec.get("verdict")),
       dec.get("model_ok") is True and len(dec.get("freed_rows") or []) == len(K2) and dec.get("verdict") not in (None, "undecided", "SOLVED"))
# D2: a rejected proof, then the same bytes checked
dD2 = scenario("D2")
write_q(os.path.join(dD2, "q"), "E21_H", [k2on])
tools, modes = wrappers(dD2, [(K2, "reject_check")])
envD2 = pool_env(dD2, tools=tools, modes=modes)
prepare(dD2, envD2)
rc, rr = run_pool(dD2, envD2)
a1 = [x for x in rr if x["attempt"] == 1]; a2 = [x for x in rr if x["attempt"] == 2]
ok("D2: attempt 1 rejected (proof kept, ALERT_*_REJECTED), the tail pass reuses the DIMACS file and its proof is checked",
   len(a1) == 1 and a1[0]["outcome"] == "rejected" and a1[0]["proof_kept"] and glob.glob(os.path.join(dD2, "cert", "ALERT_*_REJECTED"))
   and len(a2) == 1 and a2[0]["outcome"] == "checked" and a2[0]["pass_"] == "tail" and a2[0]["reused_dimacs"])
ok("D2: the same proof bytes got two verdicts: the pool halts", rc == 5 and bool(a1 and a2) and a1[0].get("proof_sha256") == a2[0].get("proof_sha256")
   and "same proof bytes" in open(os.path.join(dD2, "cert", "POOL_HALT")).read())


# D3: the record rules in process
def unit_pool(name):
    d = os.path.join(UNIT, name)
    os.makedirs(d)
    C21.CERT, C21.WORK = d, os.path.join(d, "work")
    P = C21.Pool()
    P.tools = {}
    return P, d


def rec(job, attempt, outcome, control=False, ps=None, mode="pending"):
    return dict(job=job, attempt=attempt, outcome=outcome, control=control, proof_sha256=ps, mode=mode, cpu_s=0.0)


P, d = unit_pool("D3a")
P.records = [rec("pending:E21_H:1,2:x", 1, "rejected", ps="aa"), rec("pending:E21_H:1,2:x", 2, "checked", ps="bb")]
P.after_record(P.records[-1])
ok("D3: rejected then checked with other proof bytes: an alert, no halt",
   P.halt is None and glob.glob(os.path.join(d, "ALERT_*_REJECTED_THEN_CHECKED")) and not os.path.exists(os.path.join(d, "POOL_HALT")))
P, d = unit_pool("D3b")
P.records = [rec("pending:E21_CTL:1,2:x", 1, "rejected", control=True)]
P.after_record(P.records[-1])
ok("D3: a rejected proof of a control halts", P.halt is not None and os.path.exists(os.path.join(d, "POOL_HALT")))
P, d = unit_pool("D3c")
P.records = [rec("pending:E21_H:1,2:x", 2, "rejected")]
P.after_record(P.records[-1])
h1 = P.halt
P.records.append(rec("pending:E21_H:3,4:y", 2, "rejected"))
P.after_record(P.records[-1])
ok("D3: one final rejection is an alert; the second halts", h1 is None and P.halt is not None)

# E1: proof limit of 1 KB (real tools)
dE = scenario("E1")
write_q(os.path.join(dE, "q"), "E21_H", [k2on, on["k16"]])
envE = pool_env(dE, limits={"main": dict(solve=12 * 3600, proof=1024, check=3 * 3600, mem=16 << 30)})
prepare(dE, envE)
rc, rr = run_pool(dE, envE)
a1 = [x for x in rr if x["attempt"] == 1]; a2 = [x for x in rr if x["attempt"] == 2]
ok("E1: both jobs end attempt 1 at the proof limit and are checked in the tail pass (reused DIMACS); exit 0 at END",
   rc == 0 and len(a1) == 2 and all(x["outcome"] == "limit" and x.get("limit") == "proof" for x in a1)
   and len(a2) == 2 and all(x["outcome"] == "checked" and x["pass_"] == "tail" and x["reused_dimacs"] for x in a2))
# E2: solve, check and memory outcomes (wrappers)
dE2 = scenario("E2")
k1h = [dict(r) for r in ctl_rows]                              # the k1 rows in a non-control folder
write_q(os.path.join(dE2, "q"), "E21_H", k1h)
modes_list = [(K1[0], "burn_solve"), (K1[1], "burn_check"), (K1[2], "alloc_solve")]
tools, modes = wrappers(dE2, modes_list)
envE2 = pool_env(dE2, tools=tools, modes=modes, limits={"main": dict(solve=10, proof=100 << 30, check=10, mem=4 << 30)})
prepare(dE2, envE2)
rc, rr = run_pool(dE2, envE2)
first = {x["key"]: x for x in rr if x["attempt"] == 1}
second = {x["key"]: x for x in rr if x["attempt"] == 2}
want = {C21.key(K1[0]): ("limit", "solve"), C21.key(K1[1]): ("limit", "check"), C21.key(K1[2]): ("limit", "memory_or_failure"),
        C21.key(K1[3]): ("checked", None)}
ok("E2: attempt 1: solve, check and memory outcomes and one checked job (%s)" % {k: (v.get("outcome"), v.get("limit")) for k, v in first.items()},
   rc == 0 and all((first.get(k, {}).get("outcome"), first.get(k, {}).get("limit")) == v for k, v in want.items()))
ok("E2: the three limited jobs are checked in the tail pass with the kept DIMACS file",
   len(second) == 3 and all(x["outcome"] == "checked" and x["reused_dimacs"] and x["pass_"] == "tail" for x in second.values()))
ok("E2: the memory step's peak and the steps' CPU are recorded", all(x["steps"] and all("cpu_s" in s for s in x["steps"]) for x in rr))

# F: a killed pool and its restart
dF = scenario("F")
write_q(os.path.join(dF, "q"), "E21_H", [k2on])
tools, modes = wrappers(dF, [(K2, "hang_solve")])
envF = pool_env(dF, tools=tools, modes=modes)
prepare(dF, envF, flags=())
pf = subprocess.Popen(["nice", "-n", "19", PY, CERT21, "pool"], env=envF, cwd=HERE, stdout=open(os.path.join(dF, "pool.out"), "a"), stderr=subprocess.STDOUT)
pdF = os.path.join(dF, "proofs")
t0 = time.time()
while time.time() - t0 < 600 and not left(pdF):
    time.sleep(2)
had = bool(left(pdF))
pf.send_signal(signal.SIGKILL); pf.wait()
time.sleep(3)
ok("F: the hanging solve ran and a SIGKILLed pool leaves no process naming the proof folder", had and not left(pdF))
orph = subprocess.Popen([PY, "-c", "import time; time.sleep(900)", os.path.join(pdF, "xcore_orphan_a1.lrat")], start_new_session=True)
open(os.path.join(pdF, "xcore_orphan_a1.lrat"), "w").write("1 2 0 0\n")
envF2 = dict(envF, T21_MODES="")
open(os.path.join(dF, "cert", "END"), "w").write("test\n")
json.dump({"cpu_s": 0.0, "at": time.time()}, open(os.path.join(dF, "cert", "other_used.json"), "w"))
rc, rr = run_pool(dF, envF2)
time.sleep(1)
ok("F: the restart kills the orphan, removes the partial proof and certifies the job",
   orph.poll() is not None and not os.path.exists(os.path.join(pdF, "xcore_orphan_a1.lrat")) and rc == 0
   and [x["outcome"] for x in rr] == ["checked"])

# G: earlier closures and the audit formula against the pilot
plan = json.load(open(os.path.join(PILOT, "plan.json")))
ctrls = sorted({e["key"] for e in plan["order"] if e["role"] == "control"})
satc = sorted({e["key"] for e in plan["order"] if e["role"] == "sat_control"})
e17 = {}
for q in C21.E17_C:
    qd = os.path.join(P17REAL, q)
    if os.path.isdir(qd):
        h, b = C21.final_rows(qd)
        for F, (r, hh) in b.items():
            e17[C21.key(F)] = (q, r, h[0])
G = os.path.join(TMP, "G")
gres = {}
for k in ctrls + ["sat:" + k for k in satc]:
    kk = k.split(":")[-1]
    mode = "audit" if k.startswith("sat:") else "closure"
    q, r, hd = e17[kk]
    jd = os.path.join(G, kk.replace(",", "_") + "_" + mode)
    os.makedirs(jd)
    jf = os.path.join(jd, "job.json")
    json.dump(dict(id="t", q=q, row_sha="", mode=mode, budget=hd["budget"], scheme=hd["scheme"], attempt=1, src="", row=r, freed=r["freed"]),
              open(jf, "w"))
    rcb = C21.step_build(jf)
    b = json.load(open(os.path.join(jd, "build.json")))
    pf_ = os.path.join(PILOT, "work", kk, "build_sat.json" if mode == "audit" else "build.json")
    pb = json.load(open(pf_))
    gres[k] = (rcb, b.get("captured_digest"), pb.get("digest") if mode == "audit" else pb.get("captured_digest"))
ok("G: the 10 pilot closures rebuilt from their Phase 17 rows have the pilot's clause digests",
   len(ctrls) == 10 and all(gres[k][0] == 0 and gres[k][1] == gres[k][2] for k in ctrls))
ok("G: the 3 SAT controls' pattern formulas have the pilot's digests (audit mode)",
   len(satc) == 3 and all(gres["sat:" + k][0] == 0 and gres["sat:" + k][1] == gres["sat:" + k][2] for k in satc))
# Phase 20's time rule
P, d = unit_pool("G20")
p20 = os.path.join(UNIT, "p20s"); os.makedirs(p20)
C21.P20D, C21.P17D, C21.QROOT = p20, os.path.join(UNIT, "p17"), os.path.join(UNIT, "q")
rA, rB, rC_ = (dict(rows[C21.key(F)][0]) for F in K1[:3])
rA.update(wall_s=5000.0, cegar_s=1000.0); rB.update(wall_s=2000.0, cegar_s=1500.0); rC_.update(wall_s=7100.0, cegar_s=7000.0)
write_q(p20, "E20_S37", [rA, rB, rC_])
open(os.path.join(d, "SECTION7_GO"), "w").write("t\n")
j0 = [j for j in P.source_jobs() if j["mode"] == "closure"]
open(os.path.join(d, "P20_ENDED"), "w").write("t\n")
P.cache = {}
j1 = sorted(j["key"] if "key" in j else C21.key(j["F"]) for j in P.source_jobs() if j["mode"] == "closure")
ok("G: Phase 20's closures only after P20_ENDED, and only of the second-solver or cegar class",
   j0 == [] and j1 == sorted([C21.key(K1[0]), C21.key(K1[2])]))

# H: the caps
dH = scenario("H")
write_q(os.path.join(dH, "q"), "E21_H", [k2on])
envH = pool_env(dH)
prepare(dH, envH, cap_h=10.0)
rc, rr = run_pool(dH, envH, timeout=600)
recsH = S21.records(os.path.join(dH, "cert"))
hh, bb = C21.final_rows(os.path.join(dH, "q", "E21_H"))
jh = [S21.join_row("E21_H", F, r, h, recsH, None, 137, "R") for F, (r, h) in bb.items()]
ok("H: a cap that keeps back every job: exit 0 at END, one record with outcome cap, not started, no CPU",
   rc == 0 and len(rr) == 1 and rr[0]["outcome"] == "cap" and rr[0]["steps"] == [] and rr[0]["cpu_s"] == 0.0)
ok("H: joined UNDECIDED certificate_cap, ended", len(jh) == 1 and jh[0]["status"] == "UNDECIDED" and jh[0]["reason"] == "certificate_cap" and jh[0]["ended"])
P, d = unit_pool("H2")
json.dump({"cap_h": 1000.0}, open(os.path.join(d, "cap.json"), "w"))
json.dump({"cpu_s": 0.0, "at": time.time()}, open(os.path.join(d, "other_used.json"), "w"))
ja = dict(mode="audit", pass_="main"); jp = dict(mode="pending", pass_="main"); jc = dict(mode="closure", pass_="main")
c = P.context()
ok("H2: without sec7.json audit jobs do not start and are not counted as capped", c["sec7"] is None and not P.capped(ja, c) and not P.may_start(ja, c))
P.records = [dict(mode="audit", cpu_s=190 * 3600.0)]
json.dump({"limit_h": 500.0, "at": time.time()}, open(os.path.join(d, "sec7.json"), "w"))
c = P.context()
ok("H2: the audit's cap (190 + 15 > 200 CPU-h) keeps audit jobs back, not closure or pending jobs",
   P.capped(ja, c) and not P.capped(jc, c) and not P.capped(jp, c))
json.dump({"limit_h": 200.0, "at": time.time()}, open(os.path.join(d, "sec7.json"), "w"))
P.records = [dict(mode="pending", cpu_s=190 * 3600.0)]
P.spent = 190 * 3600.0
c = P.context()
ok("H2: the Section 7 limit (190 + 15 > 200 CPU-h) keeps closure jobs back, not pending jobs", P.capped(jc, c) and not P.capped(jp, c))

print(("CERT21_OK" if not fails else "FAILED %d: %s" % (len(fails), "; ".join(fails))))
if not fails:
    shutil.rmtree(TMP, ignore_errors=True)
sys.exit(0 if not fails else 1)
