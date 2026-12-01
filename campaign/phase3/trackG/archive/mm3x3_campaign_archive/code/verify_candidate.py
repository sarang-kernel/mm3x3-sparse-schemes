"""Stop-rule-2 pipeline for a mod-3 candidate.  Nothing here trusts the search code.
  python verify_candidate.py candidate_mod3.txt
Steps: independent mod-3 Brent check -> gfplift (PRIME=3) -> independent exact check over Q -> hill format check
-> comparison with known schemes (rank-1 tensor multiset, invariant to slot order and rescaling)."""
import sys, os, json, itertools, subprocess
from fractions import Fraction

def tgt(i, j, k):
    ar, ac = divmod(i, 3); br, bc = divmod(j, 3); wc, wr = divmod(k, 3)
    return int(ac == br and bc == wc and wr == ar)

def rows_txt(fp):
    t = open(fp).read().split(); n = int(t[0]); v = [int(x) for x in t[1:1 + 27 * n]]
    return [v[27 * i:27 * i + 27] for i in range(n)]

def rows_json(fp):
    d = json.load(open(fp)); cv = lambda x: Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
    return [[cv(x) for x in d["u"][t]] + [cv(x) for x in d["v"][t]] + [cv(x) for x in d["w"][t]] for t in range(len(d["u"]))]

def fails(rows, mod=None):
    bad = 0
    for i, j, k in itertools.product(range(9), repeat=3):
        s = sum(r[i] * r[9 + j] * r[18 + k] for r in rows) - tgt(i, j, k)
        if (s % mod if mod else s) != 0: bad += 1
    return bad

def tensors(rows):
    out = []
    for r in rows:
        out.append(frozenset(((i, j, k), Fraction(r[i]) * r[9 + j] * r[18 + k])
                             for i in range(9) if r[i] for j in range(9) if r[9 + j] for k in range(9) if r[18 + k]))
    return sorted(out, key=lambda s: sorted(s))

def main():
    cand = sys.argv[1]; R = rows_txt(cand)
    sup3 = sum(1 for r in R for v in r if v % 3)
    rep = {"candidate": cand, "rank": len(R), "support_mod3": sup3, "fail_mod3": fails(R, 3)}
    out = cand.replace(".txt", "_lifted.json")
    e = dict(os.environ); e["PRIME"] = "3"
    p = subprocess.run([sys.executable, "gfplift.py", cand, out], capture_output=True, text=True, env=e, timeout=1800)
    rep["lift_log"] = (p.stdout + p.stderr).strip()[-400:]
    if os.path.exists(out):
        Q = rows_json(out)
        d = json.load(open(out))
        mx = max(max(abs(x[0]), x[1]) if isinstance(x, list) else abs(x) for k in "uvw" for r in d[k] for x in r)
        rep.update(support_Q=sum(1 for r in Q for v in r if v != 0), fail_Q=fails(Q), max_abs_coeff=mx,
                   hill_ok=(fails(Q) == 0 and mx <= 1_000_000 and 1 <= len(Q) <= 40),
                   coeffs=sorted({str(v) for r in Q for v in r if v != 0}, key=lambda s: Fraction(s)))
        known = {}
        for name in ("best138_solution.json", "smirnov139_solution.json"):
            if os.path.exists(name): known[name] = rows_json(name)
        for name in ("laderman.txt", "smirnov.txt"):
            if os.path.exists(name): known[name] = [[Fraction(x) for x in r] for r in rows_txt(name)]
        rep["matches_known"] = [n for n, K in known.items() if tensors(K) == tensors(Q)]
    print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main()
