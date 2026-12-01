"""finalize10.py -- final post-processing of Phase 10: classifies every support-139 scheme reached by descent or
degeneration against the four known 139 classes and R's two 139 neighbours (canonical patterns), applies the exact core
decision of rank_deficiency to candidate subsets recorded without it, then runs summarize10.py and make_report10.py."""
import glob
import json
import os
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pattern_canon as PC  # noqa: E402
import rank_deficiency as RD  # noqa: E402
import screen_states as SS  # noqa: E402
from pv_tools import F138  # noqa: E402

SCH = os.path.join(HERE, "..", "archive_work", "mm3x3_campaign_archive", "data", "schemes")
S139 = {"Smirnov": "smirnov.txt", "LaneA": "laneA_139.txt", "C235e": "new139b_eq_HKS_i41w163c235e.txt",
        "ClassD": "new139_classD_flip_of_hks_10a4b4dj4n.txt"}


def pos(s):
    return [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def main():
    ref = {nm: PC.canon_fast(pos(F138.load_txt(os.path.join(SCH, fn)))) for nm, fn in S139.items()}
    Rd = SS.read_dump(os.path.join(HERE, "states", "R_den8_cap142", "dump.txt"), 8)
    for i, s in enumerate([s for s in Rd if sum(1 for r in s for x in r if x) == 139]):
        ref[f"R_neighbour_{i}"] = PC.canon_fast(pos(s))
    inv = {}
    for k, v in ref.items():
        inv.setdefault(v, []).append(k)
    inv = {v: ("pattern shared by " + ", ".join(ns)) if len(ns) > 1 else ns[0] for v, ns in inv.items()}
    found = []
    for f in sorted(glob.glob(os.path.join(HERE, "descent", "*.jsonl"))):
        for x in jl(f):
            if x.get("final_support") == 139 and "scheme" in x:
                found.append((os.path.basename(f), [[F(v) for v in r] for r in x["scheme"]]))
    for f in sorted(glob.glob(os.path.join(HERE, "screen", "HKS_*.jsonl"))):
        dname = "_".join(os.path.basename(f).split("_")[:3])
        dump = None
        for x in jl(f):
            dg = x.get("degeneration", {})
            if dg.get("limit_valid") and dg.get("limit_support") == 139:
                dump = dump or SS.read_dump(os.path.join(HERE, "states", dname, "dump.txt"), 1)
                s = [r[:] for r in dump[x["index"]]]
                for t, c in dg["vanish_positions"]:
                    s[t][c] = F(0)
                found.append((dname, [r for r in s if any(r[0:9]) and any(r[9:18]) and any(r[18:27])]))
    labels = Counter()
    for src, s in found:
        assert F138.valid_exact(s)
        labels[inv.get(PC.canon_fast(pos(s)), "new pattern")] += 1
    json.dump(dict(description="support-139 schemes reached by descent or degeneration, by canonical pattern", count=len(found),
                   classes=dict(labels)), open(os.path.join(HERE, "results", "support139_classes.json"), "w", newline="\n"), indent=1)
    # exact core decision where missing
    for f in glob.glob(os.path.join(HERE, "rank_deficiency_*.json")):
        d = json.load(open(f))
        changed = False
        src = None
        for name, v in d.items():
            for K, rec in v.items():
                if rec["exact_pass"] and "core" not in rec:
                    if src is None:
                        c62 = json.load(open(os.path.join(HERE, "s138_62_classes.json")))["schemes"]
                        src = c62
                    rows = RD.hill_rows(src[name]["scheme"])
                    rec["core"] = [RD.core_decision(rows, c) for c in rec["exact_pass"]]
                    changed = True
        if changed:
            json.dump(d, open(f, "w", newline="\n"), indent=1)
    for script in ("summarize10.py", "make_report10.py"):
        r = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=HERE, capture_output=True, text=True)
        print(script, r.returncode, r.stderr[-500:])
    print(json.dumps(dict(support139=dict(labels))))


if __name__ == "__main__":
    main()
