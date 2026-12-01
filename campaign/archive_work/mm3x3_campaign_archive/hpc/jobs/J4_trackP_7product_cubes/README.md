# J4 — the six 7-product neighbourhoods of the 138 (support 137 within 7 products), cube-and-conquer, mod 3
Phase 3 track P: six structured 7-product rebuilds of the 138 at budget 137 are open; each splits into 511 cubes on the first freed product's
A-factor zero pattern (`cubes.jsonl`: the remaining cubes after removing the 44 already UNSAT in phase 3, listed in `cubes_done_phase3.jsonl`; `cases.json` has the six cases).  Measured: ~21 cubes/h on 3 cores with a 1,200 s wall and 30 of
74 cubes timing out → use a 4–12 h wall per cube: ≈ 3,066 × (0.5–12 h) ≤ 37,000 core-h worst case, embarrassingly parallel.
Tool: `common/ccworker.py` (reads cubes from a queue, writes JSONL; see its docstring) with `common/gf3lns_span.py`.  Gate: planted support-141
improvement recovered via its cube in 380 s (phase 3).  Outcome: all 3,066 UNSAT ⇒ the 138 is 7-product rigid at 137 mod 3 (a theorem over Z[1/2]);
any SAT ⇒ a 137 (10 points) — verify with tools/verify_scheme.py and then lift to Z[1/2] with hensel.py.
