"""ledger.py -- append-only, hash-chained results ledger of the campaign (Phase 11, 4 November 2026).

Every result, past and future, is one JSON line of ledger.jsonl.  Lines are only ever appended: each carries the SHA-256 of
the previous line (field "prev") and its own sequence number ("entry"), so editing or deleting an earlier line breaks the
chain and verify() reports it.  Workers never write ledger.jsonl directly; they write fragment files
(fragments/<name>.jsonl, one entry per line, no "entry"/"prev" fields) and the lead merges them with merge_fragment(),
which appends each fragment line exactly once (fragment lines are tracked by their hash).

Entry fields (all optional except track, method_id, algorithm, outcome):
  track         "history" | "strict" | "R_allowed" | "submethod"
  method_id     e.g. "T17" (strict algorithms), "R12" (R-allowed ways), "T17.c3" (configuration 3 of T17)
  algorithm     short name;  principle: one sentence;  config: dict of the configuration
  start         what the run started from;  independent: true if no input came from R's flip component or from R
  budget        declared before the run (wall, cores, seeds);  cpu_seconds: measured
  outcome       "hit137" | "hit_rank22" | "new138" | "known138" | "best_support_N" | "infeasible" | "timeout" | "control_failed" | ...
  best_support, best_rank, schemes (paths of verified hill-format files), verified (bool), points (PREREG_phase5 rule)
  positive_control: {"passed": bool, "what": str};  files: list of paths;  notes: str
Usage: python ledger.py verify | python ledger.py merge FRAGMENT.jsonl | python ledger.py summary
"""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "ledger.jsonl")
MERGED = os.path.join(HERE, "fragments", "merged_hashes.txt")


def _h(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _last():
    if not os.path.exists(LEDGER):
        return 0, "genesis"
    n, prev = 0, "genesis"
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line:
                n += 1
                prev = _h(line)
    return n, prev


def append(entries):
    n, prev = _last()
    out = []
    with open(LEDGER, "a", encoding="utf-8", newline="\n") as f:
        for e in entries:
            n += 1
            rec = dict(entry=n, prev=prev, added=time.strftime("%Y-%m-%d %H:%M:%S"), **{k: v for k, v in e.items() if k not in ("entry", "prev")})
            line = json.dumps(rec, ensure_ascii=False, sort_keys=False)
            f.write(line + "\n")
            prev = _h(line)
            out.append(n)
    return out


def verify():
    prev, n = "genesis", 0
    with open(LEDGER, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            n += 1
            rec = json.loads(line)
            if rec.get("entry") != n or rec.get("prev") != prev:
                return dict(ok=False, broken_at=n)
            prev = _h(line)
    return dict(ok=True, entries=n, head=prev)


def merge_fragment(path):
    os.makedirs(os.path.dirname(MERGED), exist_ok=True)
    seen = set(open(MERGED).read().split()) if os.path.exists(MERGED) else set()
    new, hs = [], []
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip().lstrip("\ufeff")
        if not line:
            continue
        h = _h(os.path.basename(path) + "|" + line)
        if h in seen:
            continue
        rec = json.loads(line)
        rec["fragment"] = os.path.basename(path)
        new.append(rec); hs.append(h)
    ids = append(new) if new else []
    with open(MERGED, "a") as f:
        for h in hs:
            f.write(h + "\n")
    return ids


def summary():
    from collections import Counter
    L = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return dict(entries=len(L), by_track=dict(Counter(x.get("track") for x in L)),
                outcomes=dict(Counter(x.get("outcome") for x in L)),
                strict_methods=len({x.get("method_id") for x in L if x.get("track") == "strict"}),
                best_support=min((x["best_support"] for x in L if isinstance(x.get("best_support"), int)), default=None))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "verify":
        print(json.dumps(verify()))
    elif cmd == "merge":
        print(json.dumps(dict(appended=merge_fragment(sys.argv[2]), verify=verify())))
    elif cmd == "summary":
        print(json.dumps(summary()))
