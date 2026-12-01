"""#87: Jacobian rank / deformation-family dimension at every verified rank-23 scheme in the archive (+ HKS sample).
#117: isolation of the 138 within its own support pattern (pattern-preserving tangent space minus gauge).
Writes analysis_87_117.json.  Non-scoring analysis (uses the 138 only for #117, which produces no scheme)."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3common import *
from numcore import *

def gauge_vecs(x, R):
    U, V, W = unpack(x, R); G = []
    for r in range(R):
        g1 = np.zeros_like(x); g1[9 * r:9 * r + 9] = U[r]; g1[9 * R + 9 * r:9 * R + 9 * r + 9] = -V[r]; G.append(g1)
        g2 = np.zeros_like(x); g2[9 * r:9 * r + 9] = U[r]; g2[18 * R + 9 * r:18 * R + 9 * r + 9] = -W[r]; G.append(g2)
    return np.array(G).T

def analyse(sch):
    R = len(sch); x = pack(*to_np(sch)); U, V, W = unpack(x, R)
    rr = np.einsum('ri,rj,rk->ijk', U, V, W) - T_NP; H, g = jtj_jtr(U, V, W, rr)
    ev = np.linalg.eigvalsh(H); nullity = int((ev < 1e-8).sum())
    S = np.where(np.abs(x) > 1e-12)[0]; HS = H[np.ix_(S, S)]
    evS, QS = np.linalg.eigh(HS); nullS = QS[:, evS < 1e-8]
    G = gauge_vecs(x, R)[S, :]; Qg, _ = np.linalg.qr(G); gauge_in_S = int(np.linalg.matrix_rank(G, tol=1e-8))
    red = nullS - Qg @ (Qg.T @ nullS); sv = np.linalg.svd(red, compute_uv=False); fam = int((sv > 1e-6).sum())
    # second-order check of the pattern-preserving directions is skipped (first-order tangent only)
    return dict(rank=R, support=int(len(S)), jac_rank=27 * R - nullity, full_nullity=nullity, full_family_dim=nullity - 2 * R,
                pattern_nullity=int(nullS.shape[1]), gauge_rank_in_pattern=gauge_in_S, pattern_family_dim=fam,
                top_pattern_eigs=[float(e) for e in evS[:3]])   # the three SMALLEST eigenvalues (eigh sorts
                # ascending); the key name is kept because the logged output uses it (note of 2 November 2026)

out = {}
t0 = time.time()
for f in sorted(os.listdir(SCHEMES)):
    if not f.endswith(".txt"): continue
    try:
        sch = load_scheme(os.path.join(SCHEMES, f))
    except Exception: continue
    ok, _ = verify_exact(sch, nrand=10)
    if not ok: continue
    out[f] = analyse(sch); print(f, out[f], flush=True)
for n in ["lad", "addtlone", "addtltwo", "addtlthree", "twofix", "zfzt"]:
    p = os.path.join(ARCH, "data", f"cyclic_bilr_{n}.txt")
    if os.path.exists(p):
        sch = load_scheme(p); ok, _ = verify_exact(sch, nrand=10)
        if ok: out["bilr_" + n] = analyse(sch); print(n, out["bilr_" + n], flush=True)
# HKS sample (first 30)
for hid, exp in load_hks(limit=30):
    sch = parse_hks_exp(exp); ok, _ = verify_exact(sch, nrand=5)
    if ok: out["hks:" + hid] = analyse(sch)
# 117: the 138 (gate/analysis only)
s138 = load_138_GATE_ONLY(); out["138 (analysis only, #117)"] = analyse(s138)
out["_seconds"] = time.time() - t0
json.dump(out, open(os.path.join(BASE, "analysis_87_117.json"), "w"), indent=1)
print("done", out["_seconds"])
