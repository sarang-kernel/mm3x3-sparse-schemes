"""Mod-3 census of the Heule-Kauers-Seidl 3x3 rank-23 collection.  python census.py WORKERS
For each scheme: parse .exp, check exactly over Z, 10 random-restart GL3(F3) basis descents (flipgf3 GAUGEHOP), classify the core of the
best basis.  Appends one JSON line per scheme to census.jsonl (resumable)."""
import os, sys, re, json, subprocess, tempfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import classify_cores as CC0
TT = np.zeros((9, 9, 9), int)
for i in range(9):
    for j in range(9):
        for k in range(9):
            ar, ac, br, bc, wc, wr = i // 3, i % 3, j // 3, j % 3, k // 3, k % 3; TT[i, j, k] = int(ac == br and bc == wc and wr == ar)
tok = re.compile(r'([+-]?)\s*(\d*)\s*\*?\s*([abc])(\d)(\d)')
def parse(exp):
    rows = []
    for line in exp.strip().splitlines():
        parts = re.findall(r'\(([^()]*)\)', line); r = np.zeros(27, int)
        for s, part in enumerate(parts):
            for sg, cf, ch, p, q in tok.findall(part):
                r[9 * s + 3 * (int(p) - 1) + int(q) - 1] += (int(cf) if cf else 1) * (-1 if sg == '-' else 1)
        rows.append(r)
    return np.array(rows)
def work(d):
    import classify_cores as CC
    S = parse(d["exp"]); rec = {"id": d["id"], "rank": len(S), "pub_support": int(np.count_nonzero(S))}
    rec["exact_Z"] = bool(len(S) == 23 and np.array_equal(np.einsum('ti,tj,tk->ijk', S[:, :9], S[:, 9:18], S[:, 18:]), TT))
    if not rec["exact_Z"]: return rec
    tmp = tempfile.mkdtemp(dir="tmp"); src = os.path.join(tmp, "s.txt"); hop = os.path.join(tmp, "h.txt")
    open(src, "w").write("23\n" + "".join(" ".join(map(str, r)) + "\n" for r in S))
    import zlib; seed = zlib.crc32(d["id"].encode()) % 10**8
    out = subprocess.run(["flipgf3.exe", src, tmp, str(seed), str(seed), "23", "0", "0", "1", "1", "0", "1", "999"],
                         env=dict(os.environ, GAUGEHOP="10", HOPOUT=hop), capture_output=True, text=True).stdout
    m = re.search(r"min (\d+) \(violations (\d+)\)", out); rec["mod3_support"] = int(m.group(1)); rec["violations"] = int(m.group(2))
    r = CC.classify(hop); rec["perfect"] = r["perfect_pairing"]
    rec["cell"] = ("P:" + repr(r["core_class"])) if r["perfect_pairing"] else ("N:" + repr(sorted(r["cell_multiplicity"].items())))
    rec["fingerprint"] = repr(r["fingerprint"]); rec["scheme_mod3"] = open(hop).read()
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    os.rmdir(tmp); return rec
if __name__ == "__main__":
    os.makedirs("tmp", exist_ok=True); done = set()
    if os.path.exists("census.jsonl"):
        for l in open("census.jsonl"): done.add(json.loads(l)["id"])
    todo = [json.loads(l) for l in open("hks_exp.jsonl")]; todo = [d for d in todo if d["id"] not in done]
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else len(todo); todo = todo[:lim]
    with ThreadPoolExecutor(int(sys.argv[1])) as P, open("census.jsonl", "a") as fo:
        for rec in P.map(work, todo): fo.write(json.dumps(rec) + "\n"); fo.flush()
    print("census pass done", len(todo))
