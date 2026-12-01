"""T47_pattern_dpll.py -- Phase 11 strict method T47: pattern DPLL with propagation and no-good learning.

Universe: the support U of an allowed denser scheme (integer-collection schemes of support 140-160, Laderman).  One
boolean per position of U (1 = kept in the sub-pattern).  A term is a triple (u_t[i], v_t[j], w_t[k]) of kept
positions of one product; for +-1 values the parity law requires an odd number of terms on target cells and an even
number on zero cells.  DPLL: depth-first search over the bits (static random order, value 0 first), unit propagation
on every cell (no open term left: parity must hold; exactly one open term: it is forced true, i.e. all its bits 1,
or forced false when one bit is left), support budget (#kept <= B), and no-good learning (each parity conflict
stores the assignment of the conflicting cell's bits as a clause, propagated as a unit clause later; every complete
admissible leaf that the sign oracle refutes is stored).  Complete admissible leaves without wasted entries are
decided exactly by s4lib.sign_oracle; SAT answers are verified schemes.  Chronological backtracking.

Usage: python T47_pattern_dpll.py control|scored OUT.json [wall_seconds] [seed] [wide]
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

MID = "T47"


class DPLL:
    def __init__(self, Ppat, budget, rng):
        self.shape = Ppat.shape
        self.pos = [(t, e) for t in range(Ppat.shape[0]) for e in range(27) if Ppat[t, e]]
        n = self.n = len(self.pos)
        vid = {p: v for v, p in enumerate(self.pos)}
        self.budget = budget
        self.terms = []
        self.cell_of = []
        cells = {}
        for t in range(Ppat.shape[0]):
            U = [e for e in range(9) if Ppat[t, e]]
            V = [e for e in range(9) if Ppat[t, 9 + e]]
            W = [e for e in range(9) if Ppat[t, 18 + e]]
            for i in U:
                for j in V:
                    for k in W:
                        tid = len(self.terms)
                        self.terms.append((vid[(t, i)], vid[(t, 9 + j)], vid[(t, 18 + k)]))
                        cells.setdefault((i, j, k), []).append(tid)
        self.cells = list(cells.keys())
        self.ctg = [int(L.T_ARR[c]) for c in self.cells]
        self.cterms = [cells[c] for c in self.cells]
        for tid in range(len(self.terms)):
            self.cell_of.append(None)
        for cid, tl in enumerate(self.cterms):
            for tid in tl:
                self.cell_of[tid] = cid
        missing = [c for c in L.TGT if c not in cells]
        self.infeasible = bool(missing)
        self.vterms = [[] for _ in range(n)]
        for tid, (a, b, c) in enumerate(self.terms):
            for v in (a, b, c):
                self.vterms[v].append(tid)
        self.val = [-1] * n
        self.ones = 0
        self.t_one = [0] * len(self.terms)
        self.t_zero = [0] * len(self.terms)
        self.c_true = [0] * len(self.cells)
        self.c_open = [len(tl) for tl in self.cterms]
        self.order = list(range(n))
        rng.shuffle(self.order)
        self.nogoods = []
        self.ng_of = [[] for _ in range(n)]
        self.stats = dict(decisions=0, conflicts=0, learned=0, leaves=0)

    def status(self, tid):
        if self.t_zero[tid]:
            return 0
        return 1 if self.t_one[tid] == 3 else 2   # 2 = open

    def assign(self, v, x, trail):
        self.val[v] = x
        trail.append(v)
        if x:
            self.ones += 1
        touched = []
        for tid in self.vterms[v]:
            before = self.status(tid)
            if x:
                self.t_one[tid] += 1
            else:
                self.t_zero[tid] += 1
            after = self.status(tid)
            if before != after:
                cid = self.cell_of[tid]
                if before == 2:
                    self.c_open[cid] -= 1
                if after == 1:
                    self.c_true[cid] += 1
                if before == 1:
                    self.c_true[cid] -= 1
                touched.append(cid)
        return touched

    def unassign(self, v):
        x = self.val[v]
        for tid in self.vterms[v]:
            before = self.status(tid)
            if x:
                self.t_one[tid] -= 1
            else:
                self.t_zero[tid] -= 1
            after = self.status(tid)
            if before != after:
                cid = self.cell_of[tid]
                if after == 2:
                    self.c_open[cid] += 1
                if before == 1:
                    self.c_true[cid] -= 1
                if after == 1:
                    self.c_true[cid] += 1
        if x:
            self.ones -= 1
        self.val[v] = -1

    def learn(self, cid):
        lits = []
        for tid in self.cterms[cid]:
            for v in self.terms[tid]:
                if self.val[v] >= 0:
                    lits.append((v, self.val[v]))
        ng = tuple(sorted(set(lits)))
        if 0 < len(ng) <= 12:
            self.nogoods.append(ng)
            for v, _ in ng:
                self.ng_of[v].append(len(self.nogoods) - 1)
            self.stats["learned"] += 1

    def propagate(self, queue, trail, ngq):
        while queue or ngq:
            if ngq:
                v = ngq.pop()
                for g in self.ng_of[v]:
                    ng = self.nogoods[g]
                    unk = [(u, x) for u, x in ng if self.val[u] == -1]
                    if any(self.val[u] >= 0 and self.val[u] != x for u, x in ng):
                        continue
                    if not unk:
                        return False
                    if len(unk) == 1:
                        u, x = unk[0]
                        queue.extend(self.assign(u, 1 - x, trail))
                        ngq.append(u)
                        if self.ones > self.budget:
                            return False
                continue
            cid = queue.pop()
            if self.c_open[cid] == 0:
                if self.c_true[cid] % 2 != self.ctg[cid]:
                    self.learn(cid)
                    return False
            elif self.c_open[cid] == 1:
                tid = next(t for t in self.cterms[cid] if self.status(t) == 2)
                need_true = (self.c_true[cid] % 2 != self.ctg[cid])
                free = [v for v in self.terms[tid] if self.val[v] == -1]
                if need_true:
                    for v in free:
                        if self.val[v] == -1:
                            queue.extend(self.assign(v, 1, trail))
                            ngq.append(v)
                    if self.ones > self.budget:
                        return False
                elif len(free) == 1:
                    queue.extend(self.assign(free[0], 0, trail))
                    ngq.append(free[0])
        return self.ones <= self.budget

    def leaf_pattern(self):
        P = np.zeros(self.shape, dtype=bool)
        for v, (t, e) in enumerate(self.pos):
            if self.val[v] == 1:
                P[t, e] = True
        return P

    def search(self, deadline, on_leaf):
        """iterative DPLL; on_leaf(P) is called on every complete assignment that satisfies all cells."""
        if self.infeasible:
            return "infeasible_universe"
        stack = []          # (var, trail_start, tried_values)
        trail = []
        q = list(range(len(self.cells)))
        if not self.propagate(q, trail, []):
            return "unsat_root"
        while True:
            if time.time() > deadline:
                return "timeout"
            v = next((u for u in self.order if self.val[u] == -1), None)
            if v is None:
                self.stats["leaves"] += 1
                on_leaf(self.leaf_pattern())
                ok = False
            else:
                self.stats["decisions"] += 1
                stack.append((v, len(trail), 0))
                ok = self.propagate(self.assign(v, 0, trail), trail, [v])
            while not ok:
                self.stats["conflicts"] += 1
                while stack and stack[-1][2] == 1:
                    vv, ts, _ = stack.pop()
                    while len(trail) > ts:
                        self.unassign(trail.pop())
                if not stack:
                    return "exhausted"
                vv, ts, _ = stack.pop()
                while len(trail) > ts:
                    self.unassign(trail.pop())
                stack.append((vv, ts, 1))
                ok = self.propagate(self.assign(vv, 1, trail), trail, [vv])


def main(mode, out, wall, seed):
    rng = random.Random(seed)
    st = L.starts()
    budget = 139 if mode == "control" else 137
    rec = L.Recorder(MID, mode, exclude=[] if mode == "control" else
                     [st[k] for k in ("smirnov139", "laneA139", "c235e139", "classD139")])
    if mode == "control":
        P = L.pattern_of(st["smirnov139"])
        off = [(t, e) for t in range(23) for e in range(27) if not P[t, e]]
        for t, e in rng.sample(off, 20):
            P[t, e] = True
        univ = [("smirnov139_plus20", P, wall)]
    elif not WIDE:
        a = L.hks(160)
        sup = (a != 0).sum(axis=(1, 2))
        idx = [n for n in range(len(a)) if sup[n] >= 140]
        pick = rng.sample(idx, 11)
        univ = [("laderman", L.pattern_of(st["laderman"]), wall / 12.0)] + \
               [("hks%d_s%d" % (n, sup[n]), a[n] != 0, wall / 12.0) for n in pick]
    else:
        # run v2 ('wide'): every integer-collection scheme (all supports) in random order, 10 s per universe
        a = L.hks()
        sup = (a != 0).sum(axis=(1, 2))
        order = list(range(len(a)))
        rng.shuffle(order)
        univ = [("hks%d_s%d" % (n, sup[n]), a[n] != 0, 10.0) for n in order]
    deadline = time.time() + wall
    ostat = {}
    per = []
    blocked = set()

    def on_leaf(P):
        if L.wasted(P):
            ostat["wasted"] = ostat.get("wasted", 0) + 1
            return
        key = P.tobytes()
        if key in blocked:
            return
        blocked.add(key)
        Pc = P[P[:, 0:9].any(1) & P[:, 9:18].any(1) & P[:, 18:27].any(1)]
        s, sch = L.sign_oracle(Pc, conf_budget=100000)
        ostat[s] = ostat.get(s, 0) + 1
        if s == "sat":
            assert L.valid(sch)
            rec.offer(sch)
            rec.note(len(sch), L.support(sch))

    for name, P, slot in univ:
        if time.time() > deadline:
            break
        D = DPLL(P, budget, rng)
        r = D.search(min(deadline, time.time() + slot), on_leaf)
        per.append(dict(universe=name, vars=D.n, terms=len(D.terms), result=r, **D.stats))
        if mode == "control" and rec.best[1] <= 139:
            break
    from collections import Counter
    res = rec.summary(mode=mode, seed=seed, budget=budget, universes=per if len(per) <= 50 else per[:50],
                      n_universes=len(per), results=dict(Counter(u["result"] for u in per)),
                      leaves_total=sum(u["leaves"] for u in per), wide=WIDE, oracle=ostat,
                      control_passed=(rec.best[1] <= 139) if mode == "control" else None)
    L.write_json(res, out)
    print(json.dumps({k: res[k] for k in ("best_rank", "best_support", "n_candidates", "oracle", "cpu_seconds",
                                          "control_passed")}))


WIDE = len(sys.argv) > 5 and sys.argv[5] == "wide"

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 720.0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 47)
