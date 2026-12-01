"""reverification/smirnov_label/label_audit.py

The inherited handover lists `data/smirnov139_solution.json` as "Smirnov 2013".  The Lean re-verification proved that
this file holds the Lane A scheme (theorem smirnov_json_is_laneA), while `smirnov.txt` is Smirnov's published scheme
(Provenance.lean, against the Benson and Ballard repository).  This script traces what the mislabelling touched.

  1. Every scheme file in the campaign whose name suggests Smirnov's 139 is identified, as a set of products up to
     rescaling, with one of the four support-139 classes.
  2. Every program in the campaign that opens `smirnov139_solution.json` is listed (outside the Lean project).
  3. The submission archive mm3x3_ready_to_submit.tar.gz is opened and its 139 folder identified.
  4. The handover's mod-2 certificates "around Smirnov's 139" were computed before the handover, from a file that the
     archives do not record.  They hold for Smirnov's scheme whichever file was used if the reductions mod 2 of the two
     schemes are related by a slot map and permutation matrices, since such a map sends rebuild neighbourhoods to rebuild
     neighbourhoods and keeps the support.  The script searches all 6 x 6^3 such maps.

Usage:  python label_audit.py      (writes results/label_audit.json)
"""
import glob
import itertools
import json
import os
import re
import tarfile
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
CAMP = os.path.join(PROJ, "campaign")
DATA = os.path.join(CAMP, "lean", "mm3x3_lean_verification", "data_src")


def rtx(p):
    t = open(p).read().split()
    r = int(t[0])
    xs = [F(x) for x in t[1:1 + 27 * r]]
    return [xs[27 * i:27 * i + 27] for i in range(r)]


def rjs(d):
    q = lambda x: F(x[0], x[1]) if isinstance(x, list) else F(x)
    return [[q(x) for x in d["u"][i]] + [q(x) for x in d["v"][i]] + [q(x) for x in d["w"][i]] for i in range(len(d["u"]))]


def canon(S):
    out = []
    for r in S:
        a = next(x for x in r[:9] if x)
        b = next(x for x in r[9:18] if x)
        out.append(tuple([x / a for x in r[:9]] + [x / b for x in r[9:18]] + [x * a * b for x in r[18:]]))
    return sorted(out)


REFS = {"Smirnov": canon(rtx(os.path.join(DATA, "Smirnov.txt"))), "LaneA": canon(rtx(os.path.join(DATA, "LaneA139.txt"))),
        "C235e": canon(rtx(os.path.join(DATA, "C235e.txt"))), "ClassD": canon(rtx(os.path.join(DATA, "ClassD.txt"))),
        "Smirnov_aligned": canon(rtx(os.path.join(DATA, "Smirnov_aligned.txt")))}


def ident(S):
    c = canon(S)
    return [k for k, v in REFS.items() if v == c] or ["other frame or other scheme"]


def mats2(r):
    r = [int(x.numerator % 2) for x in r]
    U = np.array(r[:9]).reshape(3, 3)
    V = np.array(r[9:18]).reshape(3, 3)
    W = np.array([[r[18 + 3 * z + x] for z in range(3)] for x in range(3)])
    return U, V, W


def mod2_monomial_maps(Sa, Sb):
    cyc = lambda U, V, W: (V, W.T, U.T)
    trs = lambda U, V, W: (W, V.T, U)
    slots = {"id": [], "cyc": [cyc], "cyc2": [cyc, cyc], "tr": [trs], "tr.cyc": [cyc, trs], "tr.cyc2": [cyc, cyc, trs]}
    perms = [np.eye(3, dtype=int)[list(p)] for p in itertools.permutations(range(3))]
    key = lambda ps: sorted(tuple(np.concatenate([U.ravel(), V.ravel(), W.ravel()]) % 2) for U, V, W in ps)
    A = [mats2(r) for r in Sa]
    target = key([mats2(r) for r in Sb])
    hits = []
    for nm, ops in slots.items():
        ps = []
        for m in A:
            for o in ops:
                m = o(*m)
            ps.append(m)
        for X in perms:
            for Y in perms:
                for Z in perms:
                    # U' = X^T U Y^-T, V' = Y^T V Z^-T, W' = X^-1 W Z; for permutation matrices the inverse is the transpose
                    if key([(X.T @ U @ Y, Y.T @ V @ Z, X.T @ W @ Z) for U, V, W in ps]) == target:
                        hits.append(nm)
    return hits


def main():
    out = {}
    files = {}
    for f in glob.glob(os.path.join(CAMP, "**", "*.*"), recursive=True):
        b = os.path.basename(f).lower()
        if not re.search(r"(smirnov|ours139|laneA_?139)", b, re.I) or not b.endswith((".txt", ".json")):
            continue
        if os.sep + "lean" + os.sep in f or "archive" in f.lower() or os.path.getsize(f) > 50000:
            continue
        try:
            S = rjs(json.load(open(f))) if b.endswith(".json") else rtx(f)
            if len(S) != 23:
                continue
            files[os.path.relpath(f, CAMP)] = ident(S)
        except Exception:
            continue
    out["scheme_files"] = files
    users = {}
    for f in glob.glob(os.path.join(CAMP, "**", "*.py"), recursive=True):
        if os.sep + "archive" in f or os.sep + "lean" + os.sep in f:
            continue
        s = open(f, encoding="utf-8", errors="replace").read()
        if "smirnov139_solution" in s:
            users[os.path.relpath(f, CAMP)] = [l.strip()[:160] for l in s.splitlines() if "smirnov139_solution" in l]
    out["programs_opening_the_json"] = users
    with tarfile.open(os.path.join(PROJ, "artifacts", "mm3x3_ready_to_submit.tar.gz")) as tf:
        sub = {}
        for m in tf.getmembers():
            if m.name.endswith("solution.json"):
                sub[m.name] = ident(rjs(json.load(tf.extractfile(m))))
    out["submission_archive"] = sub
    hits = mod2_monomial_maps(rtx(os.path.join(DATA, "Smirnov.txt")), rtx(os.path.join(DATA, "LaneA139.txt")))
    out["mod2_slot_and_permutation_maps_smirnov_to_laneA"] = dict(count=len(hits), slot_maps=hits)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "label_audit.json"), "w"), indent=1)
    print(json.dumps(out, indent=1)[:4000])


if __name__ == "__main__":
    main()
