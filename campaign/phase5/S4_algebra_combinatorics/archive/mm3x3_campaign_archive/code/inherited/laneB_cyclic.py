"""Cyclic Z3 symmetry: (U,V,W)->(V,W,U), slots 0,1 fixed, 3-cycles (2,3,4),...,(20,21,22). Writes cyc_map.txt and cores/C_*.txt."""
import itertools, os, pickle
from collections import defaultdict
TRIP = list(itertools.product(range(3), repeat=3)); cell_of = lambda i, j, k: (3*i+j, 3*j+k, 3*k+i)
phi = lambda t: (t[1], t[2], t[0])
slot_next = {0: 0, 1: 1}
for b in range(2, 23, 3): slot_next[b] = b+1; slot_next[b+1] = b+2; slot_next[b+2] = b
mp = [27*slot_next[p//27] + 9*(((p%27)//9 + 1) % 3) + p % 9 for p in range(621)]
open("cyc_map.txt", "w").write(" ".join(map(str, mp)) + "\n")
fixed = [t for t in TRIP if phi(t) == t]; orbits = sorted({tuple(sorted({t, phi(t), phi(phi(t))})) for t in TRIP if phi(t) != t})
print("fixed", fixed, "| cell-orbits", len(orbits))
# centralizer of phi in S3 wr S3 (reuse generator from cores.py)
import cores as CO  # noqa (prints its own stuff)
C = [g for g in CO.G if all(g[phi(t)] == phi(g[t]) for t in TRIP)]; print("centralizer of cyclic:", len(C))
orb_of = {t: o for o in orbits for t in o}
def canon_double(c, d):  # {c,d} identified with {phi c, phi d}, {phi2 c, phi2 d}
    return min(tuple(sorted((c, d))), tuple(sorted((phi(c), phi(d)))), tuple(sorted((phi(phi(c)), phi(phi(d))))))
doubles = sorted({canon_double(c, d) for c in TRIP for d in TRIP if phi(c) != c and phi(d) != d and orb_of[c] != orb_of[d]})
def cost(dbl):
    a, b = cell_of(*dbl[0]), cell_of(*dbl[1]); return len({a[0], b[0]})*len({a[1], b[1]})*len({a[2], b[2]})
cores = {}
for lone in fixed:
    for dbl in doubles:
        canon = min((g[lone], canon_double(g[dbl[0]], g[dbl[1]])) for g in C)
        cores.setdefault(canon, 0); cores[canon] += 1
print("cyclic structure cores: total", sum(cores.values()), "orbits", len(cores), "cost hist", dict(defaultdict(int, {c: sum(1 for k in cores if cost(k[1]) == c) for c in {cost(k[1]) for k in cores}})))
os.makedirs("cores", exist_ok=True); index = []
for n, (lone, dbl) in enumerate(sorted(cores, key=lambda k: (cost(k[1]), k))):
    assign = {}
    pair = [f for f in fixed if f != lone]; assign[0] = [cell_of(*pair[0]), cell_of(*pair[1])]; assign[1] = [cell_of(*lone)]
    reps = iter(range(2, 23, 3)); r = next(reps); assign[r] = [cell_of(*dbl[0]), cell_of(*dbl[1])]
    for o in orbits:
        if o in (orb_of[dbl[0]], orb_of[dbl[1]]): continue
        r = next(reps); assign[r] = [cell_of(*o[0])]
    lines = []
    for t in sorted(assign):
        if t < 2:  # fixed slot: u=v=w; plant only s=0, the orbit map fills v, w
            for e in sorted({c[0] for c in assign[t]}): lines.append(f"{t} 0 {e} 1")
        else:
            for s in range(3):
                for e in sorted({c[s] for c in assign[t]}): lines.append(f"{t} {s} {e} 1")
    fn = f"cores/C_{n:03d}.txt"; open(fn, "w").write("\n".join(lines) + "\n"); index.append((fn, cost(dbl), lone, dbl))
with open("cores/indexC.txt", "w") as f:
    for row in index: f.write(f"{row[0]} cost {row[1]} lone {row[2]} double {row[3]}\n")
print("wrote", len(index))
