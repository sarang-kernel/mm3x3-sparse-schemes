import json, sys, numpy as np, moduli
from scipy.linalg import null_space
def analyse(p):
    U, V, W = moduli.load(p); x = np.concatenate([np.concatenate([U[t], V[t], W[t]]) for t in range(len(U))])
    J = moduli.jac(U, V, W); S = moduli.sym_tangents(U, V, W)
    Z = np.where(np.abs(x) < 1e-12)[0]; NZ = np.where(np.abs(x) >= 1e-12)[0]
    N = null_space(J, rcond=1e-10)                         # tangent space basis (cols)
    # K = tangent vectors vanishing on current zeros
    K = N @ null_space(N[Z, :], rcond=1e-10) if len(Z) else N
    # zero-preserving symmetries: span(S) ∩ {δ_Z = 0}
    Sb = null_space(np.eye(S.shape[1]) - S.T @ np.linalg.pinv(S.T)) if False else None
    Sbasis = np.linalg.svd(S.T, full_matrices=False)[0][:, :np.linalg.matrix_rank(S)]
    Ks = Sbasis @ null_space(Sbasis[Z, :], rcond=1e-10)
    dK, dKs = K.shape[1], Ks.shape[1]
    # directions in K not explained by zero-preserving symmetries
    comb = np.hstack([Ks, K]); extra = np.linalg.matrix_rank(comb, tol=1e-8) - np.linalg.matrix_rank(Ks, tol=1e-8)
    print(f"{p:40s} support={len(NZ)}  zero-keeping tangent dim={dK}  of which symmetries={dKs}  genuine extra={extra}")
for p in sys.argv[1:]: analyse(p)
