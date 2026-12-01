"""#120 fast canonicalisation of the 17,376 HKS schemes under G = (6 slot symmetries, odd ones with transposition) x (row/col permutations
P,Q,R in S3^3) x per-product sign normalisation x product order (1296 images per scheme, all vectorised).  Diagonal sign changes are NOT included,
so the class count is an UPPER bound on the number of classes under the full signed-monomial group (and a lower bound on nothing)."""
import os, sys, json, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib
OUT = os.path.join(s5lib.BASE, "runs_census"); os.makedirs(OUT, exist_ok=True)
t0 = time.time()
arr = np.load(os.path.join(s5lib.BASE, "hks", "hks_all.npy")).astype(np.int8); ids = json.load(open(os.path.join(s5lib.BASE, "hks", "hks_ids.json")))
N = arr.shape[0]
S3 = list(itertools.permutations(range(3))); tr = [3 * (k % 3) + k // 3 for k in range(9)]
def perm_idx(P, Q): return [3 * P[i] + Q[j] for i in range(3) for j in range(3)]
# build the 1296 column permutations of the 27-vector (u|v|w), w slot = X = C^T with T = tr(ABX)
cols = []
U = list(range(9)); V = list(range(9, 18)); W = list(range(18, 27))
def T_(idx): return [idx[k] for k in tr]
base = [(U, V, W), (V, W, U), (W, U, V), (T_(V), T_(U), T_(W)), (T_(U), T_(W), T_(V)), (T_(W), T_(V), T_(U))]
for (a, b, c) in base:
    for P in S3:
        for Q in S3:
            for R in S3:
                cols.append([a[k] for k in perm_idx(P, Q)] + [b[k] for k in perm_idx(Q, R)] + [c[k] for k in perm_idx(R, P)])
COLS = np.array(cols)  # (1296, 27)
pow3 = (3 ** np.arange(27)).astype(np.int64)
TT = np.zeros((9, 9, 9), dtype=np.int64)
for i in range(9):
    for j in range(9):
        for k in range(9):
            if i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3: TT[i, j, k] = 1
def valid_np(X):
    X = X.astype(np.int64); return np.array_equal(np.einsum("ti,tj,tk->ijk", X[:, :9], X[:, 9:18], X[:, 18:]), TT)
def key(S):
    im = S[:, COLS].transpose(1, 0, 2).astype(np.int8)          # (1296, 23, 27)
    for s in (0, 9):
        seg = im[:, :, s:s + 9]
        nzmask = seg != 0
        first = np.argmax(nzmask, axis=2)                           # index of first nonzero
        sgn = np.take_along_axis(seg, first[:, :, None], axis=2)[:, :, 0]
        flip = (sgn < 0)
        im[:, :, s:s + 9] = np.where(flip[:, :, None], -seg, seg)
        im[:, :, 18:] = np.where(flip[:, :, None], -im[:, :, 18:], im[:, :, 18:])
    code = ((im.astype(np.int64) + 1) * pow3).sum(axis=2)         # (1296, 23) base-3 codes (digits 0..2)
    code.sort(axis=1)
    # lexicographic min over images
    order = np.lexsort(code.T[::-1])
    return code[order[0]].tobytes()
# self-test
for n in (0, 1):
    im = arr[n][:, COLS].transpose(1, 0, 2)
    assert all(valid_np(im[i]) for i in range(0, 1296, 97)), "symmetry image invalid"
keys = {}
for n in range(N):
    keys.setdefault(key(arr[n]), []).append(n)
    if n % 2000 == 0: print(n, len(keys), round(time.time() - t0), flush=True)
sizes = sorted((len(v) for v in keys.values()), reverse=True)
cm = {}
for ci, v in enumerate(keys.values()):
    for n in v: cm[ids[n]] = ci
json.dump({"n_schemes": N, "n_classes": len(keys), "class_sizes_top": sizes[:20], "singletons": sum(1 for s in sizes if s == 1),
           "group": "6 slot symmetries x S3^3 index permutations x product signs/order (no diagonal signs)", "seconds": time.time() - t0},
          open(os.path.join(OUT, "canon_summary.json"), "w"), indent=1)
json.dump(cm, open(os.path.join(OUT, "hks_class_map.json"), "w"))
print("classes", len(keys), "of", N, round(time.time() - t0))
