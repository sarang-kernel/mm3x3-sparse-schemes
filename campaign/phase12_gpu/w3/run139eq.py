"""run139eq.py -- Phase 12 W3: GL3(F3)^3 x S3 class of each Phase 11 support-139 scheme (14 November 2026).
The 198 schemes of campaign/phase11_methods/audit/audit139_rows.jsonl (files in phase11_methods/schemes) all have the known
139 support pattern and trace fingerprint.  Phase 6 (gl3equiv.py, artifacts/) split the known support-139 states mod 3 into
four classes: Smirnov, Lane A, c235e and class D (representatives phase11_methods/starts/*139.json).  For each scheme,
reduced mod 3, this script removes exact duplicates (same product multiset up to scalars, gl3equiv.canon), orders the four
classes by agreement of the invariants (rank triples, factor sharing, pencil ranks sig2 and sig3), and runs
find_equiv(scheme, role(rep)) over the six role maps until a map is found.  A scheme with no map to any class is reported as
"new class" (find_equiv is exhaustive over its guesses, as validated by the Phase 6 controls).
Usage: python run139eq.py control | run SHARD NSHARD OUT.jsonl"""
import json, os, sys, time
from fractions import Fraction as F
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "artifacts"))
import gl3equiv as GQ  # noqa: E402

P11 = os.path.join(ROOT, "campaign", "phase11_methods")
REPS = {"smirnov": "smirnov139.json", "laneA": "laneA139.json", "c235e": "c235e139.json", "classD": "classD139.json"}


def mod3(x):
    q = F(x[0], x[1]) if isinstance(x, list) else F(x)
    assert q.denominator % 3, "3 in a denominator"
    return (q.numerator * pow(q.denominator, -1, 3)) % 3


def load_hill(path):
    d = json.load(open(path, encoding="utf-8-sig"))
    d = d.get("scheme", d) if "u" not in d else d
    P = []
    for t in range(len(d["u"])):
        u, v, w = (np.array([mod3(x) for x in d[k][t]]) for k in ("u", "v", "w"))
        if u.any() and v.any() and w.any():
            P.append((u, v, w))
    assert GQ.valid(P), path
    return P


def inv_all(P):
    return (GQ.invariants(P), GQ.sig2(P), GQ.sig3(P))


def classify(P, reps, rinv):
    my = inv_all(P)
    order = sorted(reps, key=lambda k: -sum(a == b for a, b in zip(my, rinv[k])))
    tries = []
    for k in order:
        for rn, f in GQ.roles.items():
            t0 = time.time(); s = GQ.find_equiv(P, f(reps[k]), maxsol=1); tries.append((k, rn, round(time.time() - t0, 1)))
            if s:
                return dict(cls=k, role=rn, tries=tries, inv_match=[k2 for k2 in reps if rinv[k2] == my])
    return dict(cls="new", role=None, tries=tries, inv_match=[k2 for k2 in reps if rinv[k2] == my])


def main():
    reps = {k: load_hill(os.path.join(P11, "starts", f)) for k, f in REPS.items()}
    rinv = {k: inv_all(P) for k, P in reps.items()}
    if sys.argv[1] == "control":   # each representative must be found in its own class, under a random gauge
        rng = np.random.default_rng(7)
        for k, P in reps.items():
            while True:
                X, Y, Z = (rng.integers(0, 3, (3, 3)) for _ in range(3))
                if all(GQ.inv3(M) is not None for M in (X, Y, Z)):
                    break
            r = classify(GQ.act(P, X, Y, Z), reps, rinv)
            print(json.dumps(dict(control=k, found=r["cls"], role=r["role"], ok=r["cls"] == k, tries=len(r["tries"]))), flush=True)
        return
    shard, nshard, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rows = [json.loads(l) for l in open(os.path.join(P11, "audit", "audit139_rows.jsonl"), encoding="utf-8-sig")]
    seen = {}
    for r in rows:
        P = load_hill(os.path.join(P11, "schemes", r["file"]))
        seen.setdefault(tuple(GQ.canon(P)), []).append(r["file"])
    groups = sorted(seen.items(), key=lambda kv: kv[1][0])
    with open(out, "w") as f:
        for i, (key, files) in enumerate(groups):
            if i % nshard != shard:
                continue
            P = load_hill(os.path.join(P11, "schemes", files[0])); t0 = time.time()
            r = classify(P, reps, rinv)
            f.write(json.dumps(dict(files=files, n_files=len(files), distinct_index=i, n_distinct=len(groups), cls=r["cls"],
                                    role=r["role"], inv_match=r["inv_match"], tries=r["tries"],
                                    seconds=round(time.time() - t0, 1))) + "\n"); f.flush()


if __name__ == "__main__":
    main()
