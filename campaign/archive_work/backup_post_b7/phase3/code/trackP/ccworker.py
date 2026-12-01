"""Cube-and-conquer worker.  python ccworker.py CASES.json CASE_ID PATTERN OUTDIR
CASE_ID names a case in CASES.json; PATTERN is a 9-character 0/1 string = nonzero pattern of the FIRST freed
product's U factor (index 3*row+col).  The archive encoder builds the CNF unchanged; the cube is added as 9 unit
clauses on the encoder's own 'U entry nonzero' literals (located structurally and asserted, not assumed).
Prints one JSON record; a SAT model is re-verified by verify_modp() from pworker (independent of the encoders)."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); DATA = os.path.join(os.path.dirname(HERE), "data")
from pysat.solvers import Solver as PSolver
from pworker import verify_modp, loadrows
CUBE = {}
class CubeSolver:
    def __init__(self, name, bootstrap_with):
        self.clauses = list(bootstrap_with); self.model = None; self.name = name
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self):
        lits = CUBE["nz_lits"]; pat = CUBE["pattern"]; cs = set(map(tuple, self.clauses))
        for chk in CUBE["asserts"]: assert tuple(chk) in cs, ("literal layout check failed", chk)
        units = [[l] if pat[c] == "1" else [-l] for c, l in enumerate(lits)]
        CUBE["vars"] = max(abs(l) for c in self.clauses for l in c); CUBE["clauses"] = len(self.clauses)
        with PSolver(name="cadical153", bootstrap_with=self.clauses + units) as s:
            r = s.solve()
            if r: self.model = s.get_model()
        return r
    def get_model(self): return self.model
def main():
    cases = json.load(open(sys.argv[1])); case = cases[sys.argv[2]]; pat = sys.argv[3]; out = sys.argv[4]
    assert len(pat) == 9 and set(pat) <= {"0", "1"}
    rec = {"case": sys.argv[2], "pattern": pat}; t0 = time.time(); p = case["p"]; full = None
    import gfplns_span as GP
    if case["kind"] == "nbhd":
        import gf3lns_span as G3; G3.Solver = CubeSolver
        S = loadrows(os.path.join(DATA, case["scheme"]), 3); idx = sorted(case["set"]); m = len(idx)
        fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
        sp = GP.spans_for([(1, f) for f in freed], m, 3); rec["restricted_slots"] = [s for s in range(3) if sp[s] is not None]
        # gf3lns_span ids: A[t][c] = 1 + 27t + c, B[t][c] = 27m + 1 + 27t + c, Z[t][c] = 54m + 1 + 27t + c  (asserted via the z-definition clause)
        CUBE["nz_lits"] = [54 * m + 1 + c for c in range(9)]
        CUBE["asserts"] = [[-(54 * m + 1 + c), 1 + c, 27 * m + 1 + c] for c in range(9)]; CUBE["pattern"] = pat
        new = G3.solve(fixed, m, case["budget"] - GP.sup(fixed), spans=sp)
        if new is not None:
            full = list(S)
            for k, i in enumerate(idx): full[i] = tuple(new[k])
    elif case["kind"] == "symk2":
        os.environ.pop("FREEW", None)
        import gfpbbsym as GB; GB.Solver = CubeSolver; assert not GB.FREEW
        S = loadrows(os.path.join(DATA, "ours138_mod5.txt"), 5)
        mp = list(map(int, open(os.path.join(DATA, "mirror_map.txt")).read().split()))
        lam = [int(x) % 5 for x in open(os.path.join(DATA, "mirror_lambda_p5.txt")).read().split()]
        selfm = [t for t in range(23) if mp[27 * t] // 27 == t]; freed = list(selfm)
        for chunk in case["spec"].split(";"):
            a, b = (int(x) for x in chunk.split(",")); freed += [a, b]
        freed = sorted(set(freed)); rec["freed"] = freed
        # gfpbbsym ids: X[a][c][v] = 1 + (27a + c)p + v ; U entry c of freed[0] nonzero  <=>  -X[0][c][0]
        CUBE["nz_lits"] = [-(1 + c * p) for c in range(9)]
        CUBE["asserts"] = [[1 + c * p + v for v in range(p)] for c in range(9)]; CUBE["pattern"] = pat
        R = GB.solve_sym(5, S, freed, mp, lam, case["budget"], None)
        if R is not None: full = [tuple(r) for r in R]
    else: raise SystemExit("unknown kind")
    rec.update(vars=CUBE["vars"], clauses=CUBE["clauses"], status="SAT" if full is not None else "UNSAT")
    if full is not None:
        rec["model_valid_modp_independent"] = verify_modp(full, p); rec["model_support"] = sum(1 for r in full for v in r if v)
        rec["first_freed_U_pattern"] = "".join("1" if v else "0" for v in full[(sorted(case["set"]) if case["kind"] == "nbhd" else freed)[0]][:9])
        fn = os.path.join(out, f"hit_{sys.argv[2]}_{pat}_s{rec['model_support']}.txt"); rec["file"] = fn
        open(fn, "w").write("23\n" + "".join(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n" for t in full))
    rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec), flush=True)
if __name__ == "__main__": main()
