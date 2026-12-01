"""Track B common helpers: independent verification (from the matrix-product definition),
scheme I/O, HKS .exp parsing.  Convention: u idx 3*row+col of A, v idx 3*row+col of B,
w idx 3*col+row of C.  Verification does NOT reuse the walker's target table: it multiplies
symbolic matrices via the bilinear map and compares to the definition of the product."""
import re, json
import numpy as np
from fractions import Fraction

def read_scheme(path):
    toks = open(path).read().split()
    n = int(toks[0]); vals = list(map(int, toks[1:1+27*n]))
    assert len(vals) == 27*n, path
    return np.array(vals, dtype=np.int64).reshape(n, 3, 9)

def decode_end(s):
    """walker JSONL 'end' field: products separated by ';', 27 digits each (values 0..p-1)."""
    prods = [list(map(int, list(p))) for p in s.split(';') if p]
    return np.array(prods, dtype=np.int64).reshape(len(prods), 3, 9)

def brent_residual(sch, p=None):
    """Residual of all 729 Brent identities, computed from the DEFINITION:
    for every elementary A=E_ab, B=E_cd the scheme's output must equal the product E_ab E_cd.
    Returns the number of violated identities (over Z if p is None else mod p)."""
    sch = np.asarray(sch, dtype=np.int64)
    n = sch.shape[0]
    bad = 0
    for a in range(3):
        for b in range(3):
            A = np.zeros((3,3), dtype=np.int64); A[a,b] = 1
            for c in range(3):
                for d in range(3):
                    B = np.zeros((3,3), dtype=np.int64); B[c,d] = 1
                    true = A @ B                                  # the definition
                    # scheme: m_t = <u_t, A> <v_t, B>;  C[row,col] = sum_t w_t[3*col+row] m_t
                    m = (sch[:,0,:] @ A.reshape(9)) * (sch[:,1,:] @ B.reshape(9))
                    Cflat = sch[:,2,:].T @ m                    # index 3*col+row
                    C = Cflat.reshape(3,3).T                     # [row, col]
                    diff = C - true
                    if p is not None: diff = diff % p
                    bad += int(np.count_nonzero(diff))
    return bad

def random_matrix_check(sch, p, trials=20, seed=1):
    """Second independent check: random integer matrices mod p."""
    rng = np.random.default_rng(seed)
    sch = np.asarray(sch, dtype=np.int64)
    for _ in range(trials):
        A = rng.integers(0, p, (3,3)); B = rng.integers(0, p, (3,3))
        m = (sch[:,0,:] @ A.reshape(9)) * (sch[:,1,:] @ B.reshape(9))
        C = (sch[:,2,:].T @ m).reshape(3,3).T
        if np.any((C - A @ B) % p): return False
    return True

_term = re.compile(r'([+-]?)\s*([abc])(\d)(\d)')
def parse_exp(exp):
    """HKS .exp line '(a11 + a12)*(b21 - b22)*(c11)' -> 27-vector.  c_pq maps to w index 3*(p-1)+(q-1)
    (the HKS third factor already indexes C transposed; verified against Brent identities)."""
    rows = []
    for line in exp.strip().split('\n'):
        line = line.strip()
        if not line: continue
        parts = re.findall(r'\(([^()]*)\)', line)
        assert len(parts) == 3, line
        vec = np.zeros(27, dtype=np.int64)
        for k, part in enumerate(parts):
            for sgn, letter, i, j in _term.findall(part):
                s = -1 if sgn == '-' else 1
                idx = 3*(int(i)-1) + (int(j)-1)
                vec[9*k + idx] += s
        rows.append(vec)
    return np.array(rows).reshape(len(rows), 3, 9)

def write_block(fh, name, sch):
    fh.write(name + '\n' + str(len(sch)) + '\n')
    for t in range(len(sch)):
        fh.write(' '.join(str(int(x)) for x in sch[t].reshape(27)) + '\n')

_TARGET = None
def target_tensor():
    """729-entry target computed from the definition (elementary matrices), not from a formula."""
    global _TARGET
    if _TARGET is None:
        T = np.zeros((9,9,9), dtype=np.int64)
        for a in range(3):
            for b in range(3):
                A = np.zeros((3,3), dtype=np.int64); A[a,b] = 1
                for c in range(3):
                    for d in range(3):
                        B = np.zeros((3,3), dtype=np.int64); B[c,d] = 1
                        Cm = A @ B
                        for r in range(3):
                            for col in range(3):
                                T[3*a+b, 3*c+d, 3*col+r] = Cm[r, col]
        _TARGET = T
    return _TARGET

def brent_fast(sch, p=None):
    sch = np.asarray(sch, dtype=np.int64)
    T = np.einsum('ti,tj,tk->ijk', sch[:,0,:], sch[:,1,:], sch[:,2,:]) - target_tensor()
    if p is not None: T = T % p
    return int(np.count_nonzero(T))
