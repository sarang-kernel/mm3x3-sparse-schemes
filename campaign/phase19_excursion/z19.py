"""z19.py -- Phase 19 integer-side check (PREREG_phase19.md Section 7): random excursions over Z[1/2] from R, mapped mod 3.

  python z19.py START_EXACT.txt H.bin F C24 NMAX SEED OUT.json [probe]

Trials are drawn until each count reaches MINC = 20 (trials meeting the hypotheses and checked; checked image steps; returns by an
exact reduction; returns by a flip that deletes a product), or NMAX trials; the check passes only with no failure and every count met.
At a rank-24 state with a reducible pair the trial returns by the reduction (probability 0.35) or by the deleting flip on that pair
(probability 0.35, if fewer than F flips were made), otherwise it flips.

probe: the plus move uses alpha = 1, beta = 3 (not units), written with primitive factors: t + u = (a - a') b c + a' (b - 3 b') c
+ a' b' (3 c + c').  Its image is a split of t, not an enumerated mod-3 plus move; the probe counts such steps (scope demonstration).

Each trial: up to 3 random rank-23 flips from the start, one plus move with alpha, beta in {+-1, +-2, +-1/2} (3-adic units) drawn among
those with support <= C24, then up to F flips through rank-24 schemes: at a state with a reducible pair, the exact reduction of a random
such pair (probability 0.35) or its deleting flip (multiplier -c1 c2, a 3-adic unit; probability 0.35, if fewer than F flips were made),
otherwise a random flip with multiplier in {+-1, +-2, +-1/2} among those that keep the support <= C24 or return.  Every state is checked
to be an exact scheme; a state of rank <= 22, or a returned scheme with an exact reducible pair, is a failure (saved as a lead).
For a trial whose rank-24 states are all 3-primitive and of support <= C24 (the hypotheses), every image step must be an enumerated
mod-3 move of lib19 (or the identity), every rank-23 image must be in H, and image supports must not exceed integer supports.
Also reported: the share of the plus moves of the start whose new products are not all 3-primitive, for scalars +-1 and for scalars in
{+-1, +-2, +-1/2}.
"""
import sys, json, random
from fractions import Fraction
from itertools import permutations
import lib18 as L
import lib19 as X

P = 3
UNITS = [Fraction(1), Fraction(-1), Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(-1, 2)]


def prop_q(a, b):
    """c with a == c b over Q (same zero pattern), else None"""
    c = None
    for x, y in zip(a, b):
        if (x == 0) != (y == 0):
            return None
        if y != 0:
            r = x / y
            if c is None:
                c = r
            elif r != c:
                return None
    return c


def img(s):
    ok, why, im = L.image_mod_p(s, P)
    return (im if ok else None), why


def flips_q(s):
    out = []
    n = len(s)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for k in range(3):
                c = prop_q(s[i][k], s[j][k])
                if c is None:
                    continue
                for a, b in (((k + 1) % 3, (k + 2) % 3), ((k + 2) % 3, (k + 1) % 3)):
                    out.append((i, j, k, a, b, c))
    return out


def do_flip(s, mv, L_):
    i, j, k, a, b, c = mv
    pi, pj = [list(f) for f in s[i]], [list(f) for f in s[j]]
    old_ib = list(s[i][b])
    pi[k] = list(s[j][k])
    pi[a] = [c * x + L_ * y for x, y in zip(s[i][a], s[j][a])]
    pj[b] = [x - L_ * y for x, y in zip(s[j][b], old_ib)]
    new = [s[t] for t in range(len(s)) if t not in (i, j)] + [tuple(pi), tuple(pj)]
    return [pr for pr in new if all(any(x != 0 for x in f) for f in pr)]


def plus_probe(s, i, j, roles):
    a, b, c = (s[i][roles[0]], s[i][roles[1]], s[i][roles[2]])
    a1, b1, c1 = (s[j][roles[0]], s[j][roles[1]], s[j][roles[2]])
    new3 = [([x - y for x, y in zip(a, a1)], b, c), (a1, [x - 3 * y for x, y in zip(b, b1)], c), (a1, b1, [3 * x + y for x, y in zip(c, c1)])]
    if not all(any(x != 0 for x in f) for pr in new3 for f in pr):
        return None
    prods = []
    for (x, y, z) in new3:
        pr = [None, None, None]
        pr[roles[0]], pr[roles[1]], pr[roles[2]] = list(x), list(y), list(z)
        prods.append(tuple(pr))
    return [s[t] for t in range(len(s)) if t not in (i, j)] + prods


def plus_q(s, i, j, roles, al, be):
    a, b, c = (s[i][roles[0]], s[i][roles[1]], s[i][roles[2]])
    a1, b1, c1 = (s[j][roles[0]], s[j][roles[1]], s[j][roles[2]])
    ga = 1 / (al * be)
    A2, B2, C2 = [al * x for x in a1], [be * x for x in b1], [ga * x for x in c1]
    new3 = [([x - y for x, y in zip(a, A2)], b, c), (A2, [x - y for x, y in zip(b, B2)], c), (A2, B2, [x + y for x, y in zip(c, C2)])]
    if not all(any(x != 0 for x in f) for pr in new3 for f in pr):
        return None
    prods = []
    for (x, y, z) in new3:
        pr = [None, None, None]
        pr[roles[0]], pr[roles[1]], pr[roles[2]] = list(x), list(y), list(z)
        prods.append(tuple(pr))
    return [s[t] for t in range(len(s)) if t not in (i, j)] + prods


def reductions_q(s):
    out = []
    n = len(s)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(3):
                k1, k2 = (k + 1) % 3, (k + 2) % 3
                c1, c2 = prop_q(s[i][k1], s[j][k1]), prop_q(s[i][k2], s[j][k2])
                if c1 is None or c2 is None:
                    continue
                pj = list(s[j])
                pj[k] = [y + c1 * c2 * x for x, y in zip(s[i][k], s[j][k])]
                rest = [s[t] for t in range(n) if t not in (i, j)]
                out.append(rest + ([tuple(pj)] if any(x != 0 for x in pj[k]) else []))
    return out


def canon(st):
    return L.canon(st, P)


def red_pairs_q(s):
    """(i, j, k1, k2, k, c1, c2): products i, j with f_i[k1] = c1 f_j[k1], f_i[k2] = c2 f_j[k2]; k the third slot"""
    out = []
    n = len(s)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            for k in range(3):
                k1, k2 = (k + 1) % 3, (k + 2) % 3
                c1, c2 = prop_q(s[i][k1], s[j][k1]), prop_q(s[i][k2], s[j][k2])
                if c1 is not None and c2 is not None:
                    out.append((i, j, k1, k2, k, c1, c2))
    return out


def reduce_pair(s, rp):
    i, j, k1, k2, k, c1, c2 = rp
    pj = list(s[j])
    pj[k] = [y + c1 * c2 * x for x, y in zip(s[i][k], s[j][k])]
    rest = [s[t] for t in range(len(s)) if t not in (i, j)]
    return rest + ([tuple(pj)] if any(x != 0 for x in pj[k]) else [])


def deleting_flip(s, rp):
    """the flip on slot k1 of the pair whose multiplier zeroes product i's slot k2: product i is deleted, j becomes the merge"""
    i, j, k1, k2, k, c1, c2 = rp
    return do_flip(s, (i, j, k1, k2, k, c1), -c1 * c2)


MINC = 20


def excluded_share(S0, scalars):
    tot = excl = 0
    for i in range(23):
        for j in range(23):
            if i == j:
                continue
            for roles in permutations(range(3)):
                for al in scalars:
                    for be in scalars:
                        x = plus_q(S0, i, j, roles, al, be)
                        if x is None:
                            continue
                        tot += 1
                        im, why = img(x)
                        if im is None:
                            excl += 1
    return tot, excl


def main():
    start_f, hf, F, C24, NMAX, seed, outf = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    probe = len(sys.argv) > 8 and sys.argv[8] == 'probe'
    S0 = L.read_txt(start_f)
    assert L.is_scheme_exact(S0) and len(S0) == 23
    b = open(hf, 'rb').read()
    H = set(b[i:i + 621] for i in range(0, len(b), 621))
    rng = random.Random(seed)
    st = dict(probe=probe, f=F, c24=C24, nmax=NMAX, seed=seed, minc=MINC, trials=0, excluded_trials=0, overcap_trials=0, checked_trials=0,
              checked_steps=0, returned_by_reduction=0, returned_by_flip=0, no_return=0, failures=[])
    if not probe:
        st['plus_pm1'] = excluded_share(S0, [Fraction(1), Fraction(-1)])
        st['plus_units6'] = excluded_share(S0, UNITS)

    def done():
        if probe:
            return st['checked_trials'] >= MINC
        return min(st['checked_trials'], st['checked_steps'], st['returned_by_reduction'], st['returned_by_flip']) >= MINC

    trial = 0
    while trial < NMAX and not done():
        trial += 1
        s = S0
        for _ in range(rng.randrange(4)):
            t = do_flip(s, rng.choice(flips_q(s)), rng.choice(UNITS))
            if len(t) == 23 and L.support(t) <= 160:
                s = t
        assert L.is_scheme_exact(s)
        im0, _ = img(s)
        if im0 is None or canon(im0) not in H:
            st['failures'].append(dict(trial=trial, why='rank-23 image not in H'))
            continue
        x = None
        for _ in range(5000):                        # a plus move within the cap, if one is found
            i, j = rng.sample(range(23), 2)
            roles = rng.choice(list(permutations(range(3))))
            x = plus_probe(s, i, j, roles) if probe else plus_q(s, i, j, roles, rng.choice(UNITS), rng.choice(UNITS))
            if x is not None and L.support(x) <= C24:
                break
        if x is None or L.support(x) > C24:
            st['overcap_trials'] += 1
            continue
        path, kinds = [s, x], ['plus']
        ok_hyp, nflips = True, 0
        while True:
            cur = path[-1]
            if len(cur) == 24:
                imc, why = img(cur)
                if imc is None:
                    ok_hyp = False
                    break
            if len(cur) < 24:
                break
            rps = red_pairs_q(cur)
            u = rng.random()
            if rps and u < 0.35:
                path.append(reduce_pair(cur, rng.choice(rps)))
                kinds.append('reduction')
                continue
            if rps and u < 0.7 and nflips < F:
                path.append(deleting_flip(cur, rng.choice(rps)))
                kinds.append('deleting flip')
                nflips += 1
                continue
            if nflips >= F:
                break
            cand = []
            for mv in flips_q(cur):
                for u_ in UNITS:
                    y = do_flip(cur, mv, u_)
                    if len(y) < 24 or L.support(y) <= C24:
                        cand.append(y)
            if not cand:
                break
            y = rng.choice(cand)
            path.append(y)
            kinds.append('flip' if len(y) == 24 else 'deleting flip')
            nflips += 1                              # the returning flip counts towards F, as in exc19.c
        if not ok_hyp:
            st['excluded_trials'] += 1
            continue
        st['trials'] = trial
        for q in path:
            assert L.is_scheme_exact(q)
        if any(len(q) <= 22 for q in path):          # an exact scheme of rank <= 22 would be a lead: saved and reported as a failure
            q22 = next(q for q in path if len(q) <= 22)
            with open(f'{outf}.RANK22_trial{trial}.txt', 'w') as f:
                f.write(f"{len(q22)}\n" + "\n".join(" ".join(str(x) for x in list(u) + list(v) + list(w)) for (u, v, w) in q22) + "\n")
            st['failures'].append(dict(trial=trial, why='RANK22', kinds=kinds))
            continue
        st['checked_trials'] += 1
        ims, bad = [], None
        for q in path:
            im, why = img(q)
            if im is None:
                bad = f'non-primitive {len(q)}-state ({why})'
                break
            if L.support_m(im) > L.support(q):
                bad = 'image support above integer support'
                break
            ims.append(im)
        if bad is None:
            for a_, b_ in zip(ims, ims[1:]):
                st['checked_steps'] += 1
                ca, cb = canon(a_), canon(b_)
                if ca == cb:
                    continue
                if len(a_) == 23 and len(b_) == 24:
                    nb = {canon(y) for y in X.plus_moves(a_, P)}
                elif len(a_) == 24:
                    nb = {canon(y) for y in X.raw_flips(a_, P)} | {canon(y) for y in X.reductions(a_, P)}
                else:
                    nb = {canon(y) for y in X.raw_flips(a_, P)}
                if cb not in nb:
                    bad = f'image step {len(a_)}->{len(b_)} not an enumerated move'
                    break
        if bad is None and len(ims[-1]) == 23 and len(path) > 2:
            st['returned_by_reduction' if kinds[-1] == 'reduction' else 'returned_by_flip'] += 1
            if canon(ims[-1]) not in H:
                bad = 'returned image not in H'
            elif red_pairs_q(path[-1]):
                bad = 'returned scheme admits an exact reduction (lead)'
        elif bad is None:
            st['no_return'] += 1
        if bad:
            st['failures'].append(dict(trial=trial, why=bad, kinds=kinds))
    st['trials'] = trial
    st['split_steps'] = sum(1 for f in st['failures'] if f.get('why') == 'image step 23->24 not an enumerated move')
    if probe:
        st['ok'] = done() and st['split_steps'] == st['checked_trials'] == len(st['failures'])
    else:
        st['ok'] = done() and not st['failures']
    json.dump(st, open(outf, 'w'), indent=1)
    print(json.dumps({k: v for k, v in st.items() if k != 'failures'}), len(st['failures']))


if __name__ == '__main__':
    main()
