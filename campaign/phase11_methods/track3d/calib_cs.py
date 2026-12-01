"""calib_cs.py -- reference difficulty of the stronger flip-control pool (t3lib.cs_pool): plain Metropolis walks
(T = 0.3, cap 1, 15,000 steps per walk) cycling through the 30 pool schemes until a rank-23 state of support <= 139
appears; not a method, only a yardstick for the control times.  Usage: python calib_cs.py CAL control OUT WALL SEED"""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3
L = t3.L
cid, mode, out, wall, seed = t3.argv()
rng = random.Random(seed)
rec = t3.Rec(cid, mode, exclude=t3.excl139())
pool = t3.cs_pool()
deadline = time.time() + wall
walks = 0; t_hit = None; ends = []
while time.time() < deadline and rec.best[1] > 139:
    name, s = pool[walks % len(pool)]
    fs = L.FlipState(s, 1)
    b = L.metropolis_walk(fs, rng, 15000, T=0.3, deadline=deadline,
                          record=lambda f: rec.offer(f.scheme()) if f.supp <= 139 else None)
    rec.note(23, b[0]); ends.append((name, b[0])); walks += 1
    if rec.best[1] <= 139 and t_hit is None:
        t_hit = time.time() - rec.t0
t3.finish(rec, out, mode=mode, seed=seed, config=cid, walks=walks, ends=ends, time_to_hit=t_hit,
          control_passed=rec.best[1] <= 139)
