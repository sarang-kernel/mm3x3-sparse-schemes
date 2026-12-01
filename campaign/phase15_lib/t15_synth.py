"""t15_synth.py -- control of summarize15.py's result-bearing branches on a synthetic question folder (Phase 15, not scored).
Copies the pilot folder pilot15_B3_L000 to t15_L000 (in ../phase14_cores), changes five SOLVED rows and two HIT files,
runs summarize15.py hits t15_ and check t15_L000 138, and prints the expected and observed values.  Writes nothing else.
"""
import glob, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P14 = os.path.join(os.path.dirname(HERE), "phase14_cores")
sys.path.insert(0, P14)
import r14c
r14c.install()
X = r14c.X
from t2core import to_hill, from_hill, load_txt
src, dst = os.path.join(P14, "pilot15_B3_L000"), os.path.join(P14, "t15_L000")
assert not os.path.exists(dst)
shutil.copytree(src, dst)
for f in glob.glob(os.path.join(dst, "STOP*")) + glob.glob(os.path.join(dst, "DONE")):
    os.remove(f)
S139 = to_hill(load_txt(X.SCHEMES["S139"]))


def triple(h):
    """multiply the first nonzero entry of u_0 by 3: same pattern, no longer a valid scheme"""
    u = h["u"]
    j = next(k for k, x in enumerate(u[0]) if x != 0)
    x = u[0][j]
    u[0][j] = [3 * x[0], x[1]] if isinstance(x, list) else 3 * x


L030 = to_hill(load_txt(X.SCHEMES["L030"]))
shards = sorted(glob.glob(os.path.join(dst, "shard_*.jsonl")))
rows = {f: [json.loads(l) for l in open(f) if l.strip()] for f in shards}
solved = [(f, i) for f in shards for i, r in enumerate(rows[f]) if r.get("status") == "SOLVED"]
assert len(solved) >= 5, len(solved)
plan = ["S139", "capped", "new", "invalid", "undecided_other"]
for (f, i), what in zip(solved, plan):
    r = rows[f][i]
    p = [d for d in r["detail"] if d.get("verdict") == "SOLVED"][0]
    if what == "S139":
        p["scheme"] = S139
    elif what == "capped":
        r["cap_reason"] = "residual"
    elif what == "new":
        p["scheme"] = L030
    elif what == "invalid":
        triple(p["scheme"])
    elif what == "undecided_other":
        r["detail"].append({"verdict": "undecided", "reason": "synthetic"})
for f in shards:
    with open(f, "w") as fh:
        for r in rows[f]:
            fh.write(json.dumps(r) + "\n")
# one HIT file with an invalid scheme, for the per-pattern check
bad = dict(json.loads(open(sorted(glob.glob(os.path.join(dst, "HIT_*.json")))[0]).readline()))
triple(bad["scheme"])
open(os.path.join(dst, "HIT_synthetic_invalid.json"), "w").write(json.dumps(bad) + "\n")
out = os.path.join(HERE, "results", "dev", "hits_t15_synth.json")
r = subprocess.run([sys.executable, os.path.join(HERE, "summarize15.py"), "hits", "t15_", out], capture_output=True, text=True)
d = json.load(open(out)); p = d["patterns"][0]
c = subprocess.run([sys.executable, os.path.join(HERE, "summarize15.py"), "check", dst, "138"], capture_output=True, text=True)
obs = dict(exit_hits=r.returncode, b_complete=p["b_complete"], solved_sets=p["solved_sets"], hits_by_kind=p["hits_by_kind"],
           contradictions=sorted((h["kind"], h["support"], h["valid"]) for h in p["contradictions"]), new_hits=len(p["new_hits"]),
           statement=p["statement"], exit_check=c.returncode, check_out=c.stdout.strip())
exp = dict(exit_hits=2, b_complete=False, capped=1, new=1, open=4, contradictions=3, exit_check=3)
print(json.dumps(dict(expected=exp, observed=obs), default=str))
ok = (obs["exit_hits"] == 2 and not obs["b_complete"] and obs["solved_sets"]["capped"] == 1 and obs["solved_sets"]["new"] == 1
      and obs["solved_sets"]["open"] == 4 and len(obs["contradictions"]) == 3 and obs["exit_check"] == 3 and obs["statement"] is None)
# part 2: a genuine off-R support-138 hit, simulated by giving summarize15 a dummy key for R on an unchanged copy
import importlib.util
spec = importlib.util.spec_from_file_location("s15", os.path.join(HERE, "summarize15.py")); s15 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s15)
dst2 = os.path.join(P14, "t15b_L000")
assert not os.path.exists(dst2)
shutil.copytree(src, dst2)
K = s15.known_keys(); Kd = {"R": "dummy", "S139": K["S139"]}
p2 = s15.pattern_b(dst2, Kd)
c2 = s15.check(dst2, 138, Kd)
obs2 = dict(b_complete=p2["b_complete"], solved_sets=p2["solved_sets"], new_hits=len(p2["new_hits"]), contradictions=len(p2["contradictions"]), check=c2)
print(json.dumps(dict(part2_expected=dict(b_complete=False, new=21, new_hits=21, contradictions=0, check=4), part2_observed=obs2)))
ok2 = (not p2["b_complete"] and p2["solved_sets"]["new"] == 21 and len(p2["new_hits"]) == 21 and not p2["contradictions"] and c2 == 4)
print("SYNTH_OK" if ok and ok2 else "SYNTH_FAIL")
