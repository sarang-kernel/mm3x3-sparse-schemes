"""Track P proof-logging worker.  python pworker.py SPECS.jsonl IDX OUTDIR
Rebuilds one archived UNSAT instance with the archive's own encoder (imported unchanged; only the Solver class is
swapped for a capturing one), solves it with CaDiCaL 1.5.3 writing a binary DRAT proof to OUTDIR/<id>.drat, writes
the CNF to OUTDIR/<id>.cnf, checks UNSAT proofs with drat-trim and prints one JSON record.
SAT models are re-verified by verify_modp() below, which is independent of every encoder (own target formula)."""
import sys, os, json, time, subprocess, ctypes, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
DATA = os.path.join(os.path.dirname(HERE), "data"); DRAT = os.path.join(os.path.dirname(HERE), "drat-trim", "drat-trim.exe")
from pysat.solvers import Solver as PSolver
import pysolvers
ucrt = ctypes.CDLL("ucrtbase")

# ---------------- independent verifier (not shared with any encoder) ----------------
def verify_modp(S, p):
    """S: list of 23 rows of 27 ints.  Checks sum_t u_t[a] v_t[b] w_t[c] == [a=(x,y), b=(y,z), c=(z,x)] mod p for all a,b,c.
    u index 3*row+col of A, v index 3*row+col of B, w index 3*col+row of C."""
    if len(S) != 23: return False
    for a in range(9):
        for b in range(9):
            for c in range(9):
                x, y = divmod(a, 3); y2, z = divmod(b, 3); z2, x2 = divmod(c, 3)
                want = 1 if (y == y2 and z == z2 and x == x2) else 0
                got = sum(r[a] * r[9 + b] * r[18 + c] for r in S) % p
                if got != want % p: return False
    return True

# ---------------- capturing solver with proof logging ----------------
REC = {}
def write_cnf(clauses, path):
    nv = max(abs(l) for c in clauses for l in c)
    with open(path, "w", newline="\n") as f:
        f.write(f"p cnf {nv} {len(clauses)}\n"); f.write("".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
class Cap:
    """Drop-in for pysat.solvers.Solver(name, bootstrap_with) inside the archive encoders."""
    def __init__(self, name, bootstrap_with):
        assert name == "cadical153"
        self.clauses = list(bootstrap_with); self.model = None
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self):
        cnf, drat = REC["cnf"], REC["drat"]
        t0 = time.time(); write_cnf(self.clauses, cnf); REC["cnf_sec"] = round(time.time() - t0, 2)
        REC["vars"] = max(abs(l) for c in self.clauses for l in c); REC["clauses"] = len(self.clauses)
        s = PSolver(name="cadical153", bootstrap_with=None, with_proof=False); inner = s.solver
        f = open(drat, "w+b"); pysolvers.cadical153_tracepr(inner.cadical, f)     # binary DRAT (CaDiCaL default)
        for c in self.clauses: inner.add_clause(c)
        t0 = time.time(); r = inner.solve(); REC["solve_sec"] = round(time.time() - t0, 2)
        if r: self.model = inner.get_model()
        pysolvers.cadical153_del(inner.cadical, f); inner.cadical = None; s.solver = None   # flush CaDiCaL's buffer
        ucrt.fflush(None)                                                               # flush the CRT FILE* buffer
        f.close(); REC["proof_bytes"] = os.path.getsize(drat); REC["verdict"] = "SAT" if r else "UNSAT"
        return r
    def get_model(self): return self.model

def drat_check(cnf, drat, tlim):
    t0 = time.time()
    r = subprocess.run([DRAT, cnf, drat, "-t", str(tlim)], capture_output=True, text=True)
    out = r.stdout + r.stderr
    v = "VERIFIED" if "s VERIFIED" in out else ("NOT VERIFIED" if "s NOT VERIFIED" in out else "NO VERDICT")
    tail = [l.strip() for l in out.splitlines() if l.strip()][-6:]
    return v, round(time.time() - t0, 2), tail

def loadrows(path, p):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(v % p for v in r) for r in rows]

def main():
    specs = [json.loads(l) for l in open(sys.argv[1])]; spec = specs[int(sys.argv[2])]; out = sys.argv[3]
    os.makedirs(out, exist_ok=True); sid = spec["id"]; fam = spec["family"]; p = spec.get("p", 3)
    REC.update(cnf=os.path.join(out, sid + ".cnf"), drat=os.path.join(out, sid + ".drat"))
    rec = dict(spec); t0 = time.time(); full = None
    import gfplns_span as GP
    if fam in ("m4", "m5", "m5p5", "gate_sat"):
        import gf3lns_span as G3; G3.Solver = Cap; GP.Solver = Cap
        S = loadrows(os.path.join(DATA, spec["scheme"]), p); idx = sorted(spec["set"]); m = len(idx)
        fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
        sp = GP.spans_for([(1, f) for f in freed], m, p); rec["restricted_slots"] = [s for s in range(3) if sp[s] is not None]
        new = (G3.solve if p == 3 else (lambda fx, mm, b, spans: GP.solve(5, fx, mm, b, spans=spans)))(fixed, m, spec["budget"] - GP.sup(fixed), spans=sp)
        if new is not None:
            full = list(S)
            for k, i in enumerate(idx): full[i] = tuple(new[k])
    elif fam == "route":
        import gf3lns_span as G3; G3.Solver = Cap
        cur = loadrows(os.path.join(DATA, "smirnov_aligned.txt"), 3); tgt = loadrows(os.path.join(DATA, "ours138_mod3.txt"), 3)
        freed = sorted(spec["freed"]); pl = spec["planted"]
        fixed = [cur[i] for i in range(23) if i not in freed] + [tgt[pl]]; m = len(freed) - 1
        sp = GP.spans_for([(1, cur[i]) for i in freed] + [(2, tgt[pl])], m, 3); rec["restricted_slots"] = [s for s in range(3) if sp[s] is not None]
        new = G3.solve(fixed, m, spec["budget"] - GP.sup(fixed), spans=sp)
        if new is not None: full = fixed + [tuple(t) for t in new]
    elif fam == "symk2":
        os.environ.pop("FREEW", None)
        import gfpbbsym as GB; GB.Solver = Cap; assert not GB.FREEW
        S = loadrows(os.path.join(DATA, "ours138_mod5.txt"), 5)
        mp = list(map(int, open(os.path.join(DATA, "mirror_map.txt")).read().split()))
        lam = [int(x) % 5 for x in open(os.path.join(DATA, "mirror_lambda_p5.txt")).read().split()]
        selfm = [t for t in range(23) if mp[27 * t] // 27 == t]; freed = list(selfm)
        for chunk in spec["spec"].split(";"):
            a, b = (int(x) for x in chunk.split(",")); freed += [a, b]
        freed = sorted(set(freed)); rec["freed"] = freed
        R = GB.solve_sym(5, S, freed, mp, lam, spec["budget"], None)
        if R is not None: full = [tuple(r) for r in R]
    elif fam == "cyclic":
        import cyc3sat as CY; CY.Solver = Cap
        F = spec["F"]; C, prods, gens = CY.build(F, spec["budget"])
        rows = [list(map(int, l.split())) for l in open(os.path.join(DATA, spec["start"])).read().split("\n")[1:] if l.strip()]
        free = set((t[0], int(t[1:])) for t in spec["free"].split(","))
        C += CY.plant_units(gens, F, rows, free)
        with Cap("cadical153", C) as s:
            if s.solve():
                mdl = set(l for l in s.get_model() if l > 0); full = [tuple(v % 3 for v in r) for r in CY.decode(mdl, prods)]
    else: raise SystemExit("unknown family " + fam)
    rec.update({k: REC[k] for k in ("vars", "clauses", "cnf_sec", "solve_sec", "proof_bytes", "verdict")})
    if REC["verdict"] == "SAT":
        rec["model_valid_modp_independent"] = verify_modp(full, p); rec["model_support"] = sum(1 for r in full for v in r if v)
        rec["model"] = [list(r) for r in full]
        rec["check"] = "n/a (SAT)"; rec["check_sec"] = 0.0
        if spec.get("check_sat_proof"):                 # gate: a SAT run's trace must not be accepted as an UNSAT proof
            rec["sat_trace_check"], rec["sat_trace_check_sec"], rec["sat_trace_tail"] = drat_check(REC["cnf"], REC["drat"], spec.get("check_tlim", 3600))
    else:
        rec["check"], rec["check_sec"], rec["check_tail"] = drat_check(REC["cnf"], REC["drat"], spec.get("check_tlim", 7200))
    rec["total_sec"] = round(time.time() - t0, 1); print(json.dumps(rec), flush=True)
if __name__ == "__main__": main()
