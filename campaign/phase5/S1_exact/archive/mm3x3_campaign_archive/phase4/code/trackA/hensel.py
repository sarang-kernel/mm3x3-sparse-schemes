"""Hensel lift of a mod-p scheme to Z/p^k (Newton steps on the 729 Brent equations, Jacobian over F_p) followed by
rational reconstruction with denominators restricted to powers of 2, and exact verification over Q.
Usage: python hensel.py scheme_modp.txt p [k] [out.json]"""
import sys, json, itertools
from fractions import Fraction
import numpy as np

def tgt(i, j, k):
    ar, ac = divmod(i, 3); br, bc = divmod(j, 3); wc, wr = divmod(k, 3)
    return int(ac == br and bc == wc and wr == ar)
CELLS = [(i, j, k) for i in range(9) for j in range(9) for k in range(9)]

def load(path):
    t = open(path).read().split(); r = int(t[0]); return [[int(x) for x in t[1:1 + 27 * r]][27 * i:27 * i + 27] for i in range(r)]

def residual(rows, mod):
    return [(sum(r[i] * r[9 + j] * r[18 + k] for r in rows) - tgt(i, j, k)) % mod for (i, j, k) in CELLS]

def jacobian_modp(rows, p, pat):
    """J[cell][col] = d/dx_{t,c} of sum_t u_t[i] v_t[j] w_t[k] mod p, columns restricted to the coordinates in pat"""
    R = len(rows); rows = [[v % p for v in r] for r in rows]; col = {tc: n for n, tc in enumerate(pat)}
    J = np.zeros((729, len(pat)), dtype=np.int64)
    for n, (i, j, k) in enumerate(CELLS):
        for t, r in enumerate(rows):
            for (c, val) in ((i, r[9 + j] * r[18 + k]), (9 + j, r[i] * r[18 + k]), (18 + k, r[i] * r[9 + j])):
                if (t, c) in col: J[n, col[(t, c)]] += val
    return J % p

def solve_modp(Jm, b, p):
    """one solution x of Jm x = b (mod p) or None; Gaussian elimination"""
    M = np.concatenate([Jm % p, (np.array(b) % p)[:, None]], 1).astype(np.int64); nr, nc = M.shape; nc -= 1
    piv = []; r = 0
    for c in range(nc):
        rows_ = [i for i in range(r, nr) if M[i, c]]
        if not rows_: continue
        i = rows_[0]; M[[r, i]] = M[[i, r]]; M[r] = (M[r] * pow(int(M[r, c]), -1, p)) % p
        for i2 in range(nr):
            if i2 != r and M[i2, c]: M[i2] = (M[i2] - M[i2, c] * M[r]) % p
        piv.append(c); r += 1
        if r == nr: break
    if any(M[i, nc] for i in range(r, nr)): return None
    x = np.zeros(nc, dtype=np.int64)
    for i, c in enumerate(piv): x[c] = M[i, nc]
    return x

def lift(rows, p, k):
    """returns rows over Z/p^k with all Brent equations satisfied mod p^k, or None if a Newton step is inconsistent"""
    R = len(rows); cur = [[v % p for v in r] for r in rows]
    assert not any(residual(cur, p)), "input not valid mod p"
    pat = [(t, c) for t in range(R) for c in range(27) if cur[t][c]]      # support pattern fixed; free directions 0
    Jm = jacobian_modp(cur, p, pat)
    for e in range(1, k):
        mod = p ** (e + 1); res = residual(cur, mod)
        b = [(-(v // p ** e)) % p for v in res]
        assert all(v % p ** e == 0 for v in res)
        x = solve_modp(Jm, b, p)
        if x is None: return None
        for n, (t, c) in enumerate(pat): cur[t][c] = (cur[t][c] + int(x[n]) * p ** e) % mod
    return cur

def ratrec_pow2(a, modn, emax=12, nmax=1 << 24):
    """find n/2^e (|n| <= nmax, 0 <= e <= emax) with n * 2^-e == a mod modn; smallest e first"""
    for e in range(emax + 1):
        n = (a * pow(2, e, modn)) % modn
        if n > modn // 2: n -= modn
        if abs(n) <= nmax and (e == 0 or n % 2): return Fraction(n, 2 ** e)
    return None

def exact_fail_count(rows):
    return sum(1 for (i, j, k) in CELLS if sum(r[i] * r[9 + j] * r[18 + k] for r in rows) != tgt(i, j, k))

if __name__ == "__main__":
    rows = load(sys.argv[1]); p = int(sys.argv[2]); k = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    out = sys.argv[4] if len(sys.argv) > 4 else sys.argv[1].replace(".txt", f"_lift_p{p}.json")
    rep = {"file": sys.argv[1], "p": p, "k": k, "rank": len(rows)}
    L = lift(rows, p, k)
    if L is None: rep["lift"] = "FAILED (inconsistent Newton step)"
    else:
        modn = p ** k; rep["lift"] = "ok mod p^k"; rep["residual_modpk_zero"] = not any(residual(L, modn))
        Q = [[ratrec_pow2(v, modn) for v in r] for r in L]
        if any(v is None for r in Q for v in r): rep["ratrec"] = "FAILED for %d coefficients" % sum(1 for r in Q for v in r if v is None)
        else:
            rep["ratrec"] = "ok"; rep["exact_Q_failures"] = exact_fail_count(Q)
            rep["coeffs"] = sorted({str(v) for r in Q for v in r if v != 0}, key=lambda s: Fraction(s))
            rep["support_Q"] = sum(1 for r in Q for v in r if v != 0)
            rep["scheme_Q"] = [[str(v) for v in r] for r in Q]
    json.dump(rep, open(out, "w"), indent=1); print(json.dumps({kk: v for kk, v in rep.items() if kk != "scheme_Q"}))
