# Handoff to the `sparse3x3` session (B2) from the parallel Lane B session (B1)

**Goal:** a 23-product 3×3 scheme with support ≤ 137. **Date:** 2026-10-05. Nobody knows whether one exists; this
kit spends your 8 cores only on regions neither session has covered, and automatically verifies anything found.

## 1. Why you can trust the inputs
B1 started from your exact starting point: your `docs/HANDOVER_2026-10-01.md`, data files and inherited Lane A code
are byte-identical to ours (`cmp`). Your engine reproduces here: your J3 seed 300026 hits at the same iteration
(107,418, support 139). All 111 of your campaign schemes were re-validated with independent code (all valid; three
literal classes 64/25/22; max factor size 3). Full B1 record: `laneB-sparse-3x3-matmul` (REPORT.md,
docs/COMPARISON_WITH_PARALLEL_SESSION.md).

## 2. Corrections to your report
1. **Your two "new 139 classes" are one class.** 139b is literally the mirror image of 139a.
2. **That class is a single flip of the 138**, not a deformation step: slots 1 and 2 of the 138 share the u-factor
   a₀₁, and u⊗[v₁⊗w₁ + v₂⊗w₂] = u⊗[(v₁−v₂)⊗w₁ + v₂⊗(w₁+w₂)] costs one extra nonzero. It lifts exactly (support 139).
   `classify.py` on your 111 files: 64 × the 138 and a single other family of 47 files.
3. `walk5s.c` checks the shape cap only on the moved entry's factor. In the W block of a self-mirror slot the mirrored
   partner lands in the same factor, so the cap can in principle be exceeded by one (none of your outputs does).
   `walk6s.c` (here) checks every factor touched by the whole orbit move.
4. The two "(5,133)" BP states at μ = 0.1 and 0.3 are different states; only the numbers coincide.

## 3. Already ruled out (do not repeat)
Exact results are mod 3 (they cover every rational scheme with no 3 in a denominator). "Shape law": every rebuilt
product has ≤ 3 nonzeros per factor (your discovery; true of every sparse scheme known, but not a theorem).

| Freed around the 138 (the 3 self-mirror products + mirrored pairs) | Result |
| --- | --- |
| any 1 pair, unrestricted (Lane A) | UNSAT, all 10 |
| any 2 pairs, mirror-symmetric, shape law | **UNSAT, all 45** |
| 5 backbone 2-pair choices, mirror-symmetric, no shape law | UNSAT |
| (18,21),(8,10),(12,20) and (14,16),(8,10),(12,20), mirror-symmetric, shape law | UNSAT, UNSAT |
| (18,21),(8,10),(12,20), symmetric, no shape law, split by self-mirror W pattern | 15/60 cases UNSAT |
| 2 pairs, **unrestricted**, shape law | UNSAT so far: (8,10)+(18,21), (12,20)+(14,16), (12,20)+(18,21); see `results_from_B1/un_k2_all.log` |
| 4 random products over GF(5) (sees 1/3 coefficients) | 13 sets, UNSAT |

| Walk evidence | Result |
| --- | --- |
| Your J1/J2: 6,000 shape-capped seeds at cap 137 | 0 hits |
| 565 mirror-compatible core orbits (B1), 287 scanned | only Smirnov's reaches residual 2; the 227 cores containing a non-disjoint double are dead (that double's two garbage cells are never cancelled, at any cap tried up to 200) |
| Best 10 rival mirror cores, with the shape cap | 0 hits; residuals worse than without the cap |
| Mod-7 symmetric walk, without / with the shape cap | 0/12 and 0/12 at cap 138 |
| Single-sided basis change, GL₃(𝔽₃) exhaustive | the 138 and 139 are strict local minima (+15 / +4) |

**Frozen backbone** (relevant to your residual-1–3 states): at cap 137 the symmetric walk on Smirnov's core fails on
the same identities in 4/5 seeds: (7,4,7) [self-mirror cell] + (6,1,3), (8,7,2); otherwise (6,7,5) + (3,0,3), (2,8,2).
The 138 cancels these cells with a 4 − 2 − 2 (½ + ½) pattern across slot 0 and pairs (18,21), (8,10), (12,20).

## 4. The plan, ranked (`./kit_run.sh 8` runs it all, resumably)
| # | Family | Jobs | What it settles | Est. (8 cores) |
| --- | --- | --- | --- | --- |
| 1 | **UNK2** | 45 | Exact, **no symmetry assumed**, shape law: a 137 differing from the 138 only in the self-mirror products + any 2 mirrored pairs? (Lane A ran these uncapped, >10 min each; results unknown to us.) | ~1 h |
| 2 | **NM1** | 1,201 | Walk screen of **non-mirror cores** (searched by no one): 1,200 random classes of perfect-pairing cores with 4 disjoint doubles, canonical under the full 1296-element group, plus Smirnov's as reference; 8 seeds each at cap 139 with your `walk4s` and the shape law. Calibrated here: reference core 10 hits in ~59 seeds (7 at support 138). | ~2–3 h |
| 3 | **SYMK3** | 120 | Exact, mirror-symmetric, shape law: self-mirror products + any 3 pairs (2 already UNSAT). | 3–5 h |
| 4 | **GF5** | 8 × 25 | Exact over GF(5), 4 random products: the 1/3-coefficient class mod-3 tools cannot see. | ~2 h |
| 5a | **FLIP** | 48 | Rank-24 "forced" flip-graph walk: plus transitions (rank 23→24) and reductions (24→23), Metropolis on support, mod 1,000,003 with flip multipliers ±1, ±2, ±½ (outputs convert exactly to dyadic rationals with `fp2json.py`). Starts: the 138, Smirnov 139, Laderman 153, the 139 flip class. B1 runs from the 138 (5 configs, ~1,770 detours): all return to 138. | ~3 h |
| 5b | **LADDER** | 3 | Exact minimum support in ⟨2,2,3⟩ r11, ⟨2,2,4⟩ r14, ⟨2,3,3⟩ r15 over GF(2), then whether GF(3) can go one below it (does a dyadic-type advantage exist in smaller formats?). ⟨2,2,2⟩: 36 over both fields (no advantage). ⟨2,2,3⟩: ≤ 48, minimum unknown (support-47 query undecided after >15 min here; optional `cubes.py` for a resumable case split, `xorfmt.py` for an XOR-native GF(2) encoding). | hours |
| 5c | **ZPAIRS** | 96 | Smirnov's 139 has 3 genuine deformation directions: can two coefficients vanish together in a real scheme (139 − 2 = 137)? 9,591 pairs, Levenberg–Marquardt from the scheme. A FINITE hit is a real support-≤137 scheme that still needs an exact rational point on its curve. | ~4 h |
| 5 | **UNK3** | 2 | Exact, unrestricted, shape law: the two backbone triples (12 h limit each). | long |

Subset: `./kit_run.sh 8 "UNK2 NM1"`. Preview the job list: `DRYRUN=1 ./kit_run.sh 8`.

**If NM1 finds a core whose hit is not the known 138** (`kit_collect.sh` lists it as a `FAMILY` with its cores):
it is a new family; run `./kit_followup.sh NM_xxxx 8` (200 seeds at cap 138, then 137). Of the regions left open by
the evidence above, this is the most promising route to a 137.

**If everything comes back UNSAT / empty:** rerun the most promising exact jobs without the shape law (unset
`MAXSHAPE`; roughly 10–20× slower), then non-perfect pairing (Laderman's 1 + 1 − 1 coverage) with `given`-mode planting.

## 4b. Navier–Stokes-inspired results from B1 (2026-10-05)
* **Deformation ends:** the 138's single genuine deformation degenerates at both ends; the gauge-optimal distortion τ*
  grows from 0.15 to about 2 at each end with no levelling off, so no torus gauge (diagonal sandwich + per-product
  scaling) tames either end (`curve.py`, `tau.py`). Genuine directions: 138: 1; 139 flip class: 1; Smirnov 139: 3; Laderman: 6.
* **Smirnov singles:** none of the 139 coefficients can be set to zero in a real scheme near the 139 (`zsolve.py`;
  positive control: a generic flip of the 138 returns to the 138 exactly).
* **Laderman admits no flips** (no two products share a proportional factor).
* Every local move from the 138 (walks, flips, deformation, rank-24 detours) returns to the 138.

## 5. Automatic verification
`./kit_collect.sh` (also run at the end of `kit_run.sh`) summarises every family, classifies all walk hits against
the 138's full symmetry orbit, and for every file with support ≤ 137 (`gf3shape_s13*`, `gf3bbsym_s13*`, `gf5lns_s13*`,
`out_nm/*nz13*`): lifts it (`gfplift.py`, PRIME 3 or 5), re-checks all 729 identities exactly over ℚ and reports the
**true** exact support, stages `mm3x3-submission/solution.json`, runs `validate_submission.py` (a strict checker written directly from the hill statement: one-file directory, exactly u/v/w, 1–40 rows of 9, integer / `[num, den]` encoding with positive denominator, |values| ≤ 10⁶, all 729 identities exact, rank and support), and runs `crosscheck_mm.py` and `crosscheck2.py`.
Walk outputs (`ofp/`) are converted to exact dyadic rationals by `fp2json.py` first (tested: the 138 and Smirnov's 139 round-trip exactly). Tested end-to-end with a decoy (the 138 under a support-137 file name): exact lift, true support 138 reported, all
crosschecks pass. Before any claim: novelty check against the literature and known collections (handover §6, §8).

## 6. Install
```bash
./install.sh /path/to/sparse3x3      # adds code/ and data/ files (never overwrites), kit_data/nonmirror_cores, results/from_B1
cd /path/to/sparse3x3 && make setup && cd work && ./kit_run.sh 8
```
`make setup` copies with `cp code/* data/* work/`, which fails on subdirectories; that is why the core files live in
`kit_data/` and `kit_run.sh` copies them into `work/` itself. Tested on a fresh copy of `sparse3x3` v1.0.

## 7. Files
`code/`: `gf3shape.py` (unrestricted exact solver: Lane A's encoding + optional shape cap + scaling-gauge fixing + lex
order of freed products; recovers the 138 at budget 138; k=1 UNSAT at 137 in 137 s uncapped / 8 s capped),
`gf3bbsym.py` (mirror-symmetric exact solver; optional pattern and shape cap), `walk6s.c`, `nonmirror_cores.py`,
`classify.py` + `fastorbit.py` (the 138's full 41,472-element orbit in 8.5 s; cached in `data/orbit138.sha1`),
`gfplns.py`, `validate_submission.py`, `audit.py`, `what139.py`, `verify_hits.py`, `t3.py`, `mirror.py`, `symgroup.py`, `kit_run.sh`,
`kit_collect.sh`, `kit_followup.sh`. `data/`: `symgroup.pkl`, `orbit138.sha1`, `pairs_k2.txt`, `pairs_k3.txt`,
`k3_patterns.txt`, `id_map.txt`, `ours138_mod5.txt`. `kit_data/nonmirror_cores/`: `NM_0000` (Smirnov reference) …
`NM_1200` + `index.txt`. `results_from_B1/`: B1 logs.

## 8. Scoring reminder (from the hill statement)
Scores are lexicographic: **rank first**, support only among equal ranks. Everything in this kit targets rank 23,
support ≤ 137 (the handover's goal). A valid rank-22 scheme would outrank any rank-23 support record; whether one
exists is the classical open problem (Laderman 1976), and extensive computer searches have not produced one. Neither
B1 nor B2 searched for rank 22.
