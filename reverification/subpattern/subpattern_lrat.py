"""reverification/subpattern/subpattern_lrat.py

Phase 8 of the study searched for schemes whose support is a proper subset of the support pattern of each low-support
scheme, with dyadic coefficients 2^k, |k| <= 4, and found none.  The re-verification replaced that search by a
statement about patterns alone, valid over every field.

Write the scheme as a sum of terms u_t[i] v_t[j] w_t[k] over the cells (i, j, k).  In each of the seven patterns
examined here, every cell whose target value is 1 receives exactly one term, and every other cell receives zero, two or
three terms (the script checks this).  Suppose a scheme over some field has its nonzero coefficients among the positions
of the pattern, at least one of them now zero.  A term survives exactly when its three coefficients are all nonzero.  Then
in every cell the surviving terms must be able to produce the target value: a one-term target cell keeps its term; a
two-term cell keeps both terms or neither (a single surviving nonzero term cannot give 0); a three-term cell cannot keep
exactly one term.  These conditions are encoded in CNF with one variable per pattern position (deleted or kept) and one
per term (deleted when one of its positions is), plus a clause asking that some position be deleted.  If the CNF is
unsatisfiable, no scheme over any field has support strictly inside the pattern.

Each CNF is solved by CaDiCaL with an LRAT proof, and the proof is checked by `mm3x3verify lrat` (Lean's verified LRAT
checker).  The scheme files are read from the data_src folder of the Lean project, whose contents are proved identical to
the study's files there.

Usage:  python subpattern_lrat.py      (writes results/subpattern_lrat.json and keeps the CNF files)
"""
import hashlib
import itertools
import json
import os
import subprocess
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
LEANP = os.path.join(PROJ, "campaign", "lean", "mm3x3_lean_verification")
DATA = os.path.join(LEANP, "data_src")
CADICAL = os.path.join(PROJ, "campaign", "lean", "toolchain", "lean-4.35.0-windows", "bin", "cadical.exe")
CHECKER = os.environ.get("MM3X3VERIFY", os.path.join(LEANP, ".lake", "build", "bin", "mm3x3verify.exe"))
SCHEMES = [("R", "R.json"), ("A", "A.json"), ("B", "B.json"), ("Smirnov", "Smirnov.txt"),
           ("LaneA139", "LaneA139.txt"), ("C235e", "C235e.txt"), ("ClassD", "ClassD.txt")]


def read_scheme(path):
    if path.endswith(".json"):
        d = json.load(open(path))
        q = lambda x: Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
        return [[q(x) for x in d["u"][t]] + [q(x) for x in d["v"][t]] + [q(x) for x in d["w"][t]] for t in range(len(d["u"]))]
    toks = open(path).read().split()
    r = int(toks[0])
    vals = [Fraction(x) for x in toks[1:1 + 27 * r]]
    return [vals[27 * t:27 * t + 27] for t in range(r)]


def target(i, j, k):
    return 1 if (i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3) else 0


def cells(S):
    cl = {}
    for t, row in enumerate(S):
        for i in range(9):
            if row[i] == 0:
                continue
            for j in range(9):
                if row[9 + j] == 0:
                    continue
                for k in range(9):
                    if row[18 + k] != 0:
                        cl.setdefault((i, j, k), []).append(t)
    return cl


def exact_valid(S):
    return all(sum(r[i] * r[9 + j] * r[18 + k] for r in S) == target(i, j, k)
               for i in range(9) for j in range(9) for k in range(9))


def cnf(S):
    cl = cells(S)
    coords = [(t, c) for t in range(len(S)) for c in range(27) if S[t][c] != 0]
    var = {}

    def v(key):
        if key not in var:
            var[key] = len(var) + 1
        return var[key]

    z = {c: v(("z",) + c) for c in coords}
    C = []
    term = {}
    for cell, ts in cl.items():
        i, j, k = cell
        for t in ts:
            r = v(("r", cell, t))
            term[(cell, t)] = r
            cs = [(t, i), (t, 9 + j), (t, 18 + k)]
            C.append([-r] + [z[c] for c in cs])
            C.extend([[r, -z[c]] for c in cs])
    for cell, ts in cl.items():
        rs = [term[(cell, t)] for t in ts]
        if len(ts) == 1:
            C.append([-rs[0]])
        elif len(ts) == 2:
            C.extend([[-rs[0], rs[1]], [rs[0], -rs[1]]])
        else:
            for a, b in itertools.combinations(range(3), 2):
                c3 = [x for x in range(3) if x not in (a, b)][0]
                C.append([-rs[a], -rs[b], rs[c3]])
    C.append([z[c] for c in coords])
    return C, len(var), cl, len(coords)


def main():
    out = []
    os.makedirs(os.path.join(HERE, "cnf"), exist_ok=True)
    for name, f in SCHEMES:
        S = read_scheme(os.path.join(DATA, f))
        C, nv, cl, sup = cnf(S)
        sizes = {}
        for cell, ts in cl.items():
            sizes.setdefault((target(*cell), len(ts)), 0)
            sizes[(target(*cell), len(ts))] += 1
        shape_ok = all((tg == 1 and n == 1) or (tg == 0 and n in (2, 3)) for (tg, n) in sizes) and \
            sum(c for (tg, n), c in sizes.items() if tg == 1) == 27
        path = os.path.join(HERE, "cnf", name + ".cnf")
        with open(path, "w", newline="\n") as fh:
            fh.write(f"c sub-pattern deletions of {name} ({f}), support {sup}\np cnf {nv} {len(C)}\n")
            for c in C:
                fh.write(" ".join(map(str, c)) + " 0\n")
        proof = os.path.join(HERE, "cnf", name + ".lrat")
        r = subprocess.run([CADICAL, "--lrat=true", "--binary=true", "-q", path, proof], capture_output=True, text=True)
        rec = dict(name=name, file=f, rank=len(S), support=sup, exact_valid=exact_valid(S),
                   cells={f"target{tg}_terms{n}": c for (tg, n), c in sorted(sizes.items())}, cell_shape_ok=shape_ok,
                   variables=nv, clauses=len(C), cnf_sha256=hashlib.sha256(open(path, "rb").read()).hexdigest(),
                   solver_rc=r.returncode)
        if r.returncode == 20:
            lc = subprocess.run([CHECKER, "lrat", path, proof], capture_output=True, text=True)
            js = [l for l in lc.stdout.splitlines() if l.startswith("{")]
            res = json.loads(js[-1]) if js else {"error": (lc.stderr or lc.stdout)[-300:]}
            rec.update(lean_unsat_verified=res.get("unsat_verified"), proof_steps=res.get("proof_steps"),
                       proof_sha256=hashlib.sha256(open(proof, "rb").read()).hexdigest())
        rec["certified_no_proper_subpattern"] = bool(shape_ok and rec.get("lean_unsat_verified") is True)
        out.append(rec)
        print(json.dumps(rec))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "subpattern_lrat.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
