"""g02_vs_R.py -- Phase 12 audit (council round 6): are the recorded support-138 states of G02 the scheme of R modulo 3?

Reads results/G02/records.jsonl (V = rank x 3 x 9 factor entries mod 3 in u, v, w order), the lift classes of
results/G02/lc/lift_classify.jsonl and R modulo 3 (w3/m6_estimate/ours138_mod3.txt, valid against T[3x+y, 3y+z, 3z+x]).
1. Groups the records up to the order and scaling of products (the set of rank-one tensors u (x) v (x) w mod 3).
2. For one array of each group, searches the 1,296 slot and basis permutations of audit/canon_maps.npy (each is checked to
   map R to a valid scheme) combined with the 512 diagonal sign changes (d1, d2, d3) for a map onto R modulo 3.
3. Counts the lift classes inside each group.
It also tests the permutation table itself on R: every map must keep R valid, and the canonical pattern key of every
permuted copy of R must equal R_key.json (the key used by rec_census.py and ckpt_census.py).
Writes results/G02/lc/vs_R_mod3.json.  Usage: python g02_vs_R.py"""
import itertools, json, os
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = 3


def tensor():
    T = np.zeros((9, 9, 9), dtype=np.int64)
    for x in range(3):
        for y in range(3):
            for z in range(3):
                T[3 * x + y, 3 * y + z, 3 * z + x] = 1
    return T


TT = tensor()


def valid(V):
    A = np.array(V, dtype=np.int64) % P
    return bool(((np.einsum("ti,tj,tk->ijk", A[:, 0], A[:, 1], A[:, 2]) - TT) % P == 0).all())


def sig(V):
    A = np.array(V, dtype=np.int64) % P
    Q = (np.einsum("ti,tj,tk->tijk", A[:, 0], A[:, 1], A[:, 2]) % P).reshape(len(A), -1).astype(np.uint8)
    return tuple(sorted(q.tobytes() for q in Q))


def masks(V):
    A = np.array(V).reshape(len(V), 27) % P != 0
    return tuple(sorted(int(sum(1 << c for c in range(27) if row[c])) for row in A))


def main():
    recs = [json.loads(l) for l in open(os.path.join(ROOT, "results", "G02", "records.jsonl")) if l.strip()]
    lc = [json.loads(l) for l in open(os.path.join(ROOT, "results", "G02", "lc", "lift_classify.jsonl")) if l.strip()]
    assert len(recs) == len(lc) and all(r["key"] == l["key"] for r, l in zip(recs, lc))
    rows = open(os.path.join(ROOT, "w3", "m6_estimate", "ours138_mod3.txt")).read().strip().splitlines()[1:24]
    R = np.array([[int(x) for x in l.split()] for l in rows], dtype=np.int64).reshape(23, 3, 9) % P
    assert valid(R) and all(valid(r["V"]) for r in recs)
    T = np.load(os.path.join(HERE, "canon_maps.npy"))
    PI = []
    for g in range(T.shape[0]):
        pi = np.zeros(27, dtype=np.int64)
        for s in range(3):
            for b in range(9):
                m = int(T[g, s, 1 << b]); assert m and m & (m - 1) == 0
                pi[9 * s + b] = m.bit_length() - 1
        PI.append(pi)

    def perm(V, pi):
        F = np.array(V, dtype=np.int64).reshape(len(V), 27) % P; G = np.zeros_like(F); G[:, pi] = F
        return G.reshape(len(V), 3, 9)

    def signs(V, d):
        d1, d2, d3 = np.array(d[0:3]), np.array(d[3:6]), np.array(d[6:9]); A = np.array(V, dtype=np.int64).copy()
        A[:, 0, :] = (A[:, 0, :].reshape(-1, 3, 3) * d1[None, :, None] * d2[None, None, :]).reshape(-1, 9) % P
        A[:, 1, :] = (A[:, 1, :].reshape(-1, 3, 3) * d2[None, :, None] * d3[None, None, :]).reshape(-1, 9) % P
        A[:, 2, :] = (A[:, 2, :].reshape(-1, 3, 3) * d3[None, :, None] * d1[None, None, :]).reshape(-1, 9) % P
        return A

    maps_valid = sum(valid(perm(R, pi)) for pi in PI)
    mR, sR = masks(R), sig(R)
    RK = tuple(json.load(open(os.path.join(HERE, "R_key.json")))); T0, T1, T2 = T[:, 0, :], T[:, 1, :], T[:, 2, :]

    def canon(ms):   # as in rec_census.py
        ms = np.asarray(ms, dtype=np.uint32)
        K = T0[:, ms & 511] | T1[:, (ms >> 9) & 511] | T2[:, (ms >> 18) & 511]; K.sort(axis=1)
        return tuple(int(x) for x in K[np.lexsort(K.T[::-1])[0]])

    key_ok = sum(canon(list(masks(perm(R, pi)))) == RK for pi in PI)
    sg = [sig(r["V"]) for r in recs]; cnt = Counter(sg); rep = {}
    for r, s in zip(recs, sg):
        rep.setdefault(s, r["V"])
    D = list(itertools.product((1, 2), repeat=9))
    groups = []
    for s, V in sorted(rep.items(), key=lambda kv: -cnt[kv[0]]):
        cand = [g for g, pi in enumerate(PI) if masks(perm(V, pi)) == mR]
        hits = 0; ex = None
        for g in cand:
            Vg = perm(V, PI[g])
            if not valid(Vg):
                continue
            for d in D:
                if sig(signs(Vg, d)) == sR:
                    hits += 1; ex = ex or dict(map=g, signs=list(d))
        cls = Counter((l.get("known_class") or ["new"])[0] for l, t in zip(lc, sg) if t == s)
        groups.append(dict(arrays=cnt[s], raw_pattern_equals_R=masks(V) == mR, permutations_onto_R_pattern=len(cand),
                           maps_onto_R_mod3=hits, example=ex, lift_classes=dict(cls)))
    out = dict(records=len(recs), permutation_maps=len(PI), permutation_maps_keeping_R_valid=maps_valid,
               permuted_R_with_canonical_key_of_R=key_ok, sign_changes=len(D),
               groups_up_to_order_and_scaling=len(groups), groups=groups,
               all_groups_are_images_of_R_mod3=all(g["maps_onto_R_mod3"] > 0 for g in groups))
    json.dump(out, open(os.path.join(ROOT, "results", "G02", "lc", "vs_R_mod3.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
