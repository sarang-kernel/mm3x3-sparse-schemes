"""sym_s4.py -- linear symmetries of the 3x3 matmul tensor over a finite field (tables from linsat.make_ring).
Trilinear form tr(A B W) with u,v,w the row-major coordinates of A, B, W (w index 3k+i <-> C^T, hill convention).
Inner symmetry (P,Q,R) in GL3^3: (A,B,W) -> (P A Q^-1, Q B R^-1, R W P^-1); the induced map on factor vectors is
the contragredient U -> P^-T U Q^T etc.  Outer: cyclic rotation (u,v,w)->(v,w,u) and transpose (A,B,W)->(W^T,B^T,A^T).
All maps are returned as 27x27 matrices (lists) over the ring, acting on the 27-coordinate product vector."""
import itertools
from linsat import make_ring, TARGET

class Field:
    def __init__(self, name):
        self.R = make_ring(name); self.q = self.R["q"]; self.add = self.R["add"]; self.mul = self.R["mul"]
        self.inv = self.R["inv"]; self.neg = self.R["neg"]
    def matmul(self, X, Y):
        n, m, k = len(X), len(Y[0]), len(Y)
        Z = [[0] * m for _ in range(n)]
        for i in range(n):
            for j in range(m):
                s = 0
                for l in range(k): s = self.add[s][self.mul[X[i][l]][Y[l][j]]]
                Z[i][j] = s
        return Z
    def transpose(self, X): return [list(r) for r in zip(*X)]
    def inverse(self, X):
        n = len(X); A = [list(r) + [int(i == j) for j in range(n)] for i, r in enumerate(X)]
        for c in range(n):
            piv = next((r for r in range(c, n) if A[r][c] != 0), None)
            if piv is None: raise ValueError("singular")
            A[c], A[piv] = A[piv], A[c]
            k = self.inv[A[c][c]]; A[c] = [self.mul[k][x] for x in A[c]]
            for r in range(n):
                if r != c and A[r][c] != 0:
                    f = self.neg[A[r][c]]
                    A[r] = [self.add[A[r][j]][self.mul[f][A[c][j]]] for j in range(2 * n)]
        return [r[n:] for r in A]
    def kron_map(self, X, Y):
        """9x9 matrix of U -> X U Y on row-major coordinates"""
        M = [[0] * 9 for _ in range(9)]
        for i, j in itertools.product(range(3), repeat=2):
            for k, l in itertools.product(range(3), repeat=2):
                M[3 * i + j][3 * k + l] = self.mul[X[i][k]][Y[l][j]]
        return M
    def block_diag(self, Mu, Mv, Mw):
        M = [[0] * 27 for _ in range(27)]
        for s, B in enumerate((Mu, Mv, Mw)):
            for i in range(9):
                for j in range(9): M[9 * s + i][9 * s + j] = B[i][j]
        return M
    def inner(self, P, Q, R):
        Pt, Qt, Rt = self.transpose(P), self.transpose(Q), self.transpose(R)
        Pit, Qit, Rit = self.inverse(Pt), self.inverse(Qt), self.inverse(Rt)
        return self.block_diag(self.kron_map(Pit, Qt), self.kron_map(Qit, Rt), self.kron_map(Rit, Pt))
    def perm27(self, pi):
        """matrix of y[pi[c]] = x[c]"""
        M = [[0] * 27 for _ in range(27)]
        for c in range(27): M[pi[c]][c] = 1
        return M
    def rot(self):
        return self.perm27([(c + 18) % 27 for c in range(27)])    # (u,v,w) -> (v,w,u): y[c+18]=x[c]... y_w = x_u? see apply()
    def apply(self, M, x):
        return [self._dot(M[d], x) for d in range(27)]
    def _dot(self, row, x):
        s = 0
        for c in range(27):
            if row[c] and x[c]: s = self.add[s][self.mul[row[c]][x[c]]]
        return s
    def compose(self, M1, M2): return self.matmul(M1, M2)
    def identity27(self): return [[int(i == j) for j in range(27)] for i in range(27)]
    def order(self, M):
        I = self.identity27(); A = M; n = 1
        while A != I:
            A = self.matmul(A, M); n += 1
            if n > 200: return None
        return n
    def preserves_target(self, M):
        """check that the rank-one tensor map induced by M preserves T: sum over the schoolbook scheme"""
        rows = []
        for i, j, k in itertools.product(range(3), repeat=3):
            r = [0] * 27; r[3 * i + j] = 1; r[9 + 3 * j + k] = 1; r[18 + 3 * k + i] = 1; rows.append(r)
        img = [self.apply(M, r) for r in rows]
        return check(img, self)

def check(rows, F):
    bad = 0
    for (a, b, c), t in TARGET.items():
        s = 0
        for r in rows: s = F.add[s][F.mul[F.mul[r[a]][r[9 + b]]][r[18 + c]]]
        if s != t: bad += 1
    return bad

def tensor_action(F, M, p):
    """729x729 matrix (numpy, mod p) of the action of x -> M x on rank-one tensors, for M whose 9x9 blocks form a
    block permutation (inner GL3^3 elements, cyclic rotation, transpose, and their products)."""
    import numpy as np
    A = np.array(M) % p
    blocks = []; perm = []
    for s_out in range(3):
        src = [s for s in range(3) if A[9 * s_out:9 * s_out + 9, 9 * s:9 * s + 9].any()]
        assert len(src) == 1, "not a block permutation"
        perm.append(src[0]); blocks.append(A[9 * s_out:9 * s_out + 9, 9 * src[0]:9 * src[0] + 9])
    labels = "def"      # input axes for blocks 0,1,2
    sub = ",".join(f"{'abc'[s]}{labels[perm[s]]}" for s in range(3)) + "->abcdef"
    return np.einsum(sub, blocks[0], blocks[1], blocks[2]).reshape(729, 729) % p

def pivot_cells(F, group_mats, p):
    """cells whose coordinate functionals are independent on the common fixed subspace of the given tensor maps
    (prime field p): if S - T is fixed by every map and vanishes on these cells, S = T.  Returns (cells, count)."""
    import numpy as np
    cells = sorted(TARGET)
    A = np.vstack([(tensor_action(F, M, p) - np.eye(729, dtype=np.int64)) % p for M in group_mats])
    n = 729; piv = []; r = 0
    for c in range(n):
        rows_ = [i for i in range(r, A.shape[0]) if A[i, c] % p]
        if not rows_: continue
        A[[r, rows_[0]]] = A[[rows_[0], r]]
        A[r] = (A[r] * pow(int(A[r, c]), -1, p)) % p
        nz = np.nonzero(A[:, c])[0]
        for i in nz:
            if i != r: A[i] = (A[i] - A[i, c] * A[r]) % p
        piv.append(c); r += 1
        if r == A.shape[0]: break
    free = [c for c in range(n) if c not in set(piv)]
    return [cells[c] for c in free], len(free)
