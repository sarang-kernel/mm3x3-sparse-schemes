"""Method 110: flip graph as a Markov chain -- spectral gap of the lazy random walk on each CLOSED capped component
enumerated by flipbfs (edges_cap*.bin: uint32 pairs).  Gap = 1 - lambda_2 of P = (I + D^-1 A)/2 (lazy walk), computed via the
symmetric normalised adjacency with scipy.sparse.linalg.eigsh.  Mixing time ~ log(n)/gap.
  python spectral_gap.py bfs_dir out.json"""
import sys, os, json, glob, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
D, OUTJ = sys.argv[1], sys.argv[2]; res = []
for f in sorted(glob.glob(os.path.join(D, "edges_cap*.bin"))):
    e = np.fromfile(f, dtype=np.uint32).reshape(-1, 2); n = int(e.max()) + 1 if len(e) else 1
    A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float).tocsr()
    deg = np.asarray(A.sum(1)).ravel(); deg[deg == 0] = 1
    Dm = sp.diags(1 / np.sqrt(deg)); N = Dm @ A @ Dm                      # eigenvalues of D^-1 A
    k = min(3, n - 2) if n > 3 else 1
    try:
        vals = sla.eigsh(N, k=k, which='LA', return_eigenvectors=False, tol=1e-6, maxiter=5000) if n > 3 else np.linalg.eigvalsh(N.toarray())
        vals = np.sort(vals)[::-1]; lam2 = float(vals[1]) if len(vals) > 1 else float('nan'); gap_lazy = (1 - lam2) / 2
    except Exception as ex: lam2 = float('nan'); gap_lazy = float('nan')
    cap = int(os.path.basename(f).split('cap')[1].split('.')[0])
    res.append({"cap": cap, "n": n, "edges": int(A.nnz // 2), "mean_degree": float(deg.mean()), "lambda2": lam2, "lazy_gap": gap_lazy,
                "mixing_steps_est": float(np.log(n) / gap_lazy) if gap_lazy and gap_lazy > 0 else None})
    print(res[-1])
json.dump(res, open(OUTJ, "w"), indent=1)
