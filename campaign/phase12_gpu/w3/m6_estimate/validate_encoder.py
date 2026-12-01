"""Checks that the local copies (gf3lns_span.py, lns.py stand-in, ours138_mod3.txt, spans_for) reproduce the original
m5mod3 encoding: regenerates the CNF of stored m5mod3 instances exactly as rebuild_cert.py does (Recorder in place of the
solver, DIMACS layout of write_dimacs) and compares the SHA-256 of the body (non-comment lines) with the values stored in
reverification/rebuild_lrat/results/m5mod3.jsonl.  Also checks the scheme (valid mod 3, support 138) and that pi is an
involution.  Prints one JSON line."""
import hashlib, json, sys, time
import gf3lns_span as G
from m6common import SCHEME, PI, spans_for

STORED = [  # (rep, freed, clauses, cnf_body_sha256) from results/m5mod3.jsonl lines 1-3
    (2927, [6, 12, 15, 16, 21], 132446, "5f25dd3039fce67a0f57c28e4a0b232ea1842c542eb8d3ab7a1a0029c10fac47"),
    (3053, [8, 10, 12, 15, 21], 132456, "79d05396a2385d8cd8fda3d82e75c09c53d5bf0d0d7909d5efa6724645e131d1"),
    (2444, [3, 8, 13, 18, 20], 132391, "95704fb589289a13dca11e2787e7a08ae6c8e378a2556d6cf1e4408fb430eba1"),
]


class Captured(Exception):
    pass


class Recorder:
    def __init__(self, name=None, bootstrap_with=None):
        self.clauses = [list(c) for c in bootstrap_with]
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def solve(self): raise Captured(self.clauses)


def body_sha(clauses):
    nv = max(abs(l) for c in clauses for l in c)
    h = hashlib.sha256()
    h.update(f"p cnf {nv} {len(clauses)}\n".encode())
    for c in clauses:
        h.update((" ".join(map(str, c)) + " 0\n").encode())
    return h.hexdigest()


def capture(S, idx, budget_total):
    fixed = [S[i] for i in range(23) if i not in idx]; freed = [S[i] for i in idx]
    G.Solver = Recorder
    try:
        G.solve(fixed, len(idx), budget_total - G.sup(fixed), spans=spans_for(freed))
    except Captured as c:
        return c.args[0]
    raise RuntimeError("encoder did not reach the solver")


S = G.load3(SCHEME)
out = dict(scheme_rank=len(S), scheme_valid_mod3=G.valid3(S), scheme_support=G.sup(S),
           pi_involution=all(PI[PI[i]] == i for i in range(23)) and sorted(PI) == list(range(23)), instances=[])
for rep, idx, ncl, h in STORED:
    t0 = time.time(); cl = capture(S, idx, 137)
    out["instances"].append(dict(rep=rep, freed=idx, clauses=len(cl), clauses_stored=ncl, sha_match=body_sha(cl) == h,
                                 encode_s=round(time.time() - t0, 2)))
out["all_match"] = all(r["sha_match"] and r["clauses"] == r["clauses_stored"] for r in out["instances"])
print(json.dumps(out))
