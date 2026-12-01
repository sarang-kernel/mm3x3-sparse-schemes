"""Local geometry of the solution variety {(U,V,W): sum_t u_t⊗v_t⊗w_t = T} at a scheme.
tangent dim  = nullity of the Jacobian of the Brent map (729 x 621)
orbit dim    = dim of the span of infinitesimal symmetries (GL(3)^3 basis changes + per-term rescalings)
excess       = tangent - orbit : directions that change the scheme in a *non-trivial* way (candidate moduli)."""
import json, sys, numpy as np
def load(p):
    d = json.load(open(p)); return [np.array(d[k], float) for k in "uvw"]
def jac(U, V, W):
    n = len(U); J = np.zeros((729, 27 * n))
    for t in range(n):
        u, v, w = U[t], V[t], W[t]
        for i in range(9):
            for j in range(9):
                for k in range(9):
                    r = 81 * i + 9 * j + k
                    J[r, 27*t + i]      += v[j] * w[k]
                    J[r, 27*t + 9 + j]  += u[i] * w[k]
                    J[r, 27*t + 18 + k] += u[i] * v[j]
    return J
def sym_tangents(U, V, W):
    n = len(U); vecs = []
    M = lambda f: f.reshape(3, 3)
    for side in range(3):                     # which of X, Y, Z is nonzero
        for a in range(3):
            for b in range(3):
                E = np.zeros((3, 3)); E[a, b] = 1
                X = E if side == 0 else np.zeros((3, 3)); Y = E if side == 1 else np.zeros((3, 3)); Z = E if side == 2 else np.zeros((3, 3))
                vec = np.zeros(27 * n)
                for t in range(n):
                    dU = -X.T @ M(U[t]) + M(U[t]) @ Y.T
                    dV = -Y.T @ M(V[t]) + M(V[t]) @ Z.T
                    dW = -Z.T @ M(W[t]) + M(W[t]) @ X.T
                    vec[27*t:27*t+9] = dU.ravel(); vec[27*t+9:27*t+18] = dV.ravel(); vec[27*t+18:27*t+27] = dW.ravel()
                vecs.append(vec)
    for t in range(n):                        # per-term rescalings
        a = np.zeros(27 * n); a[27*t:27*t+9] = U[t]; a[27*t+18:27*t+27] = -W[t]; vecs.append(a)
        b = np.zeros(27 * n); b[27*t+9:27*t+18] = V[t]; b[27*t+18:27*t+27] = -W[t]; vecs.append(b)
    return np.array(vecs)
for p in sys.argv[1:]:
    U, V, W = load(p); J = jac(U, V, W)
    tan = J.shape[1] - np.linalg.matrix_rank(J, tol=1e-8)
    S = sym_tangents(U, V, W); orb = np.linalg.matrix_rank(S, tol=1e-8)
    assert np.allclose(J @ S.T, 0), "symmetry vectors not tangent?!"
    print(f"{p:45s} tangent={tan:3d} orbit={orb:3d} excess={tan-orb:3d}")
