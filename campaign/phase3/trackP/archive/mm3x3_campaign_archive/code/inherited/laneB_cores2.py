"""Structure A cores (3 fixed singles, 8 single slot-pairs, 2 double slot-pairs), with the two ways to combine a
double, up to the centralizer (24).  Writes core files cores/A_<n>.txt and an index."""
import itertools, pickle, os, numpy as np, t3, mirror
from collections import defaultdict
D = pickle.load(open("cores.pkl", "rb")); TRIP, sig, pairs, fixed, C = D["TRIP"], D["sig"], D["pairs"], D["fixed"], D["C"]
cell_of = lambda i, j, k: (3*i+j, 3*j+k, 3*k+i)
pair_of = {t: p for p in pairs for t in p}
def canon_double(c, d):  # unordered {c,d} identified with {sig c, sig d}
    return min(tuple(sorted((c, d))), tuple(sorted((sig[c], sig[d]))))
doubles = sorted({canon_double(c, d) for c in TRIP for d in TRIP if sig[c] != c and sig[d] != d and pair_of[c] != pair_of[d]})
print("doubles:", len(doubles))
def act_double(g, dbl): return canon_double(g[dbl[0]], g[dbl[1]])
def cost(dbl): 
    a, b = cell_of(*dbl[0]), cell_of(*dbl[1]); return len({a[0], b[0]}) * len({a[1], b[1]}) * len({a[2], b[2]})
cores = {}
for d1, d2 in itertools.combinations(doubles, 2):
    used = {pair_of[d1[0]], pair_of[d1[1]], pair_of[d2[0]], pair_of[d2[1]]}
    if len(used) < 4: continue
    canon = min(tuple(sorted((act_double(g, d1), act_double(g, d2)))) for g in C)
    cores.setdefault(canon, 0); cores[canon] += 1
print("structure A total", sum(cores.values()), "orbits", len(cores))
hist = defaultdict(int)
for (d1, d2) in cores: hist[tuple(sorted((cost(d1), cost(d2))))] += 1
print("by double cost:", dict(hist))
# Smirnov's core for reference (which orbit?)
sm = mirror.core_cells(mirror.load_core("smirnov_core.txt")); trip_of = {cell_of(*t): t for t in TRIP}
smd = [sorted(trip_of[c] for c in sm[t] if t3.TGT[c]) for t in sm if len([c for c in sm[t] if t3.TGT[c]]) == 2]
sm_dbl = sorted({canon_double(*d) for d in smd}); sm_canon = min(tuple(sorted((act_double(g, sm_dbl[0]), act_double(g, sm_dbl[1])))) for g in C)
print("Smirnov core canon:", sm_canon, "cost", cost(sm_dbl[0]), cost(sm_dbl[1]))
# write core files
pi = mirror.pi; selfm = [t for t in range(23) if pi[t] == t]; slotpairs = sorted({tuple(sorted((t, pi[t]))) for t in range(23) if pi[t] != t})
os.makedirs("cores", exist_ok=True); index = []
ordered = sorted(cores, key=lambda k: (cost(k[0]) + cost(k[1]), k))
for n, (d1, d2) in enumerate(ordered):
    assign = {}  # slot -> list of cells
    for s, f in zip(selfm, fixed): assign[s] = [cell_of(*f)]
    rem = [p for p in pairs if p not in {pair_of[d1[0]], pair_of[d1[1]], pair_of[d2[0]], pair_of[d2[1]]}]
    sp = iter(slotpairs)
    for dbl in (d1, d2):
        t, t2 = next(sp); assign[t] = [cell_of(*dbl[0]), cell_of(*dbl[1])]; assign[t2] = [cell_of(*sig[dbl[0]]), cell_of(*sig[dbl[1]])]
    for p in rem:
        t, t2 = next(sp); assign[t] = [cell_of(*p[0])]; assign[t2] = [cell_of(*p[1])]
    lines = []
    for t in sorted(assign):
        for s in range(3):
            for e in sorted({c[s] for c in assign[t]}): lines.append(f"{t} {s} {e} 1")
    fn = f"cores/A_{n:03d}.txt"; open(fn, "w").write("\n".join(lines) + "\n")
    index.append((fn, cost(d1), cost(d2), d1, d2, cores[(d1, d2)], (d1, d2) == sm_canon))
pickle.dump(index, open("cores/index.pkl", "wb"))
with open("cores/index.txt", "w") as f:
    for row in index: f.write(f"{row[0]} cost {row[1]}+{row[2]} size {row[5]} {'SMIRNOV' if row[6] else ''} {row[3]} {row[4]}\n")
print("wrote", len(index), "core files;", sum(1 for r in index if r[6]), "is Smirnov's")
