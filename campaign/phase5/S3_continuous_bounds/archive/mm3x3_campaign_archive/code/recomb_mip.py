"""Recombination search: exact 0/1 integer program over a pool of ternary products.
   choose x_c in {0,1}:  sum x_c (u(x)v(x)w)_c = T exactly,  sum x_c <= 23,  support(x) <= UB,  minimise support.
   python recomb_mip.py pool.npz UB time_limit_s out_prefix"""
import sys, json, time, numpy as np
from scipy import sparse
from scipy.optimize import milp, LinearConstraint, Bounds
pool, UB, TL, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
d = np.load(pool); P = d["P"].astype(int); T = d["T"]
rows, cols, vals = [], [], []
for c, x in enumerate(P):
    u, v, w = x[:9], x[9:18], x[18:]
    for i in np.flatnonzero(u):
        for j in np.flatnonzero(v):
            for k in np.flatnonzero(w):
                rows.append(81*i + 9*j + k); cols.append(c); vals.append(u[i]*v[j]*w[k])
A = sparse.csr_matrix((vals, (rows, cols)), shape=(729, len(P)))
cst = np.count_nonzero(P, axis=1).astype(float)
cons = [LinearConstraint(A, T, T), LinearConstraint(np.ones((1, len(P))), 0, 23), LinearConstraint(cst[None, :], 0, UB)]
t0 = time.time()
r = milp(cst, constraints=cons, integrality=np.ones(len(P)), bounds=Bounds(0, 1), options={"time_limit": TL, "disp": False})
rec = {"pool": pool, "n_cols": len(P), "UB": UB, "status": int(r.status), "message": r.message, "sec": round(time.time() - t0, 1)}
if r.x is not None:
    sel = np.flatnonzero(r.x > 0.5); S = P[sel]
    tens = sum(np.einsum("i,j,k->ijk", x[:9], x[9:18], x[18:]).ravel() for x in S)
    rec.update(support=int(np.count_nonzero(S)), rank=len(sel), exact=bool(np.array_equal(tens, T)))
    open(out + f"_s{rec['support']}.txt", "w").write(f"{len(S)}\n" + "".join(" ".join(map(str, x)) + "\n" for x in S))
print(json.dumps(rec), flush=True)
