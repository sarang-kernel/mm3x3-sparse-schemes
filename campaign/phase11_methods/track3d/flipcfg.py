"""flipcfg.py -- sub-method configurations of the flip-based slice-4 parents T41, T42, T43, T45, T48, T49.

Each configuration re-implements its parent's loop (P11/slice4/T4x_*.py) with the parameters listed in CONFIGS; the exact
engine is slice-4's s4lib (integer flip graph with cap, reductions, plus transitions, SAT re-completion).  Control mode
(all configurations): the stronger control of t3lib.cs_pool() -- 30 integer-collection schemes of support 150..160 drawn
with seed 777 -- and the method must reach a rank-23 state of support <= 139 within the control budget (stops at the
first hit).  Scored mode: the configuration's own allowed start pool; every state with support <= 139 or rank <= 22 is
checked exactly and written to track3d/cand (no cap).

Usage: python flipcfg.py CONFIG_ID control|scored OUT.json WALL_S SEED
"""
import itertools
import math
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3  # noqa: E402

L = t3.L

CONFIGS = {
    # REINFORCE (parent T41: per-step reward, H 150, alpha 0.03, cap 1, starts 139 classes + collection <= 150)
    "T41.c1": dict(parent="T41", H=300, alpha=0.05, gamma=1.0, cap=1, reward="terminal", theta0=0.0,
                   pool=("hks", 151, 170)),
    "T41.c2": dict(parent="T41", H=200, alpha=0.03, gamma=0.97, cap=2, reward="step", theta0=-2.0,
                   pool=("other+hks", 140, 150)),
    # GA (parent T42: MU 14, LAM 6, SLACK 2, one transplant, MUT 300 at T 0.3, pool 139s + Laderman + collection <= 145)
    "T42.c1": dict(parent="T42", MU=20, LAM=8, SLACK=0, NTRANS=2, MUT=1000, TMUT=0.5, PPLUS=0.003, cap=1,
                   pool=("hks", 146, 160)),
    # memetic (parent T43: N 10, LS 3000 T 0.5 p_plus 0.002, pool 139s + Laderman + collection <= 150)
    "T43.c1": dict(parent="T43", N=12, LINEAGES=3, LS=5000, TLS=0.3, PPLUS=0.005, BLOCK=4, SPAWN=3000, cap=1,
                   pool=("hks", 151, 160)),
    # Q-learning (parent T45: eps 0.15, alpha 0.05, gamma 0.9, H 150, pool 139s + collection <= 150)
    "T45.c1": dict(parent="T45", EPS0=0.3, EPS1=0.05, ALPHA=0.02, GAMMA=0.97, H=400, cap=1, pool=("hks", 151, 175)),
    # ES (parent T48: (3, 8), 2 evals x 12000 steps, cap {1, 2}, pool collection <= 160)
    "T48.c1": dict(parent="T48", MU=4, LAMBDA=12, EVALS=3, NSTEP=20000, CAPMAX=3, pool=("hks", 161, 186)),
    # CLONALG (parent T49: N 12, NSEL 5, BETA 0.5, MMAX 60, RHO 1, D 2, accept <= +1, plus 0.03, cap 1,
    # pool 139s + Laderman + collection <= 155)
    "T49.c1": dict(parent="T49", N=20, NSEL=8, BETA=0.6, MMAX=150, RHO=0.5, D=4, ACC=2, PPLUS=0.08, cap=1,
                   pool=("hks", 151, 170)),
    "T49.c2": dict(parent="T49", N=12, NSEL=5, BETA=0.5, MMAX=60, RHO=1.0, D=2, ACC=1, PPLUS=0.03, cap=2,
                   pool=("other", 0, 0)),
}


def make_pool(cfg, mode):
    if mode == "control":
        return t3.cs_pool()
    kind, lo, hi = cfg["pool"]
    out = []
    if "other" in kind:
        out += t3.other_starts()
    if "hks" in kind:
        a, sup = t3.hks_all()
        out += [("hks%d_s%d" % (n, sup[n]), L.from_row(a[n])) for n in t3.hks_range_idx(lo, hi)]
    return out


def hit(rec, fs):
    if (fs.rank <= 23 and fs.supp <= 139) or fs.rank <= 22:
        rec.offer(fs.scheme())
        return True
    return False


# --------------------------------------------------------------------------------------------------- T41 REINFORCE
def run_t41(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    pool = make_pool(cfg, mode)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    theta = np.zeros(L.NFEAT)
    theta[0] = cfg["theta0"]
    H, alpha, gamma, cap = cfg["H"], cfg["alpha"], cfg["gamma"], cfg["cap"]
    base = np.zeros(H)
    bterm = 0.0
    deadline = time.time() + wall
    episodes = steps = 0
    t_hit = None
    ep_min = []
    while time.time() < deadline:
        name, s0 = pool[rng.randrange(len(pool))]
        fs = L.FlipState(s0, cap)
        sup0, rk0 = fs.supp, fs.rank
        traj = []
        emin = (fs.rank, fs.supp)
        for t in range(H):
            moves = L.all_flip_moves(fs)
            if not moves:
                break
            X = np.array([L.move_features(fs, m) for m in moves])
            z = X @ theta
            z -= z.max()
            pr = np.exp(z)
            pr /= pr.sum()
            a = int(nrng.choice(len(moves), p=pr))
            i, j, s, p, q, lam, yi, zj, d = moves[a]
            r0, k0 = fs.supp, fs.rank
            fs.apply_flip(i, j, s, p, q, yi, zj)
            traj.append((X, a, pr, (r0 - fs.supp) + 30 * (k0 - fs.rank)))
            steps += 1
            rec.note(fs.rank, fs.supp)
            if fs.rank <= 23:
                emin = min(emin, (fs.rank, fs.supp))
            if hit(rec, fs) and t_hit is None:
                t_hit = time.time() - rec.t0
            if (steps & 63) == 0 and time.time() > deadline:
                break
        if cfg["reward"] == "terminal":
            G = (sup0 - emin[1]) + 30 * (rk0 - emin[0])
            adv = G - bterm
            bterm = 0.9 * bterm + 0.1 * G
            if traj:
                g = sum(X[a] - pr @ X for X, a, pr, rw in traj) / len(traj)
                theta += alpha * adv * g / max(1.0, abs(adv))
        else:
            G = 0.0
            for t in range(len(traj) - 1, -1, -1):
                X, a, pr, rw = traj[t]
                G = rw + gamma * G
                base[t] = 0.9 * base[t] + 0.1 * G
                theta += alpha * (G - base[t]) * (X[a] - pr @ X) / max(1.0, abs(G - base[t]))
        episodes += 1
        ep_min.append(emin[1])
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, episodes=episodes, steps=steps,
                     theta=[round(x, 4) for x in theta], time_to_hit=t_hit, pool_size=len(pool),
                     mean_episode_min=float(np.mean(ep_min)) if ep_min else None,
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


# -------------------------------------------------------------------------------------------------------- T42 GA
def run_t42(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    MU, LAM, SLACK, NTRANS, MUT = cfg["MU"], cfg["LAM"], cfg["SLACK"], cfg["NTRANS"], cfg["MUT"]
    cap = cfg["cap"]
    pool = [s for n, s in make_pool(cfg, mode)]
    pop = rng.sample(pool, min(MU, len(pool)))
    fit = lambda s: (len(s), L.support(s))
    stats = {}

    def mutate(s):
        fs = L.FlipState(s, cap)
        b = L.metropolis_walk(fs, rng, MUT, T=cfg["TMUT"], p_plus=cfg["PPLUS"],
                              record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22) else None)
        return fs.scheme() if fs.rank <= 23 else (b[1] if b[1] is not None else s)

    def crossover(A, B):
        keyA = set(L.canon([p]) for p in A)
        cand = [p for p in B if L.canon([p]) not in keyA]
        if len(cand) < NTRANS:
            return None
        bs = rng.sample(cand, NTRANS)
        kbs = [[L.nk(f) for f in b] for b in bs]
        near = [t for t, p in enumerate(A) if any(L.nk(p[s]) == kb[s] for kb in kbs for s in range(3))]
        rem = set()
        rng.shuffle(near)
        for t in near[:NTRANS]:
            rem.add(t)
        while len(rem) < NTRANS + 3:
            rem.add(rng.randrange(len(A)))
        kept = [p for t, p in enumerate(A) if t not in rem] + bs
        st, sch = L.sat_rebuild(kept, 3, budget=L.support(A) + SLACK, conf_budget=60000)
        stats[st] = stats.get(st, 0) + 1
        if st == "sat" and L.valid(sch):
            return [p for p in sch if any(p[0]) and any(p[1]) and any(p[2])]
        return None

    deadline = time.time() + wall
    gens = 0
    t_hit = None
    while time.time() < deadline:
        kids = []
        for _ in range(LAM):
            if time.time() > deadline:
                break
            A = min(rng.sample(pop, 3), key=fit)
            B = min(rng.sample(pop, 3), key=fit)
            c = crossover(A, B) if A is not B else None
            c = mutate(c if c is not None else A)
            rec.offer(c)
            kids.append(c)
        seen = set()
        allp = []
        for s in sorted(pop + kids, key=lambda s: (fit(s), rng.random())):
            k = L.canon(s)
            if k not in seen:
                seen.add(k)
                allp.append(s)
        pop = allp[:MU]
        gens += 1
        for s in pop:
            rec.note(len(s), L.support(s))
        if rec.best[1] <= 139 and t_hit is None:
            t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, generations=gens, repair_stats=stats,
                     time_to_hit=t_hit, final_supports=sorted(L.support(s) for s in pop),
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


# --------------------------------------------------------------------------------------------------- T43 memetic
def ptens(p):
    return np.einsum("i,j,k->ijk", np.array(p[0]), np.array(p[1]), np.array(p[2]))


def run_t43(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    cap, BLOCK = cfg["cap"], cfg["BLOCK"]
    pool = [s for n, s in make_pool(cfg, mode)]
    rec_cb = lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22) else None

    def walk(s, steps, T, pp):
        fs = L.FlipState(s, cap)
        b = L.metropolis_walk(fs, rng, steps, T=T, p_plus=pp, record=rec_cb)
        return b[1] if b[1] is not None else s

    # lineage population: LINEAGES seeds, each spawning N / LINEAGES members by independent walks with plus moves
    pop = []
    seeds = rng.sample(pool, cfg["LINEAGES"])
    per = cfg["N"] // cfg["LINEAGES"]
    for s0 in seeds:
        for _ in range(per):
            pop.append(walk(s0, cfg["SPAWN"], 0.7, 0.01))
    init_sup = sorted(L.support(s) for s in pop)
    stats = {}

    def block_exchange(A, B):
        ka = {L.canon([p]): p for p in A}
        kb = {L.canon([p]): p for p in B}
        DA = [p for k, p in ka.items() if k not in kb]
        DB = [p for k, p in kb.items() if k not in ka]
        if not DA or not DB or len(DA) > 14 or len(DB) > 14:
            stats["no_overlap"] = stats.get("no_overlap", 0) + 1
            return None
        TA = [ptens(p) for p in DA]
        TB = [ptens(p) for p in DB]
        sums = {}
        for r in range(1, min(BLOCK, len(DB)) + 1):
            for Y in itertools.combinations(range(len(DB)), r):
                sums.setdefault(sum(TB[y] for y in Y).tobytes(), []).append(Y)
        best = None
        for r in range(1, min(BLOCK, len(DA)) + 1):
            for X in itertools.combinations(range(len(DA)), r):
                for Y in sums.get(sum(TA[x] for x in X).tobytes(), ()):
                    if len(X) == len(DA) and len(Y) == len(DB):
                        continue
                    d = sum(L.support([DB[y]]) for y in Y) - sum(L.support([DA[x]]) for x in X) + \
                        23 * (len(Y) - len(X))
                    if best is None or d < best[0] or (d == best[0] and rng.random() < 0.5):
                        best = (d, X, Y)
        if best is None:
            stats["no_block"] = stats.get("no_block", 0) + 1
            return None
        stats["exchange"] = stats.get("exchange", 0) + 1
        rmk = set(L.canon([DA[x]]) for x in best[1])
        child = [p for p in A if L.canon([p]) not in rmk] + [DB[y] for y in best[2]]
        return child if L.valid(child) else None

    deadline = time.time() + wall
    gens = 0
    t_hit = None
    fit = lambda s: (len(s), L.support(s))
    while time.time() < deadline:
        A, B = rng.sample(pop, 2)
        c = block_exchange(A, B) or A
        c = walk(c, cfg["LS"], cfg["TLS"], cfg["PPLUS"])
        rec.offer(c)
        worst = max(range(len(pop)), key=lambda t: fit(pop[t]))
        keys = set(L.canon(s) for s in pop)
        if fit(c) <= fit(pop[worst]) and L.canon(c) not in keys:
            pop[worst] = c
        gens += 1
        for s in pop:
            rec.note(len(s), L.support(s))
        if rec.best[1] <= 139 and t_hit is None:
            t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, children=gens, crossover_stats=stats,
                     time_to_hit=t_hit, initial_supports=init_sup, final_supports=sorted(L.support(s) for s in pop),
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


# ------------------------------------------------------------------------------------------------ T45 Q-learning
def run_t45(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    pool = make_pool(cfg, mode)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    w = np.zeros(L.NFEAT)
    H, cap = cfg["H"], cfg["cap"]
    t_start = time.time()
    deadline = t_start + wall
    episodes = steps = 0
    td_abs = []
    t_hit = None
    while time.time() < deadline:
        eps = cfg["EPS0"] + (cfg["EPS1"] - cfg["EPS0"]) * min(1.0, (time.time() - t_start) / wall)
        name, s0 = pool[rng.randrange(len(pool))]
        fs = L.FlipState(s0, cap)
        moves = L.all_flip_moves(fs)
        X = np.array([L.move_features(fs, m) for m in moves]) if moves else None
        for t in range(H):
            if not moves:
                break
            q = X @ w
            if rng.random() < eps:
                a = rng.randrange(len(moves))
            else:
                top = np.flatnonzero(q >= q.max() - 1e-12)
                a = int(top[rng.randrange(len(top))])
            phi = X[a]
            i, j, s, p, qq, lam, yi, zj, d = moves[a]
            r0, k0 = fs.supp, fs.rank
            fs.apply_flip(i, j, s, p, qq, yi, zj)
            r = (r0 - fs.supp) + 30 * (k0 - fs.rank)
            steps += 1
            rec.note(fs.rank, fs.supp)
            if hit(rec, fs) and t_hit is None:
                t_hit = time.time() - rec.t0
            moves = L.all_flip_moves(fs)
            X = np.array([L.move_features(fs, m) for m in moves]) if moves else None
            nxt = float((X @ w).max()) if moves else 0.0
            delta = r + cfg["GAMMA"] * nxt - float(phi @ w)
            w += cfg["ALPHA"] * delta * phi / max(1.0, float(phi @ phi))
            td_abs.append(abs(delta))
            if (steps & 63) == 0 and time.time() > deadline:
                break
        episodes += 1
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, episodes=episodes, steps=steps,
                     w=[round(x, 4) for x in w], time_to_hit=t_hit, pool_size=len(pool),
                     mean_abs_td_last=float(np.mean(td_abs[-2000:])) if td_abs else None,
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


# -------------------------------------------------------------------------------------------------------- T48 ES
def run_t48(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    starts = [s for n, s in make_pool(cfg, mode)]
    MU, LAMBDA, EVALS, NSTEP, CAPMAX = cfg["MU"], cfg["LAMBDA"], cfg["EVALS"], cfg["NSTEP"], cfg["CAPMAX"]

    def decode(x):
        th = 10 ** max(-1.5, min(0.5, x[0]))
        tl = 10 ** max(-2.0, min(0.5, x[1]))
        pp = 1.0 / (1.0 + math.exp(-max(-20, min(20, x[2]))))
        cap = int(min(CAPMAX, max(1, round(x[3]))))
        seg = int(round(10 ** max(0.0, min(1.5, x[4]))))
        return dict(T_hi=th, T_lo=min(tl, th), p_plus=min(0.05, pp), cap=cap, segments=max(1, seg))

    def evaluate(c, deadline):
        vals = []
        for _ in range(EVALS):
            fs = L.FlipState(rng.choice(starts), c["cap"])
            best = fs.supp
            per = NSTEP // c["segments"]
            for sg in range(c["segments"]):
                for k in range(4):
                    T = c["T_hi"] * (c["T_lo"] / c["T_hi"]) ** (k / 3)
                    b = L.metropolis_walk(fs, rng, per // 4, T=T, p_plus=c["p_plus"], deadline=deadline,
                                          record=lambda f: rec.offer(f.scheme()) if (f.supp <= 139 or f.rank <= 22)
                                          else None)
                    if b[1] is not None:
                        best = min(best, b[0])
            if fs.rank <= 23:
                best = min(best, fs.supp)
            rec.note(23, best)
            vals.append(best)
        return sum(vals) / len(vals)

    tau = 1.0 / math.sqrt(5)
    parents = [([rng.uniform(-0.7, 0.5), rng.uniform(-1.5, -0.3), rng.uniform(-7, -3), rng.uniform(0.6, CAPMAX + 0.4),
                 rng.uniform(0, 1)], 0.5, None) for _ in range(MU)]
    deadline = time.time() + wall
    gens = 0
    history = []
    t_hit = None
    while time.time() < deadline:
        kids = []
        for _ in range(LAMBDA):
            if time.time() > deadline:
                break
            x, sig, _ = rng.choice(parents)
            sig2 = sig * math.exp(tau * rng.gauss(0, 1))
            y = [xi + sig2 * rng.gauss(0, 1) for xi in x]
            kids.append((y, sig2, evaluate(decode(y), deadline)))
            if rec.best[1] <= 139 and t_hit is None:
                t_hit = time.time() - rec.t0
            if mode == "control" and rec.best[1] <= 139:
                break
        if mode == "control" and rec.best[1] <= 139:
            break
        if len(kids) < MU:
            break
        kids.sort(key=lambda k: k[2])
        parents = kids[:MU]
        gens += 1
        history.append(dict(gen=gens, best_fitness=parents[0][2], cfg=decode(parents[0][0])))
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, generations=gens, history=history[-10:],
                     best_cfg=decode(parents[0][0]), time_to_hit=t_hit, n_starts=len(starts),
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


# --------------------------------------------------------------------------------------------------- T49 CLONALG
def run_t49(cid, cfg, mode, out, wall, seed):
    rng = random.Random(seed)
    rec = t3.Rec(cid, mode, exclude=t3.excl139())
    N, NSEL, BETA, MMAX, RHO, D, ACC, PPLUS, cap = (cfg[k] for k in ("N", "NSEL", "BETA", "MMAX", "RHO", "D", "ACC",
                                                                    "PPLUS", "cap"))
    pool = [s for n, s in make_pool(cfg, mode)]
    if len(pool) >= N:
        rep = rng.sample(pool, N)
        fresh = lambda: rng.choice(pool)
    else:
        def fresh():
            fs = L.FlipState(rng.choice(pool), cap)
            L.metropolis_walk(fs, rng, 2000, T=1.0)
            return fs.scheme() if fs.rank <= 23 else rng.choice(pool)
        rep = list(pool) + [fresh() for _ in range(N - len(pool))]

    def hypermutate(s, m):
        fs = L.FlipState(s, cap)
        best = (fs.rank, fs.supp, fs.scheme())
        for _ in range(m * 4):
            if rng.random() < PPLUS and fs.rank < 24:
                mv = fs.random_plus(rng)
                if mv is not None:
                    fs.apply_plus(mv)
                continue
            mv = fs.random_flip(rng)
            if mv is None:
                continue
            i, j, sl, p, q, yi, zj = mv
            if fs.flip_delta(i, j, p, q, yi, zj) > ACC:
                continue
            fs.apply_flip(i, j, sl, p, q, yi, zj)
            if fs.rank <= 23:
                rec.note(fs.rank, fs.supp)
                hit(rec, fs)
                if (fs.rank, fs.supp) < best[:2]:
                    best = (fs.rank, fs.supp, fs.scheme())
            m -= 1
            if m <= 0:
                break
        return fs.scheme() if fs.rank <= 23 else best[2]

    fit = lambda s: (len(s), L.support(s))
    deadline = time.time() + wall
    gens = edits = 0
    trace = []
    t_hit = None
    while time.time() < deadline:
        rep.sort(key=fit)
        b0 = L.support(rep[0])
        clones = []
        for r, s in enumerate(rep[:NSEL]):
            nc = max(1, int(round(BETA * N / (r + 1))))
            dd = (L.support(s) - b0) / 10.0
            m = 1 + int(round(MMAX * (1 - math.exp(-RHO * dd)))) + (r == 0) * rng.randrange(3)
            for _ in range(nc):
                clones.append(hypermutate(s, m + rng.randrange(4)))
                if time.time() > deadline:
                    break
        seen = set()
        new = []
        for s in sorted(rep + clones, key=lambda s: (fit(s), rng.random())):
            k = L.canon(s)
            if k not in seen:
                seen.add(k)
                new.append(s)
        rep = new[:N]
        while len(rep) < N:
            rep.append(fresh())
        for k in range(D):
            rep[-1 - k] = fresh()
            edits += 1
        gens += 1
        trace.append(L.support(sorted(rep, key=fit)[0]))
        if rec.best[1] <= 139 and t_hit is None:
            t_hit = time.time() - rec.t0
        if mode == "control" and rec.best[1] <= 139:
            break
    return t3.finish(rec, out, mode=mode, seed=seed, config=cid, generations=gens, receptor_edits=edits,
                     best_trace=trace[-20:], time_to_hit=t_hit, final_supports=sorted(L.support(s) for s in rep),
                     control_passed=(rec.best[1] <= 139) if mode == "control" else None)


RUN = dict(T41=run_t41, T42=run_t42, T43=run_t43, T45=run_t45, T48=run_t48, T49=run_t49)

if __name__ == "__main__":
    cid, mode, out, wall, seed = t3.argv()
    cfg = CONFIGS[cid]
    RUN[cfg["parent"]](cid, cfg, mode, out, wall, seed)
