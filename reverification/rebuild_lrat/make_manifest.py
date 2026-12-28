"""make_manifest.py -- manifest of the three LRAT-checked rebuild sweeps of R (28 Dec 2026).

For each sweep (m5mod3: five-product rebuilds modulo 3; m5mod5: five-product, modulo 5; m4mod5: four-product, modulo 5;
budget 137 throughout) the manifest lists every freed subset of R's 23 products and its disposition:

  kruskal       the Kruskal ranks of the freed products' factors over F_p satisfy k_U + k_V + k_W >= 2m + 2, so the
                instance is UNSAT with no solver call (Lemma A.1 of the paper);
  mirror        the subset is the image, under the involution of R's support pattern, of the representative named;
  solved        the subset is an orbit representative; the columns give the logged formula digest, proof digest and
                verdict of the compiled Lean LRAT checker.

It recomputes the Kruskal ranks and the mirror orbits independently of the campaign's code, and checks that the
representatives it derives are exactly the freed sets of the certification logs.  Standard library only.

Usage: python make_manifest.py R_FILE LOG_DIR OUT_DIR
"""
import csv
import gzip
import hashlib
import itertools
import json
import os
import sys
from fractions import Fraction as F


def load_txt(p):
    lines = [l for l in open(p).read().split("\n") if l.strip()]
    return [[F(x) for x in l.split()] for l in lines[1:1 + int(lines[0])]]


def mod_p(x, p):
    return (x.numerator % p) * pow(x.denominator % p, -1, p) % p


def rank_mod_p(vecs, p):
    rows = [list(v) for v in vecs]
    r = 0
    ncol = len(rows[0]) if rows else 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(rows)) if rows[i][c] % p), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = pow(rows[r][c], -1, p)
        rows[r] = [x * inv % p for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] % p:
                f = rows[i][c]
                rows[i] = [(a - f * b) % p for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def kruskal_rank(vecs, p):
    n = len(vecs)
    for k in range(n, 0, -1):
        if all(rank_mod_p([vecs[i] for i in c], p) == k for c in itertools.combinations(range(n), k)):
            return k
    return 0


def involution(R):
    """Product permutation of the nontrivial support-pattern automorphism of R: (A,B,C) -> (B^T, A^T, C^T), then the
    basis permutations (0,2,1), (2,1,0), (0,2,1) (as in family138_check.py)."""
    T_ = lambda X: [[X[j][i] for j in range(3)] for i in range(3)]

    def to_m(r):
        return ([[r[3 * x + y] for y in range(3)] for x in range(3)], [[r[9 + 3 * y + z] for z in range(3)] for y in range(3)],
                [[r[18 + 3 * z + x] for x in range(3)] for z in range(3)])

    def conj(X, pi, rho):
        Y = [[0] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                Y[pi[i]][rho[j]] = X[i][j]
        return Y
    p1, p2, p3 = (0, 2, 1), (2, 1, 0), (0, 2, 1)
    mask = lambda r: tuple(1 if x else 0 for x in r)
    idx = {mask(r): t for t, r in enumerate(R)}
    perm = []
    for r in R:
        A, B, C = to_m(r)
        A, B, C = T_(B), T_(A), T_(C)
        A, B, C = conj(A, p1, p2), conj(B, p2, p3), conj(C, p3, p1)
        out = [0] * 27
        for x in range(3):
            for y in range(3):
                out[3 * x + y] = A[x][y]; out[9 + 3 * x + y] = B[x][y]; out[18 + 3 * x + y] = C[x][y]
        perm.append(idx[mask(out)])
    assert sorted(perm) == list(range(23)) and all(perm[perm[t]] == t for t in range(23))
    return perm


def main():
    rf, logdir, outdir = sys.argv[1:4]
    R = load_txt(rf)
    rsha = hashlib.sha256(open(rf, "rb").read()).hexdigest()
    perm = involution(R)
    summary = dict(reference=os.path.basename(rf), reference_sha256=rsha,
                   involution_fixed=[t for t in range(23) if perm[t] == t],
                   involution_pairs=sorted({tuple(sorted((t, perm[t]))) for t in range(23) if perm[t] != t}), sweeps={})
    for mode, m, p, kfilter in (("m5mod3", 5, 3, True), ("m5mod5", 5, 5, True), ("m4mod5", 4, 5, False)):
        log = {}
        for l in open(os.path.join(logdir, mode + ".jsonl")):
            r = json.loads(l)
            log[tuple(sorted(r["freed"]))] = r
        U = [[mod_p(x, p) for x in r[:9]] for r in R]
        V = [[mod_p(x, p) for x in r[9:18]] for r in R]
        W = [[mod_p(x, p) for x in r[18:]] for r in R]
        rows, residual = [], {}
        for S in itertools.combinations(range(23), m):
            if kfilter:
                ks = (kruskal_rank([U[i] for i in S], p), kruskal_rank([V[i] for i in S], p), kruskal_rank([W[i] for i in S], p))
                if sum(ks) >= 2 * m + 2:
                    rows.append([",".join(map(str, S)), "kruskal", "", "%d+%d+%d" % ks, "", "", ""]); continue
            img = tuple(sorted(perm[i] for i in S))
            rep = min(S, img)
            residual.setdefault(rep, []).append(S)
        reps_found = set(residual)
        logged = set(log)
        ok = reps_found == logged
        for rep, members in residual.items():
            r = log.get(rep, {})
            for S in members:
                if S == rep:
                    rows.append([",".join(map(str, S)), "solved", "", "", r.get("cnf_body_sha256", ""), r.get("proof_sha256", ""),
                                 "verified" if r.get("lean_unsat_verified") and r.get("solver_rc") == 20 else "MISSING"])
                else:
                    rows.append([",".join(map(str, S)), "mirror", ",".join(map(str, rep)), "", "", "", ""])
        rows.sort()
        path = os.path.join(outdir, "manifest_%s.csv.gz" % mode)
        with gzip.open(path, "wt", newline="") as f:
            w = csv.writer(f)
            w.writerow(["freed", "disposition", "representative", "kruskal_ranks", "cnf_body_sha256", "proof_sha256", "lean_lrat_check"])
            w.writerows(rows)
        cnt = {}
        for r in rows:
            cnt[r[1]] = cnt.get(r[1], 0) + 1
        summary["sweeps"][mode] = dict(modulus=p, freed=m, budget=137, subsets=len(rows), by_disposition=cnt,
                                       representatives=len(reps_found), logged=len(logged),
                                       representatives_equal_logged_sets=ok,
                                       all_verified=all(r[6] == "verified" for r in rows if r[1] == "solved"),
                                       proof_bytes=sum(v.get("proof_bytes", 0) for v in log.values()),
                                       manifest=os.path.basename(path),
                                       manifest_sha256=hashlib.sha256(open(path, "rb").read()).hexdigest())
        print(mode, json.dumps(summary["sweeps"][mode]), flush=True)
    json.dump(summary, open(os.path.join(outdir, "manifest_summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
