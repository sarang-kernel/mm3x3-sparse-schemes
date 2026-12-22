#!/usr/bin/env python3
"""Verify scheme files exactly against the 729 Brent equations of 3x3 matrix multiplication.

Usage:  python verify_schemes.py [FILE ...]      (no argument: every .txt and .json file in this folder)

File format: first line the rank n, then n lines of 27 exact rationals (integers or p/q): the 9 entries
of u (A, row-major: a_ij at 3i+j), of v (B: b_jk at 3j+k) and of w. The script accepts the third factor
in either convention used in this repository (c_ki at 3k+i, or c_ik at 3i+k) and reports which one holds.
It also reads the benchmark (hill) JSON format {"u": [...], "v": [...], "w": [...]}, 23 rows of 9 entries, each
an integer or [numerator, denominator], and a collection {"schemes": {name: {"scheme": {u, v, w}, ...}}}.
It uses only the Python standard library and exact rational arithmetic (fractions.Fraction).
"""
import sys, glob, os, hashlib
from fractions import Fraction

def _q(x):
    return Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)

def _hill(d):
    return [[_q(x) for x in d['u'][t] + d['v'][t] + d['w'][t]] for t in range(len(d['u']))]

def load(path):
    """Return a list of (label, rows) for the schemes held in a file."""
    if path.lower().endswith('.json'):
        import json
        d = json.load(open(path, encoding='utf-8'))
        if 'u' in d:
            return [(os.path.basename(path), _hill(d))]
        return [(os.path.basename(path) + ':' + k, _hill(v['scheme'])) for k, v in d['schemes'].items()]
    return [(os.path.basename(path), parse(path))]

def parse(path):
    lines = [l.split() for l in open(path, encoding='utf-8').read().strip().splitlines() if l.strip()]
    n = int(lines[0][0])
    rows = [[Fraction(x) for x in l] for l in lines[1:1 + n]]
    if len(rows) != n or any(len(r) != 27 for r in rows):
        raise ValueError('expected %d rows of 27 entries' % n)
    return rows

def check(rows):
    for name, widx in (('c_ki at 3k+i', lambda i, k: 3 * k + i), ('c_ik at 3i+k', lambda i, k: 3 * i + k)):
        bad = 0
        for a in range(9):
            i, j = divmod(a, 3)
            for b in range(9):
                j2, k = divmod(b, 3)
                for c in range(9):
                    s = sum(r[a] * r[9 + b] * r[18 + c] for r in rows if r[a] and r[9 + b] and r[18 + c])
                    if s != (1 if (j == j2 and c == widx(i, k)) else 0):
                        bad += 1
        if bad == 0:
            return name
    return None

def main(files):
    ok_all = True
    print('%-44s %4s %7s  %-14s %s' % ('file', 'rank', 'support', 'Brent (729)', 'sha256'))
    for f in files:
        h = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]
        items = load(f)
        if len(items) > 1:
            res = [(lab, rows, check(rows)) for lab, rows in items]
            good = sum(1 for _, _, c in res if c)
            sups = sorted({sum(1 for r in rows for x in r if x != 0) for _, rows, _ in res})
            ok_all &= good == len(res)
            print('%-44s %4s %7s  %-14s %s' % (os.path.basename(f) + ' (%d schemes)' % len(res), '23' if all(len(r) == 23 for _, r, _ in res) else '?',
                  '/'.join(map(str, sups)), '%d of %d OK' % (good, len(res)), h))
            continue
        lab, rows = items[0]
        conv = check(rows)
        sup = sum(1 for r in rows for x in r if x != 0)
        ok_all &= conv is not None
        print('%-44s %4d %7d  %-14s %s' % (lab, len(rows), sup, 'OK, ' + conv if conv else 'FAILS', h))
    sys.exit(0 if ok_all else 1)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1:] or sorted(glob.glob(os.path.join(here, '*.txt')) + glob.glob(os.path.join(here, '*.json'))))
