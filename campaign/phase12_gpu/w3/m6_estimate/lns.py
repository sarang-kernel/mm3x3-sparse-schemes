"""Minimal stand-in for original/m5_138/lns.py: gf3lns_span imports only lns.TGT.
The two definitions below are verbatim from the original lns.py (target and TGT); the rest of that file
(the GF(2) LNS driver) is not needed here.  Equivalence is checked by regenerating stored m5mod3 CNFs
and comparing their body SHA-256 with reverification/rebuild_lrat/results/m5mod3.jsonl."""
import itertools


def target(i, j, k):
    ai, ak = divmod(i, 3); bi, bj = divmod(j, 3); cc, cr = divmod(k, 3)
    return int(ak == bi and cr == ai and cc == bj)

TGT = {(i, j, k): target(i, j, k) for i, j, k in itertools.product(range(9), repeat=3)}
