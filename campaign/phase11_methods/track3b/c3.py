"""c3.py -- shared helpers of track 3b (sub-method configurations of the strict algorithms T11..T20, Phase 11).

Imports the slice-1 code (P11/slice1: common.py, patip.py, tXX_*.py) unchanged and redirects its logs to
track3b/out and its scheme files to P11/schemes/<method_id>_<n>.json, where method_id is the configuration id
(e.g. T12.c1); positive-control re-finds go to track3b/out/controls/<method_id>_ctrl_<n>.json.
Only allowed inputs are read (P11/starts, hks_all.npy, random states); nothing of R.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P11 = os.path.abspath(os.path.join(HERE, ".."))
SLICE1 = os.path.join(P11, "slice1")
OUT3 = os.path.join(HERE, "out")
FRAG = os.path.join(P11, "fragments", "track3_T11_T20.jsonl")
os.makedirs(OUT3, exist_ok=True)
if SLICE1 not in sys.path:
    sys.path.insert(0, SLICE1)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import common  # noqa: E402

common.OUT = OUT3          # Log() and control re-finds now go to track3b/out

_orig_save = common.save_scheme


def make_saver(mid):
    """a save_scheme replacement that writes P11/schemes/<mid>_<n>.json (never overwrites) and verifies it."""
    def save(_method_id, s, tag="", control=False):
        return _orig_save(mid, s, tag, control)
    return save


def patch(module, mid):
    """make a slice-1 module save under the configuration id."""
    module.save_scheme = make_saver(mid)
    return module


def frag_append(rec):
    """append one JSON line to the track-3b fragment (UTF-8, no byte-order mark, LF)."""
    line = json.dumps(rec, ensure_ascii=True)
    with open(FRAG, "ab") as f:
        f.write((line + "\n").encode("utf-8"))


def cpu():
    return common.cpu_seconds()
