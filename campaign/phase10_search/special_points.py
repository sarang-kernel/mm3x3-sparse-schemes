"""special_points.py -- solve the special points found by screen_states.py on the full solution variety and explore the
flips that open there (Phase 10, 3 November 2026).

For each candidate (state, products a and b, slot k) the pattern of the state is solved by pattern_solver.solve_pattern
with the side conditions that slot k of a and b be proportional.  A solution is a verified scheme with the state's
pattern and one more proportional pair.  From it, every flip is applied (flipq.neighbours: cancellation values and the
multipliers of Phase 8) and the neighbours are followed breadth first up to DEPTH levels and support cap CAP; every
scheme of support at most 138 is verified exactly and its pattern compared with R's by canonical form.

Usage: python special_points.py SCREEN_DIR STATES_DIR OUT.jsonl [CAP] [DEPTH] [MAXSTATES]
"""
import glob
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "phase9_more138"))
import flipq  # noqa: E402
import pattern_canon as PC  # noqa: E402
import pattern_solver as PS  # noqa: E402
import screen_states as SS  # noqa: E402
from pv_tools import F138  # noqa: E402


def special_conditions(s, a, b, k):
    S = [e for e in range(9) if s[a][9 * k + e]]
    e0 = S[0]
    out = []
    for e in S[1:]:
        dl = {}
        for (t, ee, sg) in ((a, e, 1), (b, e, -1), (a, e0, -1), (b, e0, 1)):
            dl[(t, 9 * k + ee)] = dl.get((t, 9 * k + ee), 0) + sg
        out.append((dl, F(1)))
    return out


TIMEOUT = 240


def run_job(pos, extra, timeout):
    import subprocess
    import tempfile
    fd, fin = tempfile.mkstemp(suffix=".json"); os.close(fd)
    fout = fin + ".out"
    json.dump(dict(positions=pos, extra=[([[t, c, e] for (t, c), e in dl.items()], str(val)) for dl, val in extra]), open(fin, "w"))
    try:
        subprocess.run([sys.executable, os.path.join(HERE, "pattern_job.py"), fin, fout], cwd=HERE, timeout=timeout,
                       capture_output=True)
        r = json.load(open(fout)) if os.path.exists(fout) else dict(status="error", reason="no output")
    except subprocess.TimeoutExpired:
        r = dict(status="undecided", reason=f"timeout {timeout} s")
    for f in (fin, fout):
        if os.path.exists(f):
            os.remove(f)
    return r


def positions(s):
    return [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]


def as_flip(s):
    return [(tuple(r[0:9]), tuple(r[9:18]), tuple(r[18:27])) for r in s]


def from_flip(s):
    return [list(a) + list(b) + list(c) for a, b, c in s]


def explore(x, cap, depth, maxstates, Rkey):
    seen = {flipq.key_of(as_flip(x))}
    frontier = [as_flip(x)]
    low, hist, nstates = [], {}, 1
    for lev in range(depth):
        nxt = []
        for s in frontier:
            for nb in flipq.neighbours(s, cap):
                k = flipq.key_of(nb)
                if k in seen:
                    continue
                seen.add(k); nstates += 1
                sup = flipq.supp(nb)
                hist[sup] = hist.get(sup, 0) + 1
                if sup <= 138 or len(nb) < 23:
                    rows = from_flip(nb)
                    key = PC.canon_fast(positions(rows))
                    low.append(dict(support=sup, rank=len(nb), valid=F138.valid_exact(rows), r_pattern=(key == Rkey),
                                    scheme=[[str(v) for v in r] for r in rows]))
                nxt.append(nb)
                if nstates >= maxstates:
                    return low, hist, nstates, "state_limit"
        frontier = nxt
    return low, hist, nstates, "depth"


def main():
    scr, sdir, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 141
    depth = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    maxst = int(sys.argv[6]) if len(sys.argv) > 6 else 3000
    R = F138.load_txt(F138.R_FILE)
    Rkey = PC.canon_fast(positions(R))
    done = set()
    if os.path.exists(outp):
        done = {(d["dump"], d["index"], tuple(d["pair"]), d["slot"]) for d in map(json.loads, open(outp))}
    dumps = {}
    for f in sorted(glob.glob(os.path.join(scr, "*.jsonl"))):
        dname = "_".join(os.path.basename(f).split("_")[:3])
        den = int(dname.split("_den")[1].split("_")[0])
        for rec in map(json.loads, open(f)):
            if "error" in rec or not rec.get("special"):
                continue
            for spc in rec["special"]:
                key = (dname, rec["index"], tuple(spc["pair"]), spc["slot"])
                if key in done:
                    continue
                if dname not in dumps:
                    dumps[dname] = SS.read_dump(os.path.join(sdir, dname, "dump.txt"), den)
                s = dumps[dname][rec["index"]]
                t0 = time.time()
                a, b = spc["pair"]
                r = run_job(positions(s), special_conditions(s, a, b, spc["slot"]), TIMEOUT)
                out = dict(dump=dname, index=rec["index"], pair=[a, b], slot=spc["slot"], support=rec["support"], status=r["status"],
                           reason=r.get("reason", ""))
                if r["status"] == "solved":
                    x = [[F(v) for v in row] for row in r["schemes"][0]]
                    assert F138.valid_exact(x)
                    out["point"] = [[str(v) for v in row] for row in x]
                    low, hist, nst, why = explore(x, cap, depth, maxst, Rkey)
                    out.update(explored=nst, stop=why, support_hist={str(k): v for k, v in sorted(hist.items())}, low=low)
                out["seconds"] = round(time.time() - t0, 1)
                with open(outp, "a") as fo:
                    fo.write(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
