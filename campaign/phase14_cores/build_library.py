"""build_library.py -- the library of Phase 14 (PREREG_phase14.md Section 1) from library_candidates.json (written by
collect_candidates.py).  Usage: python build_library.py library_candidates.json

Every candidate is a support pattern of 23 products (bit masks of the 27 coordinates).  Patterns are identified up to the
pattern maps of pattern_canon (sat_rebuild.canon_key); R's pattern and Smirnov's (shared by the four support-139 classes)
are excluded, as Phase 13 covers them; a pattern with two equal product supports is excluded (r14x requires distinct
supports).  The kept patterns are written as 0/1 scheme files library/L<nnn>.txt in order of support, then canonical key,
with library.json (name -> file) and library_index.json (support, sources, the source the file was written from (an exact
scheme where one exists), whether some source is an exact scheme, automorphisms, orbit representatives for k = 3 and 4)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase13_patterns"))
import r14x as X  # noqa: E402
SR = X.SR

cand = json.load(open(sys.argv[1]))
rows_of = lambda masks: [[(m >> c) & 1 for c in range(27)] for m in masks]
excl = {SR.canon_key(X.pattern(X.load_txt(X.SCHEMES["R"])))}
for n in ("Smirnov", "LaneA", "C235e", "ClassD"):
    excl.add(SR.canon_key(X.pattern(X.load_txt(os.path.join(X.P10, "states", n + ".txt")))))
src_rank = {"phase10_dump": 0, "hks": 1, "gpu_off_known": 2}   # a pattern file is written from an exact scheme when one exists
by = {}
skipped = {"known_pattern": 0, "equal_supports": 0, "support_above_145": 0, "mask_support_mismatch": 0}
for c in sorted(cand, key=lambda c: (c["support"], src_rank[c["source"].split(":")[0]], c["source"])):
    s = rows_of(c["masks"])
    if c["support"] > 145:
        skipped["support_above_145"] += 1
        continue
    if sum(bin(m).count("1") for m in c["masks"]) != c["support"]:
        skipped["mask_support_mismatch"] += 1
        continue
    if len(set(c["masks"])) != 23:
        skipped["equal_supports"] += 1
        continue
    k = SR.canon_key(X.pattern(s))
    if k in excl:
        skipped["known_pattern"] += 1
        continue
    e = by.setdefault(k, dict(support=c["support"], masks=c["masks"], sources=[], rep_source=c["source"], exact=False))
    e["sources"].append(c["source"])
    e["exact"] = e["exact"] or c.get("exact_scheme") is True
lib, idx = {}, []
os.makedirs(os.path.join(HERE, "library"), exist_ok=True)
for i, (k, e) in enumerate(sorted(by.items(), key=lambda kv: (kv[1]["support"], str(kv[0])))):
    name = "L%03d" % i
    s = rows_of(e["masks"])
    with open(os.path.join(HERE, "library", name + ".txt"), "w") as f:
        f.write("23\n" + "".join(" ".join(map(str, r)) + "\n" for r in s))
    perms = X.automorphisms_checked(s)
    lib[name] = name + ".txt"
    idx.append(dict(name=name, support=e["support"], sources=e["sources"][:20], n_sources=len(e["sources"]),
                    canon_sha=hashlib.sha256(str(k).encode()).hexdigest()[:16], automorphisms=len(perms),
                    reps_k3=len(SR.orbit_reps(3, perms)), reps_k4=len(SR.orbit_reps(4, perms)),
                    products_present=sum(1 for m in e["masks"] if m), file_from=e["rep_source"], exact_scheme_source=e["exact"]))
json.dump(lib, open(os.path.join(HERE, "library", "library.json"), "w"), indent=1)
json.dump(dict(skipped=skipped, candidates=len(cand), patterns=idx), open(os.path.join(HERE, "library", "library_index.json"), "w"), indent=1)
print(json.dumps(dict(candidates=len(cand), kept=len(idx), skipped=skipped,
                      by_support={s: sum(1 for x in idx if x["support"] == s) for s in sorted({x["support"] for x in idx})},
                      reps_k3=sum(x["reps_k3"] for x in idx), reps_k4=sum(x["reps_k4"] for x in idx))))
