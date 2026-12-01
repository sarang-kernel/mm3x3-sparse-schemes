"""SAT large-neighbourhood search over GF(2) for sparse 3x3 rank-23 schemes.

Pick m of the 23 terms, keep the rest fixed. The freed terms must exactly decompose the residual
tensor  T - sum(fixed)  (mod 2) with m rank-one terms whose total support <= budget.
A SAT solver answers this exhaustively: SAT = improvement found, UNSAT = none in this neighbourhood.

Usage: python3 lns.py scheme.txt outdir seconds m seed [target]
"""
import sys, random, time, itertools, os
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

def load(path):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(tuple(x % 2 for x in r[9*s:9*s+9]) for s in range(3)) for r in rows]

def target(i, j, k):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    return int(ak == bi and cr == ai and cc == bj)

TGT = {(i, j, k): target(i, j, k) for i, j, k in itertools.product(range(9), repeat=3)}

def support(S): return sum(sum(f) for t in S for f in t)

def check(S):
    for (i, j, k), tg in TGT.items():
        if sum(t[0][i] & t[1][j] & t[2][k] for t in S) % 2 != tg: return False
    return True

def save(S, path):
    with open(path, "w") as f:
        f.write(f"{len(S)}\n")
        for t in S: f.write(" ".join(map(str, t[0] + t[1] + t[2])) + "\n")

def solve_residual(fixed, m, budget, timeout_conf=None, lex=True, cnf_out=None):
    res = {}
    for key, tg in TGT.items():
        i, j, k = key
        res[key] = (tg + sum(t[0][i] & t[1][j] & t[2][k] for t in fixed)) % 2
    pool = IDPool()
    x = lambda t, s, i: pool.id(("x", t, s, i))
    clauses = []; xors = []
    for t in range(m):
        for s in range(3):  # each factor nonzero
            clauses.append([x(t, s, i) for i in range(9)])
    # products p_t,ijk = u_ti & v_tj & w_tk ; restrict to where needed (all 729)
    for (i, j, k), r in res.items():
        ps = []
        for t in range(m):
            p = pool.id(("p", t, i, j, k)); ps.append(p)
            a, b, c = x(t, 0, i), x(t, 1, j), x(t, 2, k)
            clauses += [[-p, a], [-p, b], [-p, c], [p, -a, -b, -c]]
        xors.append((ps, bool(r)))
    # symmetry breaking: freed terms sorted lexicographically by their u factor (u_0 <=lex u_1 <= ...)
    if lex:
        for t in range(m - 1):
            a = [x(t, 0, i) for i in range(9)]; b = [x(t + 1, 0, i) for i in range(9)]
            e = [pool.id(("e", t, i)) for i in range(10)]
            clauses.append([e[0]])
            for i in range(9):
                clauses.append([-e[i], -a[i], b[i]])                 # prefix equal -> a_i <= b_i
                clauses.append([-e[i], a[i], b[i], e[i + 1]])        # prefix equal and a_i==b_i -> e_{i+1}
                clauses.append([-e[i], -a[i], -b[i], e[i + 1]])
    lits = [x(t, s, i) for t in range(m) for s in range(3) for i in range(9)]
    card = CardEnc.atmost(lits=lits, bound=budget, vpool=pool, encoding=EncType.seqcounter)
    clauses += card.clauses
    # lexicographic symmetry breaking between freed terms is skipped; CMS handles XORs natively
    for ps, r in xors:
        for signs in itertools.product([0, 1], repeat=len(ps)):
            if sum(signs) % 2 != r:
                clauses.append([(-ps[t] if signs[t] else ps[t]) for t in range(len(ps))])
    if cnf_out is not None:
        nv = max(abs(l) for c in clauses for l in c)
        with open(cnf_out, "w") as f:
            f.write(f"p cnf {nv} {len(clauses)}\n")
            for c in clauses: f.write(" ".join(map(str, c)) + " 0\n")
        return "written"
    with Solver(name="cadical153", bootstrap_with=clauses) as sol:
        if not sol.solve(): return None
        model = set(l for l in sol.get_model() if l > 0)
    return [tuple(tuple(int(x(t, s, i) in model) for i in range(9)) for s in range(3)) for t in range(m)]

if __name__ == "__main__":
    path, outdir, secs, m, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    goal = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    rng = random.Random(seed)
    S = load(path); assert check(S)
    cur = support(S); t0 = time.time(); tries = unsat = 0
    print(f"start support {cur}", flush=True)
    while time.time() - t0 < secs and cur > goal:
        idx = sorted(rng.sample(range(len(S)), m))
        free = [S[i] for i in idx]; fixed = [S[i] for i in range(len(S)) if i not in idx]
        fs = support(free)
        new = solve_residual(fixed, m, fs - 1)
        tries += 1
        if new is None: unsat += 1; continue
        S2 = fixed + new
        assert check(S2)
        S = S2; cur = support(S)
        print(f"[{time.time()-t0:.0f}s] try {tries}: improved to support {cur}", flush=True)
        save(S, os.path.join(outdir, f"lns_s{cur}_{seed}.txt"))
    print(f"done support={cur} tries={tries} unsat={unsat}")
