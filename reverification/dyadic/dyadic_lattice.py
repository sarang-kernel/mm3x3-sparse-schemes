"""reverification/dyadic/dyadic_lattice.py

Exact enumeration of the dyadic schemes (every nonzero coefficient of the form +-2^k) that have a given support pattern,
without any bound on the exponents.  Phase 8 of the study did this with CP-SAT for exponents |k| <= 8 (support 138) and
|k| <= 3 (support 139); this script replaces the bounded search by linear algebra.

Equations.  Write each nonzero coefficient as (-1)^s 2^k.  A cell (i, j, k) of the tensor receives the terms
u_t[i] v_t[j] w_t[k] of the products whose three coefficients there are nonzero.  In the patterns examined, every target
cell (value 1) receives one term and every other cell two or three terms (checked below).
  one term, target 1:  the exponents of its three coefficients sum to 0 and their signs multiply to +1;
  two terms, target 0: the two terms have equal exponents and opposite signs;
  three terms, target 0: three signed powers of two sum to zero only as 2^a + 2^a - 2^(a+1), so one term (three choices)
                       has exponent one more than the other two, which are equal with equal signs, and the opposite sign.
For each choice of the large term in every three-term cell, this is a linear system over Z for the exponents and over
GF(2) for the signs.  Its solutions are exactly the dyadic schemes with that support pattern.

Normalisation.  Rescaling a product (u, v, w) -> (a u, b v, w/(ab)) and the diagonal changes of basis act on the
exponents and signs.  As in phase 8, the first nonzero coefficient of every u and every v is fixed to +1 and six further
coefficients to their values in the reference scheme.  This loses no solution if the group acts surjectively on the fixed
coordinates, over Z for the exponents and over GF(2) for the signs; the script checks that the Smith normal form of the
action matrix has all invariant factors equal to 1.

Usage (environment with sympy):  python dyadic_lattice.py      (writes results/dyadic_lattice.json)
"""
import itertools
import json
import os
import time
from fractions import Fraction as F

from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
CAMP = os.path.join(PROJ, "campaign")
SCH = os.path.join(CAMP, "archive_work", "mm3x3_campaign_archive", "data", "schemes")
SOURCES = {"138": os.path.join(CAMP, "phase5", "M5_dyadic", "s138_exact.txt"),
           "smirnov": os.path.join(SCH, "smirnov.txt"), "laneA": os.path.join(SCH, "laneA_139.txt"),
           "c235e": os.path.join(SCH, "new139b_eq_HKS_i41w163c235e.txt"),
           "classD": os.path.join(SCH, "new139_classD_flip_of_hks_10a4b4dj4n.txt")}
SUMMARY = os.path.join(CAMP, "phase8", "results", "phase8_summary.json")
LEAN_DATA = os.path.join(CAMP, "lean", "mm3x3_lean_verification", "data_src")
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}


def load_txt(p):
    t = open(p).read().split()
    r = int(t[0])
    xs = [F(x) for x in t[1:1 + 27 * r]]
    return [xs[27 * i:27 * i + 27] for i in range(r)]


def load_json(p):
    j = json.load(open(p))
    q = lambda x: F(x[0], x[1]) if isinstance(x, list) else F(x)
    return [[q(x) for x in j["u"][i]] + [q(x) for x in j["v"][i]] + [q(x) for x in j["w"][i]] for i in range(len(j["u"]))]


def normalise(s):
    out = []
    for r in s:
        a = next(x for x in r[:9] if x)
        b = next(x for x in r[9:18] if x)
        out.append([x / a for x in r[:9]] + [x / b for x in r[9:18]] + [x * a * b for x in r[18:]])
    return out


def lg2(x):
    x = abs(x)
    n, d = x.numerator, x.denominator
    assert n & (n - 1) == 0 and d & (d - 1) == 0, "coefficient is not a power of two"
    return (n.bit_length() - 1) - (d.bit_length() - 1)


def cells(s):
    c = {}
    for t, r in enumerate(s):
        for i in range(9):
            if not r[i]:
                continue
            for j in range(9):
                if not r[9 + j]:
                    continue
                for k in range(9):
                    if r[18 + k]:
                        c.setdefault((i, j, k), []).append(t)
    return c


def valid_exact(s):
    return all(sum(r[i] * r[9 + j] * r[18 + k] for r in s) == (1 if (i, j, k) in TGT else 0)
               for i in range(9) for j in range(9) for k in range(9))


def action_row(t, c, n):
    """Exponent change of coefficient c of product t under the diagonal torus (x_0..2, y_0..2, z_0..2) and the
    rescalings (rho_t of u, sigma_t of v; w gets -rho_t - sigma_t)."""
    row = [0] * (9 + 2 * n)
    blk, e = divmod(c, 9)
    if blk == 0:
        a, b = divmod(e, 3); row[a] += 1; row[3 + b] -= 1; row[9 + t] += 1
    elif blk == 1:
        a, b = divmod(e, 3); row[3 + a] += 1; row[6 + b] -= 1; row[9 + n + t] += 1
    else:
        zc, xr = divmod(e, 3); row[xr] -= 1; row[6 + zc] += 1; row[9 + t] -= 1; row[9 + n + t] -= 1
    return row


def normalisation_check(s, fixedc):
    n = len(s)
    M = Matrix([action_row(t, c, n) for (t, c) in fixedc])
    D = smith_normal_form(M, domain=ZZ)
    inv = [abs(D[i, i]) for i in range(min(D.shape))]
    return dict(fixed_coordinates=len(fixedc), group_parameters=M.shape[1], invariant_factors_all_one=all(x == 1 for x in inv),
                rank=sum(1 for x in inv if x != 0))


def build(name, torus_fixed):
    s = normalise(load_txt(SOURCES[name]))
    n = len(s)
    coords = [(t, c) for t in range(n) for c in range(27) if s[t][c] != 0]
    fixedc = {}
    for t in range(n):
        fixedc[(t, next(c for c in range(9) if s[t][c]))] = F(1)
        fixedc[(t, 9 + next(c for c in range(9) if s[t][9 + c]))] = F(1)
    for (t, sl, e, val) in torus_fixed:
        assert s[t][9 * sl + e] == F(val), "torus-fixed value differs from the reference scheme"
        fixedc[(t, 9 * sl + e)] = F(val)
    free = [c for c in coords if c not in fixedc]
    return s, coords, fixedc, free, cells(s)


def systems(s, fixedc, free, cl):
    idx = {c: i for i, c in enumerate(free)}
    nf = len(free)

    def term(t, cell):
        i, j, k = cell
        vec = [0] * nf; const = 0; sv = [0] * nf; sc = 0
        for c in [(t, i), (t, 9 + j), (t, 18 + k)]:
            if c in idx:
                vec[idx[c]] += 1; sv[idx[c]] ^= 1
            else:
                v = fixedc[c]; const += lg2(v); sc ^= (1 if v < 0 else 0)
        return vec, const, sv, sc

    base_E, base_S, three = [], [], []
    shape = {}
    for cell, ts in cl.items():
        shape[(cell in TGT, len(ts))] = shape.get((cell in TGT, len(ts)), 0) + 1
        tm = [term(t, cell) for t in ts]
        if len(ts) == 1:
            assert cell in TGT
            v, c, sv, sc = tm[0]; base_E.append((v, -c)); base_S.append((sv, sc))
        elif len(ts) == 2:
            assert cell not in TGT
            (v1, c1, s1, sc1), (v2, c2, s2, sc2) = tm
            base_E.append(([a - b for a, b in zip(v1, v2)], c2 - c1)); base_S.append(([a ^ b for a, b in zip(s1, s2)], sc1 ^ sc2 ^ 1))
        else:
            assert len(ts) == 3 and cell not in TGT
            three.append(tm)
    out = []
    for choice in itertools.product(range(3), repeat=len(three)):
        E, Sg = list(base_E), list(base_S)
        for tm, o in zip(three, choice):
            p, q = [x for x in range(3) if x != o]
            (vp, cp, sp_, scp), (vq, cq, sq, scq), (vo, co, so, sco) = tm[p], tm[q], tm[o]
            E.append(([a - b for a, b in zip(vp, vq)], cq - cp)); E.append(([a - b for a, b in zip(vo, vp)], cp + 1 - co))
            Sg.append(([a ^ b for a, b in zip(sp_, sq)], scp ^ scq)); Sg.append(([a ^ b for a, b in zip(so, sp_)], sco ^ scp ^ 1))
        out.append((choice, E, Sg))
    return out, {f"{'target' if a else 'zero'}_{b}terms": c for (a, b), c in sorted(shape.items())}


def rref_Q(rows, n):
    M = [[F(x) for x in v] + [F(c)] for v, c in rows]; piv = []; r = 0
    for col in range(n):
        p = next((i for i in range(r, len(M)) if M[i][col] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]; pv = M[r][col]; M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][col] != 0:
                f = M[i][col]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(col); r += 1
    return M[:r], piv, all(any(x != 0 for x in row[:-1]) or row[-1] == 0 for row in M[r:])


def rref_2(rows, n):
    M = [v[:] + [c] for v, c in rows]; piv = []; r = 0
    for col in range(n):
        p = next((i for i in range(r, len(M)) if M[i][col]), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(len(M)):
            if i != r and M[i][col]:
                M[i] = [a ^ b for a, b in zip(M[i], M[r])]
        piv.append(col); r += 1
    return M[:r], piv, all(any(row[:-1]) or row[-1] == 0 for row in M[r:])


def solve_system(E, Sg, nf, S):
    """All solutions with free exponents in [-S, S] (S=None: only when the exponent solution is unique) and every exponent
    integral and, if S is given, in [-S, S]."""
    ME, pe, ce = rref_Q(E, nf); MS, ps, cs = rref_2(Sg, nf)
    info = dict(consistent=bool(ce and cs))
    if not info["consistent"]:
        return info, []
    fe = [c for c in range(nf) if c not in pe]; fs = [c for c in range(nf) if c not in ps]
    info.update(exponent_dim=len(fe), sign_dim=len(fs))
    sgs = []
    for bits in itertools.product((0, 1), repeat=len(fs)):
        v = [0] * nf
        for c, b in zip(fs, bits):
            v[c] = b
        for row, pc in zip(MS, ps):
            v[pc] = row[-1] ^ (sum(row[c] & v[c] for c in fs) & 1)
        sgs.append(v)
    if fe and S is None:
        return info, None
    sols = []
    for vals in (itertools.product(range(-S, S + 1), repeat=len(fe)) if fe else [()]):
        kv = [F(0)] * nf
        for c, x in zip(fe, vals):
            kv[c] = F(x)
        ok = True
        for row, pc in zip(ME, pe):
            x = row[-1] - sum(row[c] * kv[c] for c in fe); kv[pc] = x
            if x.denominator != 1 or (S is not None and abs(x) > S):
                ok = False; break
        if ok:
            sols += [([int(x) for x in kv], sv) for sv in sgs]
    return info, sols


def assemble(s, free, kvec, svec):
    out = [r[:] for r in s]
    for (t, c), k, sg in zip(free, kvec, svec):
        out[t][c] = (-1 if sg else 1) * F(2) ** k
    return out


def diag_equiv(Sc, Tg):
    """Is Tg obtained from Sc by a diagonal change of basis, product rescalings and a reordering?  (exact test on exponents
    over Q and signs over GF(2); the products are matched by their zero patterns, which must be distinct)."""
    pat = lambda r: tuple(int(x != 0) for x in r)
    tp = {pat(r): j for j, r in enumerate(Tg)}
    if len(tp) != len(Tg) or any(pat(r) not in tp for r in Sc):
        return False
    pi = [tp[pat(r)] for r in Sc]; nt = len(Sc); E = []; G = []
    for t, r in enumerate(Sc):
        q = Tg[pi[t]]
        for c in range(27):
            if r[c] == 0:
                continue
            row = action_row(t, c, nt)
            E.append((row, lg2(q[c]) - lg2(r[c]))); G.append(([x & 1 for x in row], int((r[c] < 0) != (q[c] < 0))))
    return rref_Q(E, 9 + 2 * nt)[2] and rref_2(G, 9 + 2 * nt)[2]


def main():
    t0 = time.time()
    summ = json.load(open(SUMMARY))
    tf = {"138": summ["penum_138"]["3"]["torus_fixed"]}
    for k in ("smirnov", "laneA", "c235e", "classD"):
        tf[k] = summ["penum_139"][k]["torus_fixed"]
    phase8_counts = {k: summ["penum_139"][k].get("n_solutions", summ["penum_139"][k].get("solutions")) for k in tf if k != "138"}
    refs = {n: normalise(load_json(os.path.join(LEAN_DATA, f))) for n, f in (("R", "R.json"), ("A", "A.json"), ("B", "B.json"))}
    out = {}
    for name in SOURCES:
        s, coords, fixedc, free, cl = build(name, tf[name])
        nchk = normalisation_check(s, fixedc)
        sysl, shape = systems(s, fixedc, free, cl)
        rec = dict(support=len(coords), free_coordinates=len(free), cell_shape=shape, normalisation=nchk,
                   systems=len(sysl))
        if name == "138":
            cons = []
            for choice, E, Sg in sysl:
                info, sols = solve_system(E, Sg, len(free), None)
                if not info["consistent"]:
                    continue
                entry = dict(choice=list(choice), **info)
                if sols is not None:
                    found = []
                    for kv, sv in sols:
                        sch = assemble(s, free, kv, sv)
                        found.append(dict(max_abs_exponent=max(abs(lg2(x)) for r in sch for x in r if x),
                                          exact_valid=valid_exact(sch),
                                          diagonal_equivalent_to=[n for n, T in refs.items() if diag_equiv(sch, T)]))
                    entry["solutions"] = found
                cons.append(entry)
            rec["consistent_systems"] = cons
        else:
            counts = {}
            dims = set()
            for S in (3, 4, 5, 6):
                tot = 0
                for choice, E, Sg in sysl:
                    info, sols = solve_system(E, Sg, len(free), S)
                    if info["consistent"]:
                        dims.add((info["exponent_dim"], info["sign_dim"]))
                        tot += len(sols)
                        if S == 3:
                            rec.setdefault("sample_valid", all(valid_exact(assemble(s, free, kv, sv)) for kv, sv in sols[:40]))
                counts[str(S)] = tot
            rec.update(counts_by_bound=counts, lattice_dims=sorted(dims), phase8_count_S3=phase8_counts.get(name))
        out[name] = rec
        print(name, json.dumps(rec)[:600], flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "dyadic_lattice.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
