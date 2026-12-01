"""Exact assembly of a scheme from a library of aligned parts (mod 3).
All parent schemes share the planted Smirnov core, so slot t plays the same role in every parent.
Library = every distinct product seen in slot t across parents (+ their mirror images under Smirnov's symmetry).
CP-SAT picks exactly one part per slot so that all 729 identities hold mod 3, minimising total nonzeros.
Usage: python3 assemble.py seconds workers parent1.txt parent2.txt ..."""
import sys, glob, itertools, time
from ortools.sat.python import cp_model
import symsat, lns
TGT = lns.TGT
def load3(p):
    rows = [list(map(int, l.split())) for l in open(p).read().split("\n")[1:] if l.strip()]
    return [tuple(v % 3 for v in r) for r in rows]
def valid3(S):
    for (i, j, k), tg in TGT.items():
        if sum(t[i] * t[9 + j] * t[18 + k] for t in S) % 3 != tg: return False
    return True
secs, workers = float(sys.argv[1]), int(sys.argv[2]); files = sys.argv[3:]
# slot permutation of Smirnov's involution, from the 139 (mod-2 pattern)
P139 = [tuple(1 if v else 0 for v in r) for r in load3("ours139.txt")]
inv = symsat.inv
img = lambda vec: tuple(vec[inv[c]] for c in range(27))
pi = [P139.index(img(P139[t])) for t in range(23)]
parents = []; bad = 0
for f in files:
    S = load3(f)
    if not valid3(S): bad += 1; continue
    parents.append(S)
    M = [None] * 23
    for t in range(23): M[pi[t]] = img(S[t])
    if valid3(M): parents.append(M)
    else: bad += 1
print(f"parents: {len(parents)} valid schemes (incl. mirror images); rejected {bad}")
lib = [sorted({S[t] for S in parents}) for t in range(23)]
print("library size per slot:", [len(l) for l in lib], "total parts:", sum(map(len, lib)))
sup = lambda v: sum(1 for x in v if x)
best_parent = min(sum(sup(t) for t in S) for S in parents); print("best parent support:", best_parent)
m = cp_model.CpModel()
y = [[m.NewBoolVar(f"y{t}_{k}") for k in range(len(lib[t]))] for t in range(23)]
for t in range(23): m.AddExactlyOne(y[t])
cells = {}
for t in range(23):
    for k, v in enumerate(lib[t]):
        U, V, W = v[:9], v[9:18], v[18:]
        for i in range(9):
            if not U[i]: continue
            for j in range(9):
                if not V[j]: continue
                for kk in range(9):
                    if W[kk]: cells.setdefault((i, j, kk), []).append((U[i] * V[j] * W[kk] % 3, y[t][k]))
for key in set(cells) | {c for c, tg in TGT.items() if tg}:
    terms = cells.get(key, []); tg = TGT[key]
    if not terms:
        if tg: print("infeasible: needed cell never covered"); sys.exit()
        continue
    z = m.NewIntVar(0, 2 * len(terms), "")
    m.Add(sum(c * b for c, b in terms) == tg + 3 * z)
m.Minimize(sum(sup(lib[t][k]) * y[t][k] for t in range(23) for k in range(len(lib[t]))))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = secs; s.parameters.num_workers = workers
t0 = time.time(); st = s.Solve(m)
print(f"status {s.StatusName(st)} in {time.time()-t0:.0f}s; best assembly support {s.ObjectiveValue() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None}; proven lower bound {s.BestObjectiveBound()}")
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    S = [lib[t][next(k for k in range(len(lib[t])) if s.Value(y[t][k]))] for t in range(23)]
    assert valid3(S)
    tot = sum(sup(t) for t in S)
    with open(f"assembled_s{tot}.txt", "w") as f:
        f.write("23\n"); [f.write(" ".join(str(x if x < 2 else -1) for x in t) + "\n") for t in S]
    print(f"assembled scheme saved: assembled_s{tot}.txt (valid mod 3)")
