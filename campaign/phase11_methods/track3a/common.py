"""common.py -- shared helpers for the Phase 11 sub-method track T01-T10 (track3a, 4 November 2026).
Strict independence: only the allowed starts (schoolbook, Laderman, six BILR, four support-139 classes, collection
schemes) are read; nothing here opens any R-derived file.  Paths are relative to the work root WR (parent of track3a)."""
import json, os, sys, time, glob
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
WR = os.path.dirname(HERE)
P10 = os.path.join(WR, "p10", "phase10_search")
P9 = os.path.join(WR, "p10", "phase9_more138")
sys.path.insert(0, os.path.join(WR, "reverification", "gl_equivalence"))
sys.path.insert(0, P9); sys.path.insert(0, P10)
import family138 as F138  # noqa: E402  (helpers only: cells, valid_exact, int_kernel, load_txt)
STATES = os.path.join(P10, "states")
STARTS = os.path.join(WR, "starts")
SCHEMES = os.path.join(WR, "schemes")
OUT = os.path.join(WR, "out")

def supp(s):
    return sum(1 for r in s for x in r if x)

def clean(s):
    return [r for r in s if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]

def read_dump(path, den):
    toks = open(path).read().split()
    i, out = 0, []
    while i < len(toks):
        n = int(toks[i]); i += 1
        s = []
        for _ in range(n):
            s.append([F(int(x), den) for x in toks[i:i + 27]]); i += 27
        out.append(s)
    return out

HKS_PARTS = ["p0", "p1", "p2", "p3", "r0", "r1"]

class LazyDump:
    """dump file parsed to integer tokens; a scheme becomes Fractions only when indexed."""
    def __init__(self, path, den):
        import numpy as np
        toks = np.array(open(path).read().split(), dtype=np.int64)
        self.den, self.items, i = den, [], 0
        while i < len(toks):
            n = int(toks[i]); i += 1
            self.items.append(toks[i:i + 27 * n].reshape(n, 27)); i += 27 * n
    def __len__(self):
        return len(self.items)
    def __getitem__(self, i):
        d = self.den
        return [[F(int(x), d) if x else F(0) for x in r] for r in self.items[i]]
    def support(self, i):
        return int((self.items[i] != 0).sum())

def hks(part):
    """collection schemes of one dump part (lazy), with their collection row numbers."""
    d = os.path.join(STATES, "HKS_den1_" + part)
    S = LazyDump(os.path.join(d, "dump.txt"), 1)
    idx = json.load(open(os.path.join(d, "hks_index.json")))
    return S, idx

def load_start(name):
    return json_to_rows(json.load(open(os.path.join(STARTS, name + ".json"))))

def json_to_rows(d):
    q = lambda e: F(e[0], e[1]) if isinstance(e, list) else F(e)
    return [[q(e) for e in d["u"][t]] + [q(e) for e in d["v"][t]] + [q(e) for e in d["w"][t]] for t in range(len(d["u"]))]

def to_hill(s):
    q = lambda x: int(x) if x.denominator == 1 else [x.numerator, x.denominator]
    return {"u": [[q(x) for x in r[0:9]] for r in s], "v": [[q(x) for x in r[9:18]] for r in s], "w": [[q(x) for x in r[18:27]] for r in s]}

def rows_from_str(rows):
    return [[F(v) for v in r] for r in rows]

def keep_scheme(method_id, s, extra=None):
    """write a candidate (support <= 139 or rank <= 22) to schemes/<id>_<n>.json, never overwriting; returns path."""
    s = clean(s)
    if not F138.valid_exact(s):
        return None
    n = 1
    while os.path.exists(os.path.join(SCHEMES, f"{method_id}_{n}.json")):
        n += 1
    p = os.path.join(SCHEMES, f"{method_id}_{n}.json")
    d = to_hill(s)
    if extra:
        d["meta"] = extra
    json.dump(d, open(p, "w"))
    return p

def canon_key(s):
    """scheme up to permutation of the products and rescaling of factors (leading entries of the first two set to 1)."""
    prods = []
    for r in s:
        a, b, c = r[0:9], r[9:18], r[18:27]
        la = next(x for x in a if x); lb = next(x for x in b if x)
        prods.append(tuple([x / la for x in a] + [x / lb for x in b] + [x * la * lb for x in c]))
    return tuple(sorted(prods))


class Run:
    """per-configuration bookkeeping: wall deadline, CPU seconds, best support/rank, kept schemes, JSONL log."""
    def __init__(self, method_id, wall_s):
        self.mid, self.t0, self.c0 = method_id, time.time(), time.process_time()
        self.deadline = self.t0 + wall_s
        self.best_support, self.best_rank, self.schemes = None, None, []
        self.log = open(os.path.join(OUT, method_id + ".jsonl"), "a")
        self.stats = {}
        self.kept_keys = set()
    def out_of_time(self):
        return time.time() > self.deadline
    def see(self, s, tag=""):
        s = clean(s)
        sp, rk = supp(s), len(s)
        if rk == 23:
            self.best_support = sp if self.best_support is None else min(self.best_support, sp)
        self.best_rank = rk if self.best_rank is None else min(self.best_rank, rk)
        if sp <= 139 or rk <= 22:
            key = canon_key(s)
            if key in self.kept_keys:
                self.bump("duplicate_low_schemes")
                return
            self.kept_keys.add(key)
            p = keep_scheme(self.mid, s, {"tag": tag})
            if p:
                self.schemes.append(p)
    def rec(self, d):
        self.log.write(json.dumps(d) + "\n"); self.log.flush()
    def bump(self, k, v=1):
        self.stats[k] = self.stats.get(k, 0) + v
    def finish(self, **kw):
        cpu = time.process_time() - self.c0
        summ = dict(method_id=self.mid, wall=round(time.time() - self.t0, 1), cpu_seconds=round(cpu, 1),
                    best_support=self.best_support, best_rank=self.best_rank, schemes=self.schemes, stats=self.stats, **kw)
        json.dump(summ, open(os.path.join(OUT, self.mid + ".summary.json"), "w"), indent=1)
        print(json.dumps(summ)[:3000])
        return summ
