"""build_hks.py -- rebuild the integer collection hks_all.npy (17,376 x 23 x 27 int8, rows u|v|w in the hill
convention) from the public HKS expression file hks_exp.jsonl (Heule-Kauers-Seidl collection, one scheme per line,
products written as (a..)*(b..)*(c..) with a_ij, b_jk, c_ki).  Mapping: a_ij -> u[3(i-1)+(j-1)], b_ij -> v[3(i-1)+(j-1)],
c_ij -> w[3(i-1)+(j-1)]; every converted scheme is checked exactly (only valid rows are kept, the count is printed).
This is the allowed integer collection of the brief, regenerated here because the campaign copy was not reachable
from this run's sandbox.  Usage: python build_hks.py hks_exp.jsonl hks_all.npy
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4lib as L  # noqa: E402

TERM = re.compile(r"([+-]?)\s*(\d+\*)?\s*([abc])(\d)(\d)")


def factor(txt, letter):
    f = [0] * 9
    for sg, co, l, i, j in TERM.findall(txt.replace(" ", "")):
        assert l == letter, (l, letter, txt)
        c = int(co[:-1]) if co else 1
        f[3 * (int(i) - 1) + (int(j) - 1)] += -c if sg == "-" else c
    return f


def parse(exp):
    rows = []
    for line in exp.strip().splitlines():
        parts = re.findall(r"\(([^()]*)\)", line)
        assert len(parts) == 3, line
        rows.append(factor(parts[0], "a") + factor(parts[1], "b") + factor(parts[2], "c"))
    return rows


def main(src, dst):
    out = []
    ids = []
    bad = 0
    for line in open(src):
        d = json.loads(line)
        rows = parse(d["exp"])
        s = L.from_row(rows)
        if len(rows) == 23 and L.valid(s):
            out.append(rows)
            ids.append(d["id"])
        else:
            bad += 1
    a = np.array(out, dtype=np.int8)
    np.save(dst, a)
    with open(os.path.splitext(dst)[0] + "_ids.json", "w", newline="\n") as f:
        json.dump(ids, f)
    sup = (a != 0).sum(axis=(1, 2))
    print(json.dumps(dict(valid=len(out), invalid=bad, shape=list(a.shape), min_support=int(sup.min()),
                          max_support=int(sup.max()))))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
