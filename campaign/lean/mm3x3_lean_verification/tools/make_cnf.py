"""tools/make_cnf.py

Writes the SAT instances of the mod-3 rebuild experiments in DIMACS format, using the original encoder of the study
without any change.  The files tools/original/gf3lns_sb.py and tools/original/lns.py are byte-for-byte copies of
code/gf3lns_sb.py and code/lns.py of the campaign archive.  Their function solve(fixed, m, budget) builds the clause list
and hands it to a pysat Solver; here the name Solver inside that module is replaced by a recorder that writes the clauses
to a file instead of solving them.  The encoding is therefore exactly the one whose answers the study reports.

An instance keeps 23 - m products of a scheme (reduced mod 3) and frees the other m.  It asks whether the freed products
can be rebuilt so that all 729 identities hold mod 3 with total support at most the budget.  The study reports these
instances as UNSAT at budget 137 for the 138 (all 8,855 choices of m = 4) and at budget 138 for the support-139 classes.
At budget equal to the scheme's own support the instance must be SAT (the original products are a solution); these are
the positive controls.

Usage (from the project root):  python tools/make_cnf.py [N_PER_SCHEME] [SEED]
Writes cnf/<name>.cnf and cnf/instances.json.
"""
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "original"))
import gf3lns_sb   # noqa: E402  (original encoder, unmodified)


class Captured(Exception):
    pass


class Recorder:
    """Stands in for pysat.solvers.Solver inside gf3lns_sb.solve: keeps the clauses and stops.  The clauses travel on
    the exception, so concurrent calls from several threads cannot exchange formulas."""

    def __init__(self, name=None, bootstrap_with=None):
        self.clauses = [list(c) for c in bootstrap_with]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def solve(self):
        raise Captured(self.clauses)


gf3lns_sb.Solver = Recorder


def clauses_for(fixed, m, budget):
    try:
        gf3lns_sb.solve(fixed, m, budget)
    except Captured as c:
        return c.args[0]
    raise RuntimeError("encoder did not reach the solver")


def write_dimacs(clauses, path, comment):
    nv = max(abs(l) for c in clauses for l in c)
    with open(path, "w", newline="\n") as f:
        f.write(f"c {comment}\np cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")
    return nv


SCHEMES = [  # name, file in data_src, budget of the claim, expected answer of the claim
    ("R138", "Ours138_mod3.txt", 137, "UNSAT"),
    ("LaneA139", "LaneA139.txt", 138, "UNSAT"),
    ("C235e139", "C235e.txt", 138, "UNSAT"),
    ("ClassD139", "ClassD.txt", 138, "UNSAT"),
]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    rng = random.Random(seed)
    out = os.path.join(ROOT, "cnf")
    os.makedirs(out, exist_ok=True)
    inst = []
    for name, fname, budget, expect in SCHEMES:
        S = gf3lns_sb.load3(os.path.join(ROOT, "data_src", fname))
        assert len(S) == 23 and gf3lns_sb.valid3(S), fname
        own = gf3lns_sb.sup(S)
        subsets = [sorted(rng.sample(range(23), 4)) for _ in range(n)]
        jobs = [(idx, budget, expect) for idx in subsets]
        jobs += [(subsets[0], own, "SAT"), (subsets[1], own, "SAT")]          # positive controls
        for idx, b, exp in jobs:
            fixed = [S[i] for i in range(23) if i not in idx]
            cl = clauses_for(fixed, 4, b - gf3lns_sb.sup(fixed))
            tag = f"{name}_m4_b{b}_" + "-".join(map(str, idx))
            nv = write_dimacs(cl, os.path.join(out, tag + ".cnf"),
                              f"{name} mod 3, freed products {idx}, total budget {b}, expected {exp}")
            inst.append(dict(name=tag, scheme=name, file=fname, freed=idx, budget=b, own_support=own,
                             expected=exp, vars=nv, clauses=len(cl)))
            print(tag, nv, len(cl), exp, flush=True)
    json.dump(dict(seed=seed, per_scheme=n, instances=inst), open(os.path.join(out, "instances.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
