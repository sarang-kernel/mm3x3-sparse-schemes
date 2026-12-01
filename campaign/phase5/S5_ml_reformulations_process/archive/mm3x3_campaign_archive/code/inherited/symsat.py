"""Exact SAT search for GF(2) rank-<=23 schemes invariant under a support-preserving involution M.

Scheme = `a` pair orbits {x, Mx} + `b` fixed terms z (Mz = z).  2a + b <= 23 (empty slots allowed).
Question: is there such a scheme with total support <= B ?
Usage: python3 symsat.py a b B [--fix-from scheme.txt --free k --seed s] [--timeout sec]
"""
import sys, itertools, argparse, time, random
import numpy as np, pycryptosat
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import symmap, findsym as F, lns

M = symmap.term_map(5, 32, 0, 32)
perm = [int(np.nonzero(M[:, b])[0][0]) for b in range(27)]      # image bit of bit b: (Mx)[perm[b]] = x[b]
inv = [0]*27
for b in range(27): inv[perm[b]] = b                              # (Mx)[c] = x[inv[c]]
cycles, seen = [], set()
for b in range(27):
    if b in seen: continue
    c = [b]; seen.add(b); n = perm[b]
    while n not in seen: c.append(n); seen.add(n); n = perm[n]
    cycles.append(c)

def build(a, bfix, B, fixed_terms=None, fixed_pairs=None):
    pool = IDPool(); clauses = []; xors = []
    X = [[pool.id(("x", o, i)) for i in range(27)] for o in range(a)]
    Zc = [[pool.id(("z", f, ci)) for ci in range(len(cycles))] for f in range(bfix)]
    Z = [[None]*27 for _ in range(bfix)]
    for f in range(bfix):
        for ci, c in enumerate(cycles):
            for b in c: Z[f][b] = Zc[f][ci]
    inst = []                                   # each instance: list of 27 literals
    for o in range(a):
        inst.append(X[o]); inst.append([X[o][inv[c]] for c in range(27)])
    for f in range(bfix): inst.append(Z[f])
    # optional: pin some orbits to given values (for neighbourhood search / sanity)
    if fixed_pairs:
        for o, vec in fixed_pairs.items():
            for i in range(27): clauses.append([X[o][i] if vec[i] else -X[o][i]])
    if fixed_terms:
        for f, vec in fixed_terms.items():
            for i in range(27): clauses.append([Z[f][i] if vec[i] else -Z[f][i]])
    for (i, j, k), tg in lns.TGT.items():
        ps = []
        for n, L in enumerate(inst):
            p = pool.id(("p", n, i, j, k)); ps.append(p)
            A, Bv, C = L[i], L[9 + j], L[18 + k]
            clauses += [[-p, A], [-p, Bv], [-p, C], [p, -A, -Bv, -C]]
        xors.append((ps, bool(tg)))
    # support <= B  (pair bits count twice, fixed-term bits count per position)
    lits = [l for o in range(a) for l in X[o] for _ in (0, 1)] + [l for f in range(bfix) for l in Z[f]]
    card = CardEnc.atmost(lits=lits, bound=B, vpool=pool, encoding=EncType.seqcounter)
    clauses += card.clauses
    # symmetry breaking between pair orbits: first-9-bit (u factor) lex order only as weak tie-break is skipped
    return pool, clauses, xors, X, Z

def solve(a, bfix, B, fixed_terms=None, fixed_pairs=None, timeout=None):
    pool, clauses, xors, X, Z = build(a, bfix, B, fixed_terms, fixed_pairs)
    s = pycryptosat.Solver(threads=1, time_limit=timeout if timeout else 10**9)
    for c in clauses: s.add_clause(c)
    for ps, r in xors: s.add_xor_clause(ps, r)
    ok, model = s.solve()
    if ok is None: return "TIMEOUT", None
    if not ok: return "UNSAT", None
    val = lambda l: bool(model[l])
    terms = []
    for o in range(a):
        x = [int(val(l)) for l in X[o]]; y = [x[inv[c]] for c in range(27)]
        for v in (x, y):
            if any(v[:9]) and any(v[9:18]) and any(v[18:]): terms.append((tuple(v[:9]), tuple(v[9:18]), tuple(v[18:])))
    for f in range(bfix):
        z = [int(val(l)) for l in Z[f]]
        if any(z[:9]) and any(z[9:18]) and any(z[18:]): terms.append((tuple(z[:9]), tuple(z[9:18]), tuple(z[18:])))
    return "SAT", terms

def smirnov_orbits():
    S = F.load("ours139.txt"); vec = lambda t: list(t[0] + t[1] + t[2])
    fixed, pairs, used = [], [], set()
    for idx, t in enumerate(S):
        if idx in used: continue
        v = vec(t); img = [v[inv[c]] for c in range(27)]
        if img == v: fixed.append(v); used.add(idx)
        else:
            j = next(j for j, u in enumerate(S) if vec(u) == img); used |= {idx, j}; pairs.append(v)
    return pairs, fixed

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("a", type=int); ap.add_argument("b", type=int); ap.add_argument("B", type=int)
    ap.add_argument("--free-pairs", type=int, default=None); ap.add_argument("--free-fixed", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--timeout", type=float, default=None)
    args = ap.parse_args()
    fp = ft = None
    if args.free_pairs is not None:
        pairs, fixed = smirnov_orbits(); rng = random.Random(args.seed)
        keep = rng.sample(range(len(pairs)), len(pairs) - args.free_pairs)
        fp = {o: pairs[o] for o in keep}
        keepf = rng.sample(range(len(fixed)), len(fixed) - (args.free_fixed or 0))
        ft = {f: fixed[f] for f in keepf}
    t0 = time.time(); st, terms = solve(args.a, args.b, args.B, ft, fp, args.timeout)
    msg = f"a={args.a} b={args.b} B={args.B} free_pairs={args.free_pairs} free_fixed={args.free_fixed}: {st} in {time.time()-t0:.1f}s"
    if terms:
        ok = lns.check(terms); sup = lns.support(terms)
        msg += f"  -> rank {len(terms)} support {sup} valid={ok}"
        if ok: lns.save(terms, f"symsat_r{len(terms)}_s{sup}_{int(time.time())}.txt")
    print(msg, flush=True)
