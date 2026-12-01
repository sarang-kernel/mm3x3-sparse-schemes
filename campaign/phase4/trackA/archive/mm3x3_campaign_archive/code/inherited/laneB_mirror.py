"""Mirror symmetry (from mirror_map.txt) as index maps; action on needed cells; core analysis."""
import numpy as np, t3, itertools
from collections import defaultdict
mp = list(map(int, open("mirror_map.txt").read().split())); pi = list(map(int, open("pi.txt").read().split()))
eU2V = [None]*9; eV2U = [None]*9; eW = [None]*9
for p, q in enumerate(mp):
    t, s, e = p//27, (p%27)//9, p%9; t2, s2, e2 = q//27, (q%27)//9, q%9
    if s == 0: eU2V[e] = e2
    elif s == 1: eV2U[e] = e2
    else: eW[e] = e2
def cell_mirror(c):  # cell (i,j,k): u-index i -> v-index, v-index j -> u-index, k -> k'
    i, j, k = c; return (eV2U[j], eU2V[i], eW[k])
NEEDED = [c for c in itertools.product(range(9), repeat=3) if t3.TGT[c]]
def load_core(path):
    core = defaultdict(set)
    for l in open(path):
        t, s, e, v = map(int, l.split()); core[t].add((s, e))
    return core
def core_cells(core):  # cells of slot t = product of its planted index sets
    out = {}
    for t, se in core.items():
        us = [e for s, e in se if s == 0]; vs = [e for s, e in se if s == 1]; ws = [e for s, e in se if s == 2]
        out[t] = [c for c in itertools.product(us, vs, ws)]
    return out
if __name__ == "__main__":
    fixed = [c for c in NEEDED if cell_mirror(c) == c]
    print("mirror on needed cells: involution", all(cell_mirror(cell_mirror(c)) == c for c in NEEDED), "| fixed needed cells:", fixed)
    print("self-mirror slots:", [t for t in range(23) if pi[t] == t])
    core = load_core("smirnov_core.txt"); cc = core_cells(core)
    for t in sorted(cc):
        cells = cc[t]; needed = [c for c in cells if t3.TGT[c]]
        print(f" slot {t:2d} -> {pi[t]:2d}: planted cells {len(cells)}, needed {needed}, mirror-> {[cell_mirror(c) for c in needed]}")
    # check equivariance
    ok = all(set(cell_mirror(c) for c in cc[t] if t3.TGT[c]) == set(c for c in cc[pi[t]] if t3.TGT[c]) for t in cc)
    print("Smirnov core is mirror-equivariant:", ok)
