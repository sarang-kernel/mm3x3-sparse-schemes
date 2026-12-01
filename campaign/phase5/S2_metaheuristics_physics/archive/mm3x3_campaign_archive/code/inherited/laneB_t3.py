"""Lane B helpers. Scheme = (U, V, W) arrays of shape (23, 9).  A, B row-major (3r+c); W column-major (3c+r).
Identity: C[r][c] = sum_t W[t][3c+r] * (sum_i U[t][i] A[i]) (sum_j V[t][j] B[j]).
Sandwich action (P, Q, R invertible): U -> P^-T U Q^T, V -> Q^-T V R^T, W -> P W R^-1 (matrices via mat/vec below)."""
import itertools, json
import numpy as np
from fractions import Fraction

TGT = np.zeros((9, 9, 9), dtype=np.int64)
for i, j, k in itertools.product(range(9), repeat=3):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    TGT[i, j, k] = int(ak == bi and cr == ai and cc == bj)

def load_txt(path):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    X = np.array(rows, dtype=np.int64); return X[:, :9], X[:, 9:18], X[:, 18:]

def save_txt(path, U, V, W):
    with open(path, "w") as f:
        f.write(f"{len(U)}\n")
        for t in range(len(U)):
            f.write(" ".join(str(int(v)) for v in list(U[t]) + list(V[t]) + list(W[t])) + "\n")

def load_json(path):
    d = json.load(open(path))
    dec = lambda v: Fraction(v) if isinstance(v, int) else Fraction(v[0], v[1])
    return tuple(np.array([[dec(v) for v in row] for row in d[key]], dtype=object) for key in ("u", "v", "w"))

def save_json(path, U, V, W):
    enc = lambda v: int(v) if Fraction(v).denominator == 1 else [Fraction(v).numerator, Fraction(v).denominator]
    json.dump({"u": [[enc(v) for v in row] for row in U], "v": [[enc(v) for v in row] for row in V],
               "w": [[enc(v) for v in row] for row in W]}, open(path, "w"))

def tensor(U, V, W):
    """9x9x9 tensor sum_t u_t (x) v_t (x) w_t (object or int)."""
    return np.einsum("ti,tj,tk->ijk", U, V, W)

def residual_modp(U, V, W, p):
    return (tensor(U % p, V % p, W % p) - TGT) % p

def valid_modp(U, V, W, p): return not residual_modp(U, V, W, p).any()

def valid_exact(U, V, W):
    T = tensor(U.astype(object), V.astype(object), W.astype(object))
    return all(T[i, j, k] == TGT[i, j, k] for i, j, k in itertools.product(range(9), repeat=3))

def support(*blocks): return sum(int(np.count_nonzero(b)) for b in blocks)

# --- matrix views -----------------------------------------------------------
def mat_rm(v):  return np.array(v).reshape(3, 3)          # row-major (A, B, U, V)
def vec_rm(M):  return np.array(M).reshape(9)
def mat_cm(v):  return np.array(v).reshape(3, 3).T        # column-major (W): index 3c+r -> M[r][c]
def vec_cm(M):  return np.array(M).T.reshape(9)

def sandwich(U, V, W, P, Q, R, inv):
    """Apply (P,Q,R). inv(M) must return the inverse of M in the same ring (mod p or Fraction)."""
    PiT, QiT, Ri = inv(P).T, inv(Q).T, inv(R)
    U2 = np.array([vec_rm(PiT @ mat_rm(u) @ Q.T) for u in U])
    V2 = np.array([vec_rm(QiT @ mat_rm(v) @ R.T) for v in V])
    W2 = np.array([vec_cm(P @ mat_cm(w) @ Ri) for w in W])
    return U2, V2, W2

def inv_modp(M, p):
    """Inverse of a 3x3 integer matrix mod p via adjugate."""
    M = np.array(M, dtype=np.int64) % p
    det = int(round(np.linalg.det(M.astype(float)))) % p
    if det == 0: raise ValueError("singular")
    adj = np.array([[(M[(j+1)%3,(i+1)%3]*M[(j+2)%3,(i+2)%3]-M[(j+1)%3,(i+2)%3]*M[(j+2)%3,(i+1)%3]) for j in range(3)] for i in range(3)], dtype=np.int64)
    return (adj * pow(det, -1, p)) % p

def inv_frac(M):
    M = np.array(M, dtype=object); n = 3
    A = [[Fraction(M[i, j]) for j in range(n)] + [Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0); A[c], A[piv] = A[piv], A[c]
        f = A[c][c]; A[c] = [x / f for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                g = A[r][c]; A[r] = [x - g * y for x, y in zip(A[r], A[c])]
    return np.array([[A[i][n + j] for j in range(n)] for i in range(n)], dtype=object)

def gl3_modp(p):
    for ent in itertools.product(range(p), repeat=9):
        M = np.array(ent, dtype=np.int64).reshape(3, 3)
        d = int(round(np.linalg.det(M.astype(float))))
        if d % p: yield M

if __name__ == "__main__":
    U, V, W = load_txt("ours138_mod3.txt")
    print("138 mod3 valid:", valid_modp(U, V, W, 3), "support", support(U, V, W))
    Uq, Vq, Wq = load_json("best138_solution.json")
    print("138 exact valid:", valid_exact(Uq, Vq, Wq), "support", support(Uq, Vq, Wq))
    # validate the sandwich formula on a random exact transform
    import random; random.seed(1)
    rnd = lambda: np.array([[Fraction(random.choice([-1, 0, 1, 2])) for _ in range(3)] for _ in range(3)], dtype=object)
    while True:
        P, Q, R = rnd(), rnd(), rnd()
        try: inv_frac(P); inv_frac(Q); inv_frac(R); break
        except StopIteration: pass
    U2, V2, W2 = sandwich(Uq, Vq, Wq, P, Q, R, inv_frac)
    print("sandwich(exact) valid:", valid_exact(U2, V2, W2), "support", support(U2, V2, W2))
    P3 = np.array([[1, 1, 0], [0, 1, 0], [0, 0, 1]]); I = np.eye(3, dtype=np.int64)
    U3, V3, W3 = sandwich(U, V, W, P3, I, I, lambda M: inv_modp(M, 3))
    print("sandwich(mod3) valid:", valid_modp(U3, V3, W3, 3), "support", support(U3 % 3, V3 % 3, W3 % 3))
