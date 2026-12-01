"""ckpt_census.py -- Phase 12 audit of the packed walk states in a flipgpu.py checkpoint (14 November 2026).
Reads ckpt.npz (F, Rk, Sp current states; BEST_F, BEST_S best target-rank states; which = start index of each walk),
takes every state of rank TGT with support <= MAXS, forms its support pattern (bit slot*9+i of a product for a nonzero
entry i of factor slot; packing of flipgpu_kernel.cu: bits 0..8 and, for P = 3, bits 16..24), deduplicates raw patterns
and canonicalizes them with the tables of rec_census.py.  Canonical keys are compared with known_keys.json (R138 = R's
pattern, K139 = the known 139 pattern).  With STARTS (the start file of the run) the best support histogram is also
split by start category, together with the current rank histogram of each category: seed139 (the four named 139 seeds
smirnov139, laneA139, c235e139, classD139), immobile (bilr_zfzt, bilr_addtlone, bilr_addtltwo, above every Block 1 cap),
named (the other named starts) and hks (hksNNNNN).
Writes census.json, and off_known.json (raw and canonical keys of every pattern not in known_keys.json, with counts).
Also writes off_known_states.jsonl: rank, support, walk, start name (with STARTS, else null) and V (residues mod P,
rank x 3 x 9) of each off-known representative at support <= 139 (support 139 rows stop once the file holds 5,000 lines,
states at 138 or below are always written; census.json records the number written and dropped), in the input format of w2/w2_lift.py.  off_known.json keeps every off-known pattern up to MAXS.
Usage: python ckpt_census.py ckpt.npz outdir [TGT=23] [MAXS=141] [STARTS.npz] [P=3]"""
import json, os, sys
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rec_census import canon  # noqa: E402

KNOWN = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "known_keys.json"))).items()}
NAME_OF = {v: k for k, v in KNOWN.items()}
PC = np.array([bin(x).count("1") for x in range(512)])
VMAXS, VCAP = 139, 5000   # off_known_states.jsonl: support <= 139 only; 139 rows stop at 5,000 lines (council round 3)
dropped = [0]


def masks_of(Fw):
    rmax = Fw.shape[0] // 3
    W = Fw.reshape(rmax, 3, -1).astype(np.int64)
    nz = (W & 0x1FF) | ((W >> 16) & 0x1FF)                       # (rmax, 3, n) 9-bit nonzero masks
    return nz, nz[:, 0, :] | (nz[:, 1, :] << 9) | (nz[:, 2, :] << 18)


def unpack_walk(Fw, w, rank, P):
    rmax = Fw.shape[0] // 3
    W = Fw[:, w].reshape(rmax, 3).astype(np.int64)
    out = []
    for t in range(rank):
        out.append([[(1 if (W[t, s] >> i) & 1 else (P - 1 if P == 3 and (W[t, s] >> (16 + i)) & 1 else 0)) for i in range(9)]
                    for s in range(3)])
    return out


def census(Fw, R, S, tgt, maxs, label, offs, P=3, states=None, start_of=None):
    nz, M = masks_of(Fw)
    raw = Counter(); bad = 0; rep = {}
    for w in np.where((R == tgt) & (S <= maxs))[0]:
        if int(PC[nz[:tgt, :, w]].sum()) != int(S[w]):
            bad += 1
        key = (int(S[w]), tuple(sorted(int(x) for x in M[:tgt, w])))
        raw[key] += 1
        rep.setdefault(key, int(w))
    by = {}
    for (s, k), n in raw.items():
        ck = canon(list(k)); nm = NAME_OF.get(ck, "other")
        e = by.setdefault(str(s), Counter()); e[nm] += n
        if nm == "other":
            offs.append(dict(set=label, support=s, count=n, walk=rep[(s, k)], raw_key=list(k), canon_key=list(ck)))
            if states is not None and s <= VMAXS:          # coefficients only up to 139, bounded (council round 3)
                if len(states) >= VCAP and s > 138:       # the cap bounds the 139 rows only (code review loop W1 S1)
                    dropped[0] += 1
                    continue
                w0 = rep[(s, k)]
                states.append(dict(set=label, rank=tgt, support=s, walk=w0,
                                   start=None if start_of is None else start_of[w0],
                                   V=unpack_walk(Fw, rep[(s, k)], tgt, P)))
    return dict(states=int(sum(raw.values())), support_mismatch=bad, distinct_raw=len(raw),
                by_support={s: dict(c) for s, c in sorted(by.items())})


def main():
    src, out = sys.argv[1], sys.argv[2]
    tgt = int(sys.argv[3]) if len(sys.argv) > 3 else 23
    maxs = int(sys.argv[4]) if len(sys.argv) > 4 else 141
    starts = sys.argv[5] if len(sys.argv) > 5 else None
    P = int(sys.argv[6]) if len(sys.argv) > 6 else 3
    os.makedirs(out, exist_ok=True)
    Z = np.load(src)
    offs = []; states = []
    res = dict(source=src, tgt=tgt, max_support=maxs, walks=int(Z["Rk"].shape[0]), P=P)
    start_of = None
    if starts:
        names = [str(x) for x in np.load(starts)["NAME"]]
        start_of = [names[j] for j in Z["which"].tolist()]
    res["current"] = census(Z["F"], Z["Rk"], Z["Sp"], tgt, maxs, "current", offs, P, states, start_of)
    res["best"] = census(Z["BEST_F"], np.full(Z["BEST_S"].shape, tgt), Z["BEST_S"], tgt, maxs, "best", offs, P, states, start_of)
    if starts:
        SEEDS = {"smirnov139", "laneA139", "c235e139", "classD139"}   # the four 139 seeds, listed explicitly
        IMMOBILE = {"bilr_zfzt", "bilr_addtlone", "bilr_addtltwo"}    # above every cap of Block 1
        cat = np.array(["hks" if n.startswith("hks") and n[3:].isdigit() else ("seed139" if n in SEEDS else
                        ("immobile" if n in IMMOBILE else "named")) for n in names])[Z["which"]]
        B = Z["BEST_S"]; Rk = Z["Rk"]
        res["best_by_category"] = {c: dict(walks=int((cat == c).sum()),
                                           hist={str(s): int(n) for s, n in sorted(Counter(B[(cat == c) & (B < 1 << 30)].tolist()).items())[:12]},
                                           distinct_starts_reaching_139=int(len(set(Z["which"][(cat == c) & (B <= 139)].tolist()))),
                                           rank_hist={str(r): int(n) for r, n in sorted(Counter(Rk[cat == c].tolist()).items())})
                                   for c in ("seed139", "named", "immobile", "hks")}
    res["off_known_states_written"] = len(states); res["off_known_states_dropped_cap"] = dropped[0]
    json.dump(res, open(os.path.join(out, "census.json"), "w"), indent=1)
    json.dump(offs, open(os.path.join(out, "off_known.json"), "w"))
    with open(os.path.join(out, "off_known_states.jsonl"), "w") as f:
        for st in states:
            f.write(json.dumps(st) + "\n")
    print(json.dumps({k: res[k] for k in res if k in ("current", "best")}))


if __name__ == "__main__":
    main()
