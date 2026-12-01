"""pattern_canon.py -- canonical form of a support pattern under the 6 slot permutations and the permutations of the three
bases (1,296 maps), with the products unordered.  Two patterns with different keys are not related by these maps; equal
keys mean the patterns correspond (the schemes on them can still differ, as on the curve of Phase 9)."""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase9_more138"))
from classify138 import apply_g, SLOT  # noqa: E402

PERMS = list(itertools.permutations(range(3)))


def masks(s01):
    return tuple(sorted(sum(1 << i for i, x in enumerate(r) if x) for r in s01))


def skeleton(positions, nprod=23):
    sk = [[0] * 27 for _ in range(nprod)]
    for t, c in positions:
        sk[t][c] = 1
    return [r for r in sk if any(r)]


def canon(positions):
    sk = skeleton(positions)
    best = None
    for sm in SLOT:
        for p1 in PERMS:
            for p2 in PERMS:
                for p3 in PERMS:
                    key = masks(apply_g(sk, sm, p1, p2, p3))
                    if best is None or key < best:
                        best = key
    return best


_MAPS = None


def _maps():
    global _MAPS
    if _MAPS is None:
        _MAPS = []
        for sm in SLOT:
            for p1 in PERMS:
                for p2 in PERMS:
                    for p3 in PERMS:
                        img = []
                        for i in range(27):
                            e = [0] * 27
                            e[i] = 1
                            r = apply_g([e], sm, p1, p2, p3)[0]
                            img.append(next(j for j, x in enumerate(r) if x))
                        tabs = []
                        for ch in range(3):
                            tab = [0] * 512
                            for m in range(512):
                                v = 0
                                for b in range(9):
                                    if m >> b & 1:
                                        v |= 1 << img[9 * ch + b]
                                tab[m] = v
                            tabs.append(tab)
                        _MAPS.append(tabs)
    return _MAPS


def canon_fast(positions):
    """same key as canon(), computed with precomputed position permutations."""
    rows = {}
    for t, c in positions:
        rows[t] = rows.get(t, 0) | (1 << c)
    ms = list(rows.values())
    best = None
    for t0, t1, t2 in _maps():
        key = tuple(sorted(t0[m & 511] | t1[(m >> 9) & 511] | t2[(m >> 18) & 511] for m in ms))
        if best is None or key < best:
            best = key
    return best
