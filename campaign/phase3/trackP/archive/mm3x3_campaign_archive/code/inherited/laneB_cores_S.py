"""Structure S (non-perfect pairing): the 3 mirror-fixed needed cells are split 1/2+1/2 across a slot-pair (planted value 2
on the W entry); the 3 self-mirror slots each hold a {c, sigma c} double; remaining 9 cell-pairs -> 7 slot-pairs {2,2,1^5}.
Random sample of NS cores -> cores/S_*.txt (plant mode: given)."""
import itertools, random, pickle, os, sys
D = pickle.load(open("cores.pkl", "rb")); TRIP, sig, pairs, fixed = D["TRIP"], D["sig"], D["pairs"], D["fixed"]
import mirror; pi = mirror.pi
cell_of = lambda i, j, k: (3*i+j, 3*j+k, 3*k+i)
selfm = [t for t in range(23) if pi[t] == t]; slotpairs = sorted({tuple(sorted((t, pi[t]))) for t in range(23) if pi[t] != t})
NS = int(sys.argv[1]); rng = random.Random(777); os.makedirs("cores", exist_ok=True); seen = set(); n = 0
while n < NS:
    ps = pairs[:]; rng.shuffle(ps)
    selfpairs, rest = ps[:3], ps[3:]
    d1 = (rest[0], rest[1], rng.randrange(2)); d2 = (rest[2], rest[3], rng.randrange(2)); singles = rest[4:]
    key = (tuple(sorted(selfpairs)), d1, d2)
    if key in seen: continue
    seen.add(key)
    assign = {}  # slot -> list of (cell, wvalue)
    for t, p in zip(selfm, selfpairs): assign[t] = [(cell_of(*p[0]), 1), (cell_of(*p[1]), 1)]
    sp = iter(slotpairs)
    for f in fixed:
        t, t2 = next(sp); assign[t] = [(cell_of(*f), 2)]; assign[t2] = []   # mirror slot filled by the map
    for (pa, pb, flip) in (d1, d2):
        t, t2 = next(sp); c, d = pa[0], (pb[1] if flip else pb[0])
        assign[t] = [(cell_of(*c), 1), (cell_of(*d), 1)]; assign[t2] = [(cell_of(*sig[c]), 1), (cell_of(*sig[d]), 1)]
    for p in singles:
        t, t2 = next(sp); assign[t] = [(cell_of(*p[0]), 1)]; assign[t2] = [(cell_of(*p[1]), 1)]
    lines = []
    for t in sorted(assign):
        cells = assign[t]
        if not cells: continue
        for s in range(2):
            for e in sorted({c[s] for c, v in cells}): lines.append(f"{t} {s} {e} 1")
        for e in sorted({c[2] for c, v in cells}):
            v = max(v for c, v in cells if c[2] == e); lines.append(f"{t} 2 {e} {v}")
    open(f"cores/S_{n:03d}.txt", "w").write("\n".join(lines) + "\n"); n += 1
print("wrote", n, "structure-S cores")
