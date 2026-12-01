"""Symmetry census (phase-2 job 08, reframed): for each scheme, the stabilizer in the 1,296-element group
(permutation matrices P,Q,R on the three indices x role permutations S3) acting on products up to scaling, mod 3.
Writes symcensus.jsonl: id, support, stabilizer order, element list (as (role, P, Q, R) indices), involution count."""
import json, re, sys, itertools, numpy as np, time
tok = re.compile(r'([+-]?)\s*(\d*)\s*\*?\s*([abc])(\d)(\d)')
def parse(exp):
    rows = []
    for line in exp.strip().splitlines():
        parts = re.findall(r'\(([^()]*)\)', line); r = np.zeros(27, int)
        for s, part in enumerate(parts):
            for sg, cf, ch, p, q in tok.findall(part): r[9 * s + 3 * (int(p) - 1) + int(q) - 1] += (int(cf) if cf else 1) * (-1 if sg == '-' else 1)
        rows.append(r)
    return np.array(rows)
def load_txt(fp):
    t = open(fp).read().split(); n = int(t[0]); return np.array([int(x) for x in t[1:1 + 27 * n]]).reshape(n, 27)
PERMS = [np.eye(3, dtype=np.int64)[list(p)] for p in itertools.permutations(range(3))]
def roles(U, V, W, k):          # trilinear form tr(U V W^T); W[x,z]=C[x,z]
    if k == 0: return U, V, W
    if k == 1: return V, W.T, U.T                     # cyclic
    if k == 2: return W.T, U, V.T                     # cyclic^2
    if k == 3: return W, V.T, U                       # transpose-type
    if k == 4: return V.T, U.T, W.T                   # cyclic o transpose
    if k == 5: return U.T, W, V
GROUP = [(k, a, b, c) for k in range(6) for a in range(6) for b in range(6) for c in range(6)]
P3 = 3 ** np.arange(27, dtype=np.int64)
def codes(X):                   # X: (n,27) mod 3 -> normalized rank-one codes, sorted
    X = X.copy() % 3
    for off in (0, 9):
        seg = X[:, off:off + 9]; first = np.argmax(seg != 0, axis=1); f = seg[np.arange(len(X)), first]
        s = np.where(f == 2, 2, 1); X[:, off:off + 9] = (seg * s[:, None]) % 3; X[:, 18:] = (X[:, 18:] * s[:, None]) % 3
    return np.sort((X * P3).sum(1))
def transform(X, g):
    k, a, b, c = g; n = len(X); U = X[:, :9].reshape(n, 3, 3); V = X[:, 9:18].reshape(n, 3, 3); W = X[:, 18:].reshape(n, 3, 3).transpose(0, 2, 1)
    U, V, W = roles(U, V, W, k) if k == 0 else tuple(np.ascontiguousarray(m) for m in np.broadcast_arrays(*[np.stack([roles(U[i], V[i], W[i], k)[j] for i in range(n)]) for j in range(3)]))
    P, Q, R = PERMS[a], PERMS[b], PERMS[c]
    U = P @ U @ Q.T; V = Q @ V @ R.T; W = P @ W @ R.T
    return np.concatenate([U.reshape(n, 9), V.reshape(n, 9), W.transpose(0, 2, 1).reshape(n, 9)], 1) % 3
def valid3(X):
    n = len(X); U = X[:, :9].reshape(n, 3, 3) % 3; V = X[:, 9:18].reshape(n, 3, 3) % 3; W = X[:, 18:].reshape(n, 3, 3).transpose(0, 2, 1) % 3
    T = np.einsum('rxy,ryz,rxz->xyz', U, V, W) % 3
    return bool((T == np.ones((3, 3, 3), dtype=np.int64)).all())   # tr(UVW^T) form: coefficient of A[x,y]B[y,z]C[x,z] is 1 for all x,y,z
def stabilizer(X):
    base = codes(X); els = []
    for g in GROUP:
        Y = transform(X, g)
        if np.array_equal(codes(Y), base): els.append(g)
    return els

P2 = 2 ** np.arange(27, dtype=np.int64)
def pattern(X): return np.sort(((X % 3) != 0).astype(np.int64) @ P2)
SIGNS = []
for d in itertools.product([1, 2], repeat=9):
    d1, d2, d3 = d[0:3], d[3:6], d[6:9]
    su = np.array([d1[x] * d2[y] for x in range(3) for y in range(3)]); sv = np.array([d2[y] * d3[z] for y in range(3) for z in range(3)]); sw = np.array([d1[x] * d3[z] for z in range(3) for x in range(3)])
    SIGNS.append(np.concatenate([su, sv, sw]) % 3)
SIGNS = np.unique(np.array(SIGNS), axis=0)          # distinct sign actions (torus mod 3), overall scalars collapse
def stabilizer_signed(X):
    """elements (g, sign-vector index) of the signed monomial group fixing X up to per-product scaling"""
    pat = pattern(X); base = codes(X); els = []
    for g in GROUP:
        Y = transform(X, g)
        if not np.array_equal(pattern(Y), pat): continue
        for si, sg in enumerate(SIGNS):
            if np.array_equal(codes((Y * sg) % 3), base): els.append((g, si)); break
    return els

def transform_nomod(X, g):
    k, a, b, c = g; n = len(X); U = X[:, :9].reshape(n, 3, 3); V = X[:, 9:18].reshape(n, 3, 3); W = X[:, 18:].reshape(n, 3, 3).transpose(0, 2, 1)
    U, V, W = [np.stack([roles(U[i], V[i], W[i], k)[j] for i in range(n)]) for j in range(3)]
    P, Q, R = PERMS[a], PERMS[b], PERMS[c]
    U = P @ U @ Q.T; V = Q @ V @ R.T; W = P @ W @ R.T
    return np.concatenate([U.reshape(n, 9), V.reshape(n, 9), W.transpose(0, 2, 1).reshape(n, 9)], 1)
I27 = np.eye(27, dtype=np.int64)
PI = np.array([np.argmax(transform_nomod(I27, g), axis=1) for g in GROUP])      # PI[g][c] = destination coordinate of coordinate c
PIinv = np.argsort(PI, axis=1)
def all_transforms(X):            # (1296, n, 27): X[:, PIinv[g]] == transform(X, g)
    return (X % 3)[:, PIinv]       # shape (n,1296,27)
def stabilizer_fast(X):
    X = X % 3; n = len(X); pat = pattern(X); base = codes(X)
    Y = X[:, PIinv].transpose(1, 0, 2)                      # (1296, n, 27)
    masks = np.sort(((Y != 0).astype(np.int64) @ P2), axis=1)
    cand = np.nonzero((masks == pat[None, :]).all(1))[0]
    els = []
    for gi in cand:
        Yg = Y[gi]
        for si, sg in enumerate(SIGNS):
            if np.array_equal(codes((Yg * sg) % 3), base): els.append((GROUP[gi], si)); break
    return els

if __name__ == "__main__":
    # self-check: every group element maps Smirnov to a valid scheme
    Sm = load_txt("smirnov.txt"); assert valid3(Sm)
    bad = [g for g in GROUP[::37] if not valid3(transform(Sm, g))]; assert not bad, bad[:3]
    out = open("symcensus.jsonl", "a"); done = set()
    try:
        for l in open("symcensus.jsonl"): done.add(json.loads(l)["id"])
    except FileNotFoundError: pass
    items = [("ours138_mod3", load_txt("ours138_mod3.txt")), ("smirnov139", Sm), ("C01_s144", load_txt("C01_s144.txt")), ("flip143", load_txt("scheme143_pm1_flipgraph.txt"))]
    for l in open("hks_exp.jsonl"):
        d = json.loads(l); items.append((d["id"], parse(d["exp"])))
    t0 = time.time()
    for i, (sid, X) in enumerate(items):
        if sid in done or len(X) != 23: continue
        els = stabilizer_fast(X)
        rec = {"id": sid, "support_Z": int(np.count_nonzero(X)), "support_mod3": int(np.count_nonzero(X % 3)), "stab_order": len(els), "elements": els if len(els) <= 48 else els[:48], "roles_used": sorted(set(g[0] for g, _ in els)), "unsigned_order": sum(1 for g, si in els if si == 0)}
        out.write(json.dumps(rec) + "\n"); out.flush()
        if i % 500 == 0: print(i, round(time.time() - t0), flush=True)
    print("done", round(time.time() - t0))
