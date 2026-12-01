"""common.py -- shared helpers for the slice-1 strict methods T11..T20 (Phase 11, 4 November 2026).

Scheme representation inside the slice: a list of products, each a list of 27 Fractions (u | v | w in the hill
convention of verify.py: A[x][y] = u[3x+y], B[y][z] = v[3y+z], C[z][x] = w[3z+x]).
Only allowed inputs are loaded here: the files of P11/starts, the integer collection hks_all.npy and the schoolbook
scheme (built below); the methods add random states.  Nothing of R is read.
"""
import json
import os
import subprocess
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
P11 = os.path.abspath(os.path.join(HERE, ".."))
CAMP = os.path.abspath(os.path.join(P11, ".."))
STARTS = os.path.join(P11, "starts")
SCHEMES = os.path.join(P11, "schemes")
HKS_NPY = os.path.join(CAMP, "phase5", "S5_ml_reformulations_process", "hks", "hks_all.npy")
TOOLS10 = os.path.join(CAMP, "phase10_search")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
PYEXE = sys.executable

TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
TGT_LIST = sorted(TGT)


def q(e):
    return F(e[0], e[1]) if isinstance(e, list) else F(e)


def load_hill(path_or_dict):
    d = json.load(open(path_or_dict)) if isinstance(path_or_dict, str) else path_or_dict
    return [[q(e) for e in d["u"][t]] + [q(e) for e in d["v"][t]] + [q(e) for e in d["w"][t]] for t in range(len(d["u"]))]


def to_hill(s):
    qq = lambda x: int(x) if F(x).denominator == 1 else [F(x).numerator, F(x).denominator]
    return {"u": [[qq(x) for x in r[:9]] for r in s], "v": [[qq(x) for x in r[9:18]] for r in s],
            "w": [[qq(x) for x in r[18:]] for r in s]}


def clean(s):
    return [list(r) for r in s if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]


def support(s):
    return sum(1 for r in clean(s) for x in r if x)


def rank(s):
    return len(clean(s))


def valid_exact(s):
    s = clean(s)
    for i in range(9):
        for j in range(9):
            for k in range(9):
                if sum(r[i] * r[9 + j] * r[18 + k] for r in s) != (1 if (i, j, k) in TGT else 0):
                    return False
    return True


def valid_fast(s):
    """numpy check for integer / small rational schemes (float64, exact for small integers); confirm with valid_exact."""
    import numpy as np
    s = clean(s)
    if not s:
        return False
    X = np.array([[float(x) for x in r] for r in s])
    T = np.einsum("ti,tj,tk->ijk", X[:, :9], X[:, 9:18], X[:, 18:])
    return bool(np.allclose(T, target_tensor(), atol=1e-9))


_TT = None


def target_tensor():
    global _TT
    if _TT is None:
        import numpy as np
        _TT = np.zeros((9, 9, 9))
        for c in TGT:
            _TT[c] = 1
    return _TT


def cells(s):
    c = {}
    for t, r in enumerate(s):
        for i in range(9):
            if r[i]:
                for j in range(9):
                    if r[9 + j]:
                        for k in range(9):
                            if r[18 + k]:
                                c.setdefault((i, j, k), []).append(t)
    return c


def schoolbook():
    s = []
    for x in range(3):
        for y in range(3):
            for z in range(3):
                r = [F(0)] * 27
                r[3 * x + y] = F(1); r[9 + 3 * y + z] = F(1); r[18 + 3 * z + x] = F(1)
                s.append(r)
    return s


def starts():
    """name -> scheme for every json file of P11/starts (all allowed on the strict track)."""
    out = {}
    if os.path.isdir(STARTS):
        for fn in sorted(os.listdir(STARTS)):
            if fn.endswith(".json"):
                try:
                    out[fn[:-5]] = load_hill(os.path.join(STARTS, fn))
                except Exception:
                    pass
    return out


def hks(n=None, max_support=None):
    """the integer collection as an int8 array (N, 23, 27); optionally only schemes of support <= max_support."""
    import numpy as np
    A = np.load(HKS_NPY)
    if max_support is not None:
        sup = (A != 0).reshape(A.shape[0], -1).sum(1)
        A = A[sup <= max_support]
    return A if n is None else A[:n]


def from_int(arr):
    return [[F(int(x)) for x in r] for r in arr]


def verify_file(path):
    """runs P11/verify.py on a file; returns its JSON record."""
    r = subprocess.run([PYEXE, os.path.join(P11, "verify.py"), path], capture_output=True, text=True, timeout=600)
    return json.loads(r.stdout.strip().splitlines()[-1])


def save_scheme(method_id, s, tag="", control=False):
    """writes P11/schemes/<method_id>_<n>.json (never overwrites) and verifies it with verify.py.  Positive-control
    outputs (re-found known objects) go to slice1/out/controls/<method_id>_ctrl_<n>.json instead."""
    d = os.path.join(OUT, "controls") if control else SCHEMES
    stem = f"{method_id}_ctrl" if control else method_id
    os.makedirs(d, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(d, f"{stem}_{n}.json")):
        n += 1
    p = os.path.join(d, f"{stem}_{n}.json")
    json.dump(to_hill(clean(s)), open(p, "w"))
    rec = verify_file(p)
    rec["tag"] = tag
    return p, rec


class Log:
    """append-only JSON-lines run log in slice1/out/<name>.jsonl"""

    def __init__(self, name):
        self.path = os.path.join(OUT, name + ".jsonl")
        self.t0 = time.time()

    def __call__(self, **kw):
        kw.setdefault("t", round(time.time() - self.t0, 2))
        with open(self.path, "a") as f:
            f.write(json.dumps(kw, default=str) + "\n")


def cpu_seconds():
    import psutil
    t = psutil.Process().cpu_times()
    return t.user + t.system


def tools10():
    if TOOLS10 not in sys.path:
        sys.path.insert(0, TOOLS10)
