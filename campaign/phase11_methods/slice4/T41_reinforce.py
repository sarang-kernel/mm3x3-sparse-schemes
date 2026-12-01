"""T41_reinforce.py -- Phase 11 strict method T41: REINFORCE policy gradient for flip selection.

State: an exact integer rank-23 scheme (flip graph over Z, coefficient cap 1).  Action: one of the exact flip moves of
the state (all of them enumerated, s4lib.all_flip_moves; merges are applied automatically).  Policy: softmax of a
linear score theta . phi(s, a) over the moves (phi = s4lib.move_features: support change, vanishing/merge, new
weight, new shared factors, ...).  Episodes of H steps from a random allowed start; reward per step = support
decrease (+30 per lost product).  Update (REINFORCE with a per-time-step moving-average baseline):
theta += alpha * (G_t - b_t) * (phi(a_t) - E_pi[phi]).  Every state of rank <= 23 with support <= 139 (or rank <= 22)
is checked exactly and saved under cand/.

Usage: python T41_reinforce.py control|scored OUT.json [wall_seconds] [seed]
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T41"


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    st = L.starts()
    excl = [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")]
    if mode == "control":
        pool = [("raised%d" % k, s) for k, s in enumerate(L.control_states(rng, 6, "laneA139", 165))]
    else:
        pool = L.scored_pool(150)
    rec = L.Recorder(MID, mode, exclude=excl)
    theta = np.zeros(L.NFEAT)
    alpha, gamma, H = 0.03, 0.97, 150
    base = np.zeros(H)
    deadline = time.time() + wall
    episodes = steps = 0
    ep_best = []
    t_hit = None
    while time.time() < deadline:
        name, s0 = pool[rng.randrange(len(pool))]
        fs = L.FlipState(s0, 1)
        traj = []
        emin = fs.supp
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
            if fs.rank <= 23 and fs.supp < emin:
                emin = fs.supp
            if (fs.rank <= 23 and fs.supp <= 139) or fs.rank <= 22:
                if rec.offer(fs.scheme()) and t_hit is None:
                    t_hit = time.time() - rec.t0
                if mode == "control" and t_hit is None:
                    t_hit = time.time() - rec.t0
        G = 0.0
        for t in range(len(traj) - 1, -1, -1):
            X, a, pr, rw = traj[t]
            G = rw + gamma * G
            base[t] = 0.9 * base[t] + 0.1 * G
            theta += alpha * (G - base[t]) * (X[a] - pr @ X) / max(1.0, abs(G - base[t]))
        episodes += 1
        ep_best.append(emin)
        if mode == "control" and rec.best[1] <= 139:
            break
    res = rec.summary(mode=mode, seed=seed, episodes=episodes, steps=steps, theta=[round(x, 4) for x in theta],
                      time_to_139=t_hit, mean_episode_min=float(np.mean(ep_best)) if ep_best else None,
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None, pool_size=len(pool))
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "best_new_support", "n_candidates",
                                          "episodes", "steps", "cpu_seconds", "control_passed")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 41)
