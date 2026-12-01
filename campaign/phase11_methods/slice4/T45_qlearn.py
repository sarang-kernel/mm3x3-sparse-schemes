"""T45_qlearn.py -- Phase 11 strict method T45: approximate Q-learning of a flip-move value function.

(Replaces the plan's 'multi-armed bandit (UCB) operator portfolio', which duplicates P5 #73, a UCB1 hyper-heuristic
over flip / best-of-8 flip / plus-kick / gauge descent.)

State: exact integer rank-23 scheme (cap 1).  Actions: all exact flip moves (s4lib.all_flip_moves).  Q(s, a) =
w . phi(s, a) with phi = s4lib.move_features.  Behaviour: epsilon-greedy (EPS) on Q.  Learning: TD(0) control,
w += alpha * (r + gamma * max_a' Q(s', a') - Q(s, a)) * phi / |phi|^2, r = support decrease + 30 per lost product.
Episodes of H steps from random allowed starts.  States with support <= 139 or rank <= 22 are checked and saved.

Usage: python T45_qlearn.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T45"
EPS, ALPHA, GAMMA, H = 0.15, 0.05, 0.9, 150


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    if mode == "control":
        pool = [("raised%d" % k, s) for k, s in enumerate(L.control_states(rng, 6, "laneA139", 150))]
    else:
        pool = L.scored_pool(150)
    ctrl_sup = sorted(L.support(s) for n, s in pool)[:6]
    rec = L.Recorder(MID, mode, exclude=excl)
    w = np.zeros(L.NFEAT)
    deadline = time.time() + wall
    episodes = steps = 0
    td_abs = []
    t_hit = None
    while time.time() < deadline:
        name, s0 = pool[rng.randrange(len(pool))]
        fs = L.FlipState(s0, 1)
        moves = L.all_flip_moves(fs)
        X = np.array([L.move_features(fs, m) for m in moves]) if moves else None
        for t in range(H):
            if not moves:
                break
            q = X @ w
            a = rng.randrange(len(moves)) if rng.random() < EPS else int(np.flatnonzero(q >= q.max() - 1e-12)[
                rng.randrange(int((q >= q.max() - 1e-12).sum()))])
            phi = X[a]
            i, j, s, p, qq, lam, yi, zj, d = moves[a]
            r0, k0 = fs.supp, fs.rank
            fs.apply_flip(i, j, s, p, qq, yi, zj)
            r = (r0 - fs.supp) + 30 * (k0 - fs.rank)
            steps += 1
            rec.note(fs.rank, fs.supp)
            if (fs.rank <= 23 and fs.supp <= 139) or fs.rank <= 22:
                rec.offer(fs.scheme())
                if t_hit is None:
                    t_hit = time.time() - rec.t0
            moves = L.all_flip_moves(fs)
            X = np.array([L.move_features(fs, m) for m in moves]) if moves else None
            nxt = float((X @ w).max()) if moves else 0.0
            delta = r + GAMMA * nxt - float(phi @ w)
            w += ALPHA * delta * phi / max(1.0, float(phi @ phi))
            td_abs.append(abs(delta))
        episodes += 1
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, episodes=episodes, steps=steps, w=[round(x, 4) for x in w],
                      time_to_139=t_hit, mean_abs_td_last=float(np.mean(td_abs[-2000:])) if td_abs else None,
                      start_supports_low=ctrl_sup,
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None, pool_size=len(pool))
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "episodes", "steps", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 45)
