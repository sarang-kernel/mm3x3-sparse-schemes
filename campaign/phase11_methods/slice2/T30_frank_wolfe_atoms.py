"""T30 -- Frank-Wolfe (conditional gradient) over sparse rank-one atoms with a support cap.

Principle: minimise 0.5||T - X||^2 over X in the cone of the atom set A = {u (x) v (x) w : u, v, w ternary}, with at
most r atoms and a total support cap.  Linear minimisation oracle: maximise <G, u(x)v(x)w> / sqrt(|u||v||w|) over
ternary vectors (G = T - X the negative gradient) by alternating exact maximisation over one factor at a time (top-k
signed entries, best k) from 40 random starts, under the per-atom support cap left by the budget.  Fully corrective
step: least-squares re-fit of all atom weights; when more than r atoms are active the weakest (smallest weight times
norm) is swapped out.  After the atom set stops improving, all products are refined by LM on the union of atom
supports and landed exactly (P11/verify.py).
control: re-completion of each 139 class with 4 products removed (19 products kept, FW must supply the other 4 atoms
under the class's remaining support budget); pass = an exactly verified rank-23 scheme of support <= 139.
scored: (a) from nothing, rank <= 23, support cap 137; (b) re-completion of allowed schemes with m in {5,6,7,8}
products removed under budget 137.
Usage: python T30_frank_wolfe_atoms.py control|scored WALL_SECONDS [SEED]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2lib import *  # noqa: E402,F401,F403


def best_ternary(g, kmax):
    order = np.argsort(-np.abs(g))
    best = (-np.inf, None)
    acc = 0.0
    for k in range(1, kmax + 1):
        acc += abs(g[order[k - 1]])
        val = acc / np.sqrt(k)
        if val > best[0]:
            v = np.zeros(9)
            v[order[:k]] = np.sign(g[order[:k]])
            v[v == 0] = 0.0
            best = (val, v)
    return best


def lmo(G, cap, rng, starts=40, sweeps=12):
    """approximate argmax of <G, u v w>/sqrt(|u||v||w|) over ternary u, v, w with |u|+|v|+|w| <= cap."""
    best = (-np.inf, None)
    kmax = max(1, min(9, cap - 2))
    for s in range(starts):
        v = np.zeros(9)
        w = np.zeros(9)
        v[rng.integers(9)] = rng.choice([-1, 1])
        w[rng.integers(9)] = rng.choice([-1, 1])
        u = None
        for _ in range(sweeps):
            ku = max(1, min(kmax, cap - int((v != 0).sum()) - int((w != 0).sum())))
            _, u = best_ternary(np.einsum('ijk,j,k->i', G, v, w), ku)
            kv = max(1, min(kmax, cap - int((u != 0).sum()) - int((w != 0).sum())))
            _, v = best_ternary(np.einsum('ijk,i,k->j', G, u, w), kv)
            kw = max(1, min(kmax, cap - int((u != 0).sum()) - int((v != 0).sum())))
            val, w = best_ternary(np.einsum('ijk,i,j->k', G, u, v), kw)
        if val > best[0]:
            best = (val, (u.copy(), v.copy(), w.copy()))
    return best


def refit(atoms, Tres):
    if not atoms:
        return np.zeros(0)
    A = np.stack([np.einsum('i,j,k->ijk', u, v, w).ravel() for u, v, w in atoms], axis=1)
    c, *_ = np.linalg.lstsq(A, Tres.ravel(), rcond=None)
    return c


def build(fixed_x, fixed_r, n_new, budget, rng, deadline, rounds=None):
    """FW with swaps: n_new atoms to complete T minus the fixed products; returns (x, r) of the combined scheme."""
    base = tensor(fixed_x, fixed_r) if fixed_r else np.zeros((9, 9, 9))
    Tres = T - base
    atoms, c = [], np.zeros(0)
    used_fixed = int((np.abs(fixed_x) > 0).sum()) if fixed_r else 0
    rounds = rounds or 4 * n_new + 10
    best = (np.inf, None, None)
    for it in range(rounds):
        if time.time() > deadline:
            break
        X = sum(ci * np.einsum('i,j,k->ijk', *a) for ci, a in zip(c, atoms)) if atoms else 0.0
        G = Tres - X
        f = 0.5 * float(np.sum(G * G))
        if f < best[0]:
            best = (f, list(atoms), c.copy())
        if f < 1e-20:
            break
        used = used_fixed + sum(int((a != 0).sum()) for at in atoms for a in at)
        slots_left = max(1, n_new - len(atoms))
        cap = max(3, min(15, (budget - used) - 3 * (slots_left - 1))) if len(atoms) < n_new else 12
        val, atom = lmo(G, cap, rng)
        if atom is None:
            break
        atoms.append(atom)
        c = refit(atoms, Tres)
        if len(atoms) > n_new:
            norms = np.array([np.sqrt(np.prod([(a != 0).sum() for a in at])) for at in atoms])
            drop = int(np.argmin(np.abs(c) * norms))
            atoms.pop(drop)
            c = refit(atoms, Tres)
    f, atoms, c = best
    if atoms is None:
        return None, None, np.inf
    U = [a[0] for a in atoms]
    V = [a[1] for a in atoms]
    W = [ci * a[2] for ci, a in zip(c, atoms)]
    if fixed_r:
        Uf, Vf, Wf = split(fixed_x, fixed_r)
        U, V, W = list(Uf) + U, list(Vf) + V, list(Wf) + W
    r = len(U)
    return join(np.array(U), np.array(V), np.array(W)), r, f


def finish(x, r, rec, label, budget):
    m = np.abs(x) > 1e-12
    y, f = lm(np.where(m, x, 0.0), r, m, iters=150)
    rec.event(kind='attempt', label=label, rank=r, support=int(m.sum()), res2_fw=None, res2_lm=float('%.3e' % f))
    if f < 1e-14 and int(m.sum()) <= budget + 13:
        hill, info = land(y, r, m)
        if hill is not None:
            rec.landed(hill, info, label)
        else:
            rec.event(kind='land_fail', label=label, info=info)
    return f


def main(mode, wall, seed):
    rng = np.random.default_rng(seed)
    rec = Recorder('T30', mode)
    deadline = time.time() + wall
    best = dict(res2=np.inf)
    n = 0
    bases = [(nm,) + load_start(nm) for nm in (C139 if mode == 'control' else START_NAMES)]
    if mode == 'scored':
        sup = hks_supports()
        bases += [('hks%d' % k,) + load_hks(int(k)) for k in np.flatnonzero(sup <= 146)]
    while time.time() < deadline - 10:
        n += 1
        if mode == 'scored' and n % 4 == 1:
            x, r, f = build(None, 0, 23, 137, rng, min(deadline, time.time() + 120))
            label = 'from nothing'
            budget = 137
        else:
            nm, x0, r0 = bases[(n - 1) % len(bases)] if mode == 'control' else bases[int(rng.integers(len(bases)))]
            m_rm = 4 if mode == 'control' else int(rng.integers(5, 9))
            rm = rng.choice(r0, m_rm, replace=False)
            keep = [t for t in range(r0) if t not in rm]
            U, V, W = split(x0, r0)
            xf = join(U[keep], V[keep], W[keep])
            budget = 139 if mode == 'control' else 137
            x, r, f = build(xf, len(keep), m_rm, budget, rng, min(deadline, time.time() + 90))
            label = '%s minus %s' % (nm, sorted(int(t) for t in rm))
        if x is None:
            continue
        f2 = finish(x, r, rec, label, budget)
        if f2 < best['res2']:
            best = dict(res2=float(f2), label=label, fw_res2=float(f))
    passed = mode == 'control' and any(l['valid'] and l['support'] <= 139 and l['rank'] <= 23 for l in rec.landings)
    return rec.finish(control_passed=passed, attempts=n, best=best)


if __name__ == '__main__':
    mode, wall = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    main(mode, wall, seed)
