"""t3lib.py -- shared helpers for the Phase 11 sub-method track T41.c* .. T50.c* (track3d).

Reuses the exact integer engine of slice 4 (P11/slice4/s4lib.py, imported read-only, not modified): flip graph over Z
with a coefficient cap, reductions, plus transitions, parity law and +-1 sign oracle, SAT re-completion.  Changes here:
  * the integer collection is read from ROOT/campaign/phase5/S5_ml_reformulations_process/hks/hks_all.npy (allowed);
  * candidates go to track3d/cand/<method_id>_<tag>_<n>.json with no file cap (Rec);
  * cs_pool(): the stronger positive control used for all flip-based configurations: 30 integer-collection schemes with
    support 150..160 drawn with a fixed seed (777); the method must reach support <= 139 from them within the control
    budget without being told any 139 scheme.
Allowed inputs only: P11/starts/*.json and the integer collection.  Nothing of R or the forbidden list is read.
"""
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P11 = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(P11))
sys.path.insert(0, os.path.join(P11, "slice4"))
import s4lib as L  # noqa: E402

HKS_PATH = os.path.join(ROOT, "campaign", "phase5", "S5_ml_reformulations_process", "hks", "hks_all.npy")
CAND = os.path.join(HERE, "cand")
_HKS = {}


def hks_all():
    if "a" not in _HKS:
        a = np.load(HKS_PATH)
        _HKS["a"] = a
        _HKS["sup"] = (a != 0).sum(axis=(1, 2))
    return _HKS["a"], _HKS["sup"]


def _hks(max_support=None):
    a, sup = hks_all()
    return a if max_support is None else a[sup <= max_support]


L.hks = _hks          # s4lib.scored_pool / control code now read the campaign copy of the collection


def hks_range_idx(lo, hi):
    a, sup = hks_all()
    return [n for n in range(len(a)) if lo <= sup[n] <= hi]


def hks_range(lo, hi):
    """integer-collection schemes with lo <= support <= hi, as scheme lists (index order)."""
    a, sup = hks_all()
    return [L.from_row(a[n]) for n in hks_range_idx(lo, hi)]


def cs_pool(k=30, lo=150, hi=160, seed=777):
    """stronger control pool: k collection schemes with support in [lo, hi] drawn with a fixed seed."""
    a, sup = hks_all()
    idx = hks_range_idx(lo, hi)
    pick = random.Random(seed).sample(idx, k)
    return [("hks%d_s%d" % (n, sup[n]), L.from_row(a[n])) for n in pick]


START139 = ("smirnov139", "laneA139", "c235e139", "classD139")


def other_starts():
    """allowed starts other than the 139 classes: six BILR schemes, the two support-142 collection files, Laderman."""
    st = L.starts()
    return [(k, st[k]) for k in sorted(st) if k.startswith("bilr") or k.startswith("hks142") or k == "laderman"]


class Rec(L.Recorder):
    """s4lib.Recorder writing to track3d/cand, without a file cap."""

    def __init__(self, mid, tag, thresh=139, exclude=()):
        L.Recorder.__init__(self, mid, tag, thresh=thresh, max_files=10 ** 9, exclude=exclude)
        os.makedirs(CAND, exist_ok=True)

    def offer(self, s):
        r, sp = len(s), L.support(s)
        self.note(r, sp)
        if (sp <= self.thresh and r <= 23) or r <= 22:
            key = L.canon(s)
            if key in self.seen:
                return None
            if not L.valid(s):
                return None
            self.seen.add(key)
            if (r, sp) < self.best_new:
                self.best_new = (r, sp)
            self.hist[sp] = self.hist.get(sp, 0) + 1
            fn = os.path.join(CAND, "%s_%s_%d.json" % (self.mid, self.tag, len(self.files) + 1))
            L.save(s, fn)
            self.files.append(fn)
            return fn
        return None


def excl139():
    st = L.starts()
    return [st[k] for k in START139]


def finish(rec, out, **kw):
    res = rec.summary(**kw)
    L.write_json(res, out)
    keys = [k for k in ("best_rank", "best_support", "best_new_support", "n_candidates", "cpu_seconds",
                        "control_passed", "time_to_hit") if k in res]
    print(json.dumps({k: res[k] for k in keys}))
    return res


def argv():
    """python SCRIPT CONFIG_ID control|scored OUT.json WALL_S SEED"""
    return sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
