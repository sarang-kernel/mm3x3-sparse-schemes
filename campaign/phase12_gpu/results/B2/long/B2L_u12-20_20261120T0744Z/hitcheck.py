"""Hit and exact-check test for one flipgpu.py output folder (code review loop V1, findings S1, S2 and N6).

usage: python hitcheck.py OUTDIR SUPTHR

Prints one line per finding and nothing else:
  HIT <source> <detail>    a state of rank < 23, or of rank 23 with support <= SUPTHR, in summary.json
                           (min_best_support, scramble_min_best_support, min_rank_now, records_by_rank_support)
                           or in records.jsonl
  VERIFY_FAILED <json>     summary.json shows a failed exact check (same test as flipgpu.py, which exits 2)
  NO_SUMMARY               the unit wrote no summary.json
  BAD_SUMMARY <error>      summary.json exists but does not parse (records.jsonl is still read)
The summary is read first because the per-walk record gap can keep a support <= SUPTHR state out of
records.jsonl (it stays in best.jsonl and the checkpoint).  records.jsonl is read line by line, and a
truncated last line is skipped, for units killed before they wrote a summary.
Exit status is always 0; the calling script greps the output.
"""
import json
import os
import sys

out, thr = sys.argv[1], int(sys.argv[2])
sp = os.path.join(out, "summary.json")
s = None
if os.path.exists(sp):
    try:
        s = json.load(open(sp))
        s["verify"]
    except (ValueError, KeyError, TypeError) as e:   # a summary that does not parse is itself a finding
        print("BAD_SUMMARY", repr(e)[:200])
        s = None
if s is not None:
    v = s["verify"]
    if v["current_valid"] < v["sample"] or v["current_support_consistent"] < v["sample"] or \
            v["best_valid"] < v["best_written"] or v["records_valid"] < v["records"]:
        print("VERIFY_FAILED", json.dumps(v))
    if s.get("min_best_support") is not None and s["min_best_support"] <= thr:
        print("HIT summary min_best_support", s["min_best_support"])
    if s.get("scramble_min_best_support") is not None and s["scramble_min_best_support"] <= thr:
        print("HIT summary scramble_min_best_support", s["scramble_min_best_support"], "(coefficients in scramble_best.jsonl, the 100 lowest)")
    if s.get("min_rank_now") is not None and s["min_rank_now"] < 23:
        print("HIT summary min_rank_now", s["min_rank_now"])
    low = [rs for rs in s.get("records_by_rank_support", []) if rs[0] < 23 or rs[1] <= thr]
    if low:
        print("HIT summary records_by_rank_support", json.dumps(low[:10]))
elif not os.path.exists(sp):
    print("NO_SUMMARY")
rp = os.path.join(out, "records.jsonl")
if os.path.exists(rp):
    n = 0
    with open(rp) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d["rank"] < 23 or d["support"] <= thr:
                n += 1
    if n:
        print("HIT records.jsonl rows", n)
