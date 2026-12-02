"""t20_cert.py -- checks of cert20.py (Phase 20, PREREG_phase20.md Sections 8 and 10; not scored).  Prints one line per check
and CERT20_OK if all pass; exit 1 otherwise.
  python t20_cert.py      (from campaign/phase20_strata, after cert/plan.json and cert/selftest.json exist)
  1. evaluate() on constructed results: pass; each fail condition; inconclusive endings; precedence.
  2. the cap path: cert20.py run in a scratch pilot folder (P20_CERT_DIR, P20_PROOFS) with the plan of cert/plan.json and a
     cap of 2 CPU-s: the running steps are killed and reaped, no step process is left, every started set reads
     'inconclusive: the pilot's CPU cap', no set starts after the cap, ENDED and pilot20.json are written, outcome inconclusive.
  3. a check of the classification of the checker's output (verified, rejected, other).
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cert20 as C  # noqa: E402

fails = []


def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


print("DIGEST cert20.py " + sha(os.path.join(HERE, "cert20.py")))
print("DIGEST t20_cert.py " + sha(os.path.abspath(__file__)))
order = json.load(open(os.path.join(HERE, "cert", "plan.json")))["order"]
ctrl = [e for e in order if e["role"] == "control"]; satc = [e for e in order if e["role"] == "sat_control"]
v1 = [e for e in order if e["role"] == "v1"]


def R(e, **kw):
    r = dict(key=e["key"], role=e["role"], answer=None, certified=False)
    r.update(kw)
    return r


cert = lambda e: R(e, answer="UNSAT", check="verified", certified=True)
allpass = [cert(e) for e in ctrl] + [R(e, answer="SAT") for e in satc] + [cert(e) for e in v1]
ok("evaluate: everything certified is a pass", C.evaluate(allpass, order)["outcome"] == "pass")
x = [cert(e) for e in ctrl[:3]] + [R(e, answer="SAT") for e in satc] + [cert(e) for e in v1[:5]]
ok("evaluate: 5 of V1 certified, the first 3 controls and the SAT controls, the rest not run is a pass", C.evaluate(x, order)["outcome"] == "pass")
x = allpass[:]; x[0] = R(ctrl[0], answer="SAT")
ok("evaluate: a control SAT fails", C.evaluate(x, order)["outcome"] == "fail")
x = allpass[:]; x[len(ctrl)] = R(satc[0], answer="UNSAT")
ok("evaluate: a SAT control UNSAT fails", C.evaluate(x, order)["outcome"] == "fail")
x = allpass[:-1] + [R(v1[-1], answer="UNSAT", check="rejected")]
ok("evaluate: a rejected proof fails (also on a V1 set)", C.evaluate(x, order)["outcome"] == "fail")
x = [cert(e) for e in ctrl] + [R(e, answer="SAT") for e in satc] + [cert(e) for e in v1[:4]] + [R(e, answer=None, outcome="inconclusive: solver time-out") for e in v1[4:]]
ev = C.evaluate(x, order)
ok("evaluate: 3 V1 time-outs are inconclusive, not fail", ev["outcome"] == "inconclusive" and ev["v1_cannot_pass"] == 0)
x = [cert(e) for e in ctrl] + [R(e, answer="SAT") for e in satc] + [cert(e) for e in v1[:4]] + [R(e, answer="SAT") for e in v1[4:]]
ev = C.evaluate(x, order)
ok("evaluate: 3 V1 sets SAT leave fewer than 5 that can pass: fail, with alerts", ev["outcome"] == "fail" and len(ev["alerts"]) == 3)
x = [cert(e) for e in ctrl[:2]] + [R(e, answer="SAT") for e in satc] + [cert(e) for e in v1]
ok("evaluate: the third control not completed is inconclusive", C.evaluate(x, order)["outcome"] == "inconclusive")
x = allpass[:]; x[1] = R(ctrl[1], answer="UNSAT", check="checker failure (rc 134, signal None)", outcome="inconclusive: checker failure")
ok("evaluate: a checker failure on a control is inconclusive (not a pass, not a fail)", C.evaluate(x, order)["outcome"] == "inconclusive")
x = allpass + [R(ctrl[3], answer="SAT")]
ok("evaluate: precedence, a fail among otherwise passing results fails", C.evaluate(x, order)["outcome"] == "fail")
x = allpass + [R(v1[0], outcome="inconclusive: the DIMACS clauses differ from second_solver's (pilot stopped)")]
ev = C.evaluate(x, order)
ok("evaluate: a construction error makes otherwise passing results inconclusive", ev["outcome"] == "inconclusive" and ev["construction_error"])
ok("evaluate: a construction error with a fail is a fail", C.evaluate(x + [R(ctrl[0], answer="SAT")], order)["outcome"] == "fail")
ok("checker output: 'c VERIFIED' verified, 'c NOT VERIFIED' rejected, other neither",
   C.verified("c x\nc VERIFIED\n") and not C.rejected("c VERIFIED\n") and C.rejected("c FAILED\nc NOT VERIFIED\n")
   and not C.verified("c NOT VERIFIED\n") and not C.verified("Segmentation fault\n") and not C.rejected("Segmentation fault\n"))
# the cap path
tmp = tempfile.mkdtemp(prefix="t20_cert.")
cd, pd = os.path.join(tmp, "cert"), os.path.join(tmp, "proofs")
os.makedirs(cd)
shutil.copy(os.path.join(HERE, "cert", "plan.json"), cd); shutil.copy(os.path.join(HERE, "cert", "selftest.json"), cd)
env = dict(os.environ, P20_CERT_DIR=cd, P20_PROOFS=pd, P20_CERT_CAP_H=str(2 / 3600), P20_CERT_POLL="1")
t0 = time.time()
p = subprocess.run([sys.executable, os.path.join(HERE, "cert20.py"), "run"], env=env, capture_output=True, text=True, timeout=1800)
res = [json.loads(l) for l in open(os.path.join(cd, "results.jsonl"))] if os.path.exists(os.path.join(cd, "results.jsonl")) else []
pil = json.load(open(os.path.join(cd, "pilot20.json"))) if os.path.exists(os.path.join(cd, "pilot20.json")) else {}
time.sleep(2)
left = subprocess.run(["pgrep", "-f", r"cert20\.py (cegar|build)|phase20_cert/r14c\.py cegar|p20tools/bin/(cadical|lrat-check)"],
                      capture_output=True, text=True).stdout.split()
ok("cap path: run exits 0, ENDED and pilot20.json written, outcome inconclusive",
   p.returncode == 0 and os.path.exists(os.path.join(cd, "ENDED")) and pil.get("evaluation", {}).get("outcome") == "inconclusive")
ok("cap path: the started sets (at most 4) read 'inconclusive: the pilot's CPU cap', none started after the cap",
   1 <= len(res) <= 4 and all(r["outcome"] == "inconclusive: the pilot's CPU cap" for r in res))
ok("cap path: no step process left, no proof file left", not left and not [f for f in os.listdir(pd)] if os.path.isdir(pd) else not left)
ok("cap path: the killed steps' CPU is recorded and cpu.json is final",
   all(r["cpu_s"] >= 0 for r in res) and json.load(open(os.path.join(cd, "cpu.json")))["running"] == [])
print("run stdout tail: " + p.stdout[-300:].replace("\n", " | "))
print(("CERT20_OK" if not fails else "FAILED %d: %s" % (len(fails), "; ".join(fails))))
sys.exit(0 if not fails else 1)
