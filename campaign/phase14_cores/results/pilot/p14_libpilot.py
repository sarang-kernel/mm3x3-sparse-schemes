"""p14_libpilot.py -- planning pilot of the library questions (not scored): wall and status per freed set."""
import json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r14c
r14c.install()
X = r14c.X
OUT = sys.argv[1]
idx = {x["name"]: x for x in json.load(open(os.path.join(HERE, "library", "library_index.json")))["patterns"]}
rng = random.Random(61)
plan = [("L000", 3, 25), ("L004", 3, 25), ("L030", 3, 25), ("L141", 3, 25), ("L000", 4, 15), ("L020", 4, 15)]
for name, K, n in plan:
    s = X.load_txt(X.SCHEMES[name])
    reps = X.SR.orbit_reps(K, X.automorphisms_checked(s))
    for fr in rng.sample(reps, n):
        t = time.time()
        r = r14c.close_set_c(s, list(fr), 137, 1000)
        with open(OUT, "a") as f:
            f.write(json.dumps(dict(name=name, support=idx[name]["support"], K=K, freed=list(fr), status=r["status"], trivial=bool(r.get("trivial")),
                                    patterns=r.get("patterns"), cores=r.get("cores"), residual=r.get("residual"), wall=round(time.time() - t, 2))) + "\n")
