"""One global SAT instance.  Usage: python gworker.py '<json spec>'  (or path to a .json file)
spec keys: p, B, name, [flip], [shape_cap], [shape_multiset: {"a,b,c": n}], [cube], [fixed_file, fixed_ids], [solver], [out_dir], [lex], [gauge]
Prints exactly one JSON line: {name, p, B, status: SAT|UNSAT, wall, build_s, nvars, nclauses, scheme_file, verified, support}"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon, gverify
from pysat.solvers import Solver

def main():
    a = sys.argv[1]
    spec = json.load(open(a)) if os.path.exists(a) else json.loads(a)
    if spec.get("worker") == "gcyc":
        import gcyc; return gcyc.main()
    if spec.get("worker") == "gred":
        import gred; return gred.main()
    p, B = spec["p"], spec["B"]
    sm = spec.get("shape_multiset")
    if sm: sm = {tuple(int(x) for x in k.split(",")): v for k, v in sm.items()}
    fixed = None
    if spec.get("fixed_file"):
        rows = gverify.load(spec["fixed_file"])
        ids = spec.get("fixed_ids", list(range(len(rows))))
        fixed = {t: tuple(v % p for v in rows[t]) for t in ids}
    t0 = time.time()
    C, X, pool = gcommon.build(p, B, flip=spec.get("flip"), shape_cap=spec.get("shape_cap"), shape_multiset=sm,
                               cube=spec.get("cube"), lex=spec.get("lex", True), gauge=spec.get("gauge", True), fixed=fixed, order=spec.get("order", "lex"), counting=spec.get("counting", False))
    build_s = time.time() - t0
    res = {"name": spec.get("name"), "p": p, "B": B, "spec": spec, "nvars": pool.top, "nclauses": len(C), "build_s": round(build_s, 1)}
    t1 = time.time()
    with Solver(name=spec.get("solver", "cadical153"), bootstrap_with=C) as s:
        sat = s.solve()
        model = s.get_model() if sat else None
    res["solve_s"] = round(time.time() - t1, 1); res["wall"] = round(time.time() - t0, 1)
    res["status"] = "SAT" if sat else "UNSAT"
    if sat:
        S = gcommon.decode(model, X, p)
        out_dir = spec.get("out_dir", "."); os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, f"{spec.get('name', 'sat')}_p{p}_B{B}.txt")
        gcommon.save_scheme(S, path, p)
        rows = gverify.load(path); ok, bad, sup = gverify.check(rows, p)
        res.update({"scheme_file": path, "verified": ok, "bad_identities": bad, "support": sup})
    print(json.dumps(res), flush=True)

if __name__ == "__main__":
    main()
