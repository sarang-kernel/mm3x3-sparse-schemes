"""Check whether mod-3 scheme files are the known 138 (a) literally, up to slot order and the per-slot sign gauge,
or (b) up to the full permutation symmetry group of <3,3,3> (1296 elements, from symgroup.pkl) combined with
diagonal sign changes (A -> D_a A D_b, B -> D_b B D_c, C -> D_a C D_c).
Usage: python3 verify_hits.py ours138_mod3.txt hit1.txt hit2.txt ...        (needs symgroup.pkl in cwd)"""
import sys, itertools, pickle, numpy as np, t3
G, C, MIR = pickle.load(open("symgroup.pkl", "rb"))
def load(path):
    U, V, W = t3.load_txt(path); return np.stack([U % 3, V % 3, W % 3], 1)
def canon(X):
    rows = []
    for t in range(23):
        u, v, w = X[t, 0].copy(), X[t, 1].copy(), X[t, 2].copy()
        if u[np.nonzero(u)[0][0]] == 2: u = (2*u) % 3; w = (2*w) % 3
        if v[np.nonzero(v)[0][0]] == 2: v = (2*v) % 3; w = (2*w) % 3
        rows.append(tuple(u) + tuple(v) + tuple(w))
    return tuple(sorted(rows))
def act(g, X):
    b, p = g; Y = np.zeros_like(X)
    for s in range(3):
        for e in range(9): Y[:, s, p[s][e]] = X[:, b[s], e]
    return Y
def signs(X, a, b, c):
    Y = X.copy()
    for e in range(9):
        r, cc = divmod(e, 3)
        if a[r]*b[cc] < 0: Y[:, 0, e] = (2*Y[:, 0, e]) % 3
        if b[r]*c[cc] < 0: Y[:, 1, e] = (2*Y[:, 1, e]) % 3
        cW, rW = divmod(e, 3)
        if a[rW]*c[cW] < 0: Y[:, 2, e] = (2*Y[:, 2, e]) % 3
    return Y
ref = load(sys.argv[1]); refc = canon(ref); S = list(itertools.product([1, -1], repeat=3))
orbit = {canon(signs(act(g, ref), a, b, c)) for g in G for a in S for b in S for c in S}
print(f"orbit of {sys.argv[1]} under symmetry group x signs: {len(orbit)} canonical forms")
for f in sys.argv[2:]:
    X = load(f); c = canon(X)
    print(f"{f}: valid mod 3 = {t3.valid_modp(X[:,0], X[:,1], X[:,2], 3)}, support {int(np.count_nonzero(X))}, "
          f"identical = {c == refc}, in symmetry orbit = {c in orbit}")
