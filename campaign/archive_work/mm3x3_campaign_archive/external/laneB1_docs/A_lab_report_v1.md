# Lane B report: the hunt for a support-137 exact 3×3 matrix-multiplication scheme with 23 products

**Period covered:** 2026-10-01 to 2026-10-04 (four working days, one worker session, one CPU core).
**Outcome in one line:** no support-137 scheme was found by any method or in any coefficient class; the work
produced a set of exact (certified) negative results that localise where a 137 near the known 138 would have
to live and rule out every small mirror-symmetric rewiring tested so far, several structural laws, a
classification of mirror-compatible "cores", and a reusable toolbox.

This document records *everything* that was done, in order, including dead ends, bugs, environment
problems and judgement calls. Section 4 is the chronology; Section 5 groups the same material by theme with
exact numbers; Sections 6–9 list bugs, claims with their status, negative results and open items.

---

## 1. Problem statement and ground rules (inherited; see `inherited/HANDOVER.md`)

A scheme is 23 products. Product *t* computes `L_t(A) = Σ_i U[t][i]·A[i]`, `R_t(B) = Σ_j V[t][j]·B[j]`,
`M_t = L_t(A)·R_t(B)` (order kept, noncommutative-safe) and `C[row][col] = Σ_t W[t][3·col+row]·M_t`.

* A, B are **row-major** (index `3·row+col`); W is **column-major** (index `3·col+row`). Getting this wrong
  gives exactly 36 failing identities.
* Correctness means all **729 Brent identities hold exactly over ℚ**. Mod-p validity is only an intermediate.
* Score: rank first (23), then **support** = number of nonzero coefficients in U, V, W. Best known: **138**
  (`data/best138_solution.json`, coefficients ±1, ±2, ±4, ±8, ±½, ±¼, ±⅛). Smirnov 2013: 139 (±1). Target: ≤137.
* Standard for claiming a result (handover §6): valid mod p → lift (`inherited/gfplift.py`) → all 729
  identities exact over ℚ → `inherited/crosscheck_mm.py` and `crosscheck2.py` pass → coefficients within 10⁶ →
  check it is not a known scheme in disguise. **No candidate ever reached this stage in Lane B.**

Facts from the handover that this work builds on (handover §3): the reduction law (coefficients that are
units mod p reduce to a mod-p scheme with the same support); the 138's zero pattern is impossible mod 2; the
"planted core" (each of the 27 needed products `a_ij·b_jk·c_ki` computed by exactly one product in Smirnov's
139 and the 138: 19 slots compute one, 4 compute two); the 138 is exactly mirror-symmetric mod 3 under
Smirnov's order-2 transpose-type symmetry (`data/mirror_map.txt`, `data/pi.txt`); the parity law (the mirror
fixes 9 of 621 positions, all in self-mirror slots 0, 2, 22; the 138 has 4 nonzeros there; a symmetric 137
needs an odd count); the counting law (hits = 27 + 2·pairs + 3·triples; the 138 has 169 hits, 65 pairs and 4
three-way cancellations at cells (7,7,8), (6,4,4), (7,4,7), (6,7,5)); rigidity (each block is determined by the
other two; the 138 has one genuine zero-preserving deformation direction).

Lane B's assigned tasks (handover §7): (1) own ideas first; (2) other cores in the symmetric walk;
(3) mod-7 symmetric walk; (4) non-perfect-pairing designs. Seeds ≥ 10,000 for all walks.

---

## 2. Environment and operational constraints (these shaped everything)

* **Hardware:** one CPU core (`nproc` = 1, `/sys/fs/cgroup/cpu.max` = max, i.e. no quota to lift), 4 GB RAM,
  Ubuntu 24, Python 3 with numpy/scipy/sympy; `python-sat` (CaDiCaL 1.5.3) installed by hand. `ortools` and
  `pycryptosat` were **not** installed (single core; CP-SAT not needed for the chosen experiments).
* **Tool-call limit:** each shell command is killed after 300 s. All long jobs were run detached.
* **Detachment:** plain `nohup cmd &` jobs die when the tool call ends. `(setsid nohup cmd > log 2>&1 < /dev/null &)`
  survives *between tool calls within a turn*.
* **Idle kill:** every process (including `setsid` ones) is killed when the worker's turn ends and the workspace
  idles. Consequence: **compute happens only while the worker is actively polling** (~5 min per poll, ~8–12 polls
  per turn). Every long job had to be made resumable with an append-only log that is checked before each unit
  of work (`scripts/resid_scan.sh`, `scripts/screen_p.sh`, `scripts/k3cases.sh`).
* **One exception observed:** a file `cores/orderAll3.txt` (32 core paths) was created in the workspace on
  2026-10-02 at 16:08, not by this worker, and `resid_scan.sh` was found on 2026-10-03 pointing at it; 34 extra
  scan lines had appeared in `resid_scan.log` in the meantime, produced with the unchanged `walk6` binary and the
  same procedure. They were kept as data; the script was reset to this worker's list.
* **Self-inflicted incident:** `pkill -f "seq 1 100"` killed the worker's own shell (the pattern matched the
  command line), exactly pitfall #1 of the handover. Replaced everywhere by
  `ps -eo pid,args | awk '/pat/ && !/awk/{print $1}' | xargs -r kill`.
* **SAT interruption:** `pysat`'s CaDiCaL binding does not support `interrupt()`, so per-case time limits had to be
  enforced with the external `timeout` command (first attempt with `signal.alarm`, second with
  `threading.Timer`, both silently ineffective).
* **Modifying a running bash script** (`screen_p.sh`) while it executed was avoided after one risky edit by always
  killing and relaunching (all scripts are resumable, so nothing was lost).

---

## 3. Deliverables (what is in this repository)

| Path | Content |
| --- | --- |
| `src/` | All new Lane B code (Python + one C program), documented in `README.md` |
| `scripts/` | Resumable job scripts used here, plus `run_parallel.sh` for a multi-core machine |
| `inherited/` | The Lane A toolbox exactly as received (walk3/4/5, gf3lns, gf3target, gfplift, crosschecks, …) and `HANDOVER.md` |
| `data/` | Known schemes, the 138 in exact and mod-3/5/7 form, mirror/cyclic orbit maps, Smirnov's core, the 565+44+40 core files with indices |
| `results/logs/` | Every experiment log verbatim |
| `results/schemes/` | Scheme files written by exact solvers (all support 138, calibration outputs) |
| `results/calibration/` | Walk outputs that reproduced the 138 (all equal to the known 138 up to the tensor symmetry group; see §5.1) and one dumped cyclic state |
| `docs/LAB_NOTEBOOK.md` | The raw, time-ordered lab notebook kept during the work |

---

## 4. Chronology

### Day 1 — 2026-10-01 (Thursday)

**04:xx–05:xx. Setup and calibration.**
* Read `HANDOVER.md`, all data files, and the inherited code (`walk5.c`, `gfplift.py`, `gf3lns.py`, `gf3target.py`,
  `walk4.c`). Set up `/home/user/work/lab` with code + data; compiled `walk3`, `walk4`, `walk5`, `flip3` with
  `gcc -O3 -march=native`.
* Calibration 1 (exact lift): `PRIME=3 python3 gfplift.py ours138_mod3.txt` → "rank 23, mod-3 support 138, valid
  mod 3: True; Hensel + rational reconstruction; coefficients ±1, ±2, ±4, ±8, ±½, ±¼, ±⅛; exact support 138". ✔
* Calibration 2 (symmetric walk): `./walk5 smirnov_core.txt ones 138 11 20 400000 600000 1.5 out_cal` → hits on
  seeds 13 (iteration 976,086), 15 (35,618), 18 (108,217), 19 (61,389); 4/10, all support 138. Handover expected
  ~4. ✔ About 10 s per seed on this core.
* Decoded the mirror map (`src/mirror.py`): it swaps the U and V blocks with index maps
  `eU2V = [6,3,0,8,5,2,7,4,1]`, `eV2U = [2,8,5,1,7,4,0,6,3]`, maps W to itself by `eW = [0,6,3,2,8,5,1,7,4]`,
  is an involution, and fixes exactly the 9 positions 18, 23, 25, 72, 77, 79, 612, 617, 619 (W entries e ∈ {0,5,7}
  of slots 0, 2, 22). As matrices: A-entry (r,c) ↦ B-entry (2−c, τ(r)) with τ = (0)(1 2); i.e. a transpose
  composed with row/column permutations.

**05:xx. Own ideas written down (handover §9), before using the inherited methods** (honestly noted that §4 had
already been read). Five ideas, recorded in `docs/LAB_NOTEBOOK.md` §1:
* **B1** sparsify over the sandwich orbit (basis change): single-sided GL₃(𝔽₃) sweep, then hill-climb over
  elementary rational transforms;
* **B2** shape-histogram targets from the counting law;
* **B3** cyclic (order-3) symmetry mod 3 instead of the order-2 mirror;
* **B4** two-block search with the third block solved exactly (rigidity as a solver);
* **B5** non-perfect pairing / fractional cores, with mirror compatibility derived first.

**05:xx–06:xx. B1(a) executed and settled (negative, exact).** Wrote `src/t3.py` (tensor, identities, sandwich
action `(U,V,W) ↦ (P⁻ᵀUQᵀ, Q⁻ᵀVRᵀ, PWR⁻¹)`, validated on a random exact rational transform: identities still hold,
support 406; and mod 3: the unit upper-triangular P = I + E₀₁ applied to the 138 keeps all identities, support 163). `src/b1_sweep.py`: all 11,232 elements of GL₃(𝔽₃) applied on each side (P, Q, R
separately) to the 138 (mod 3) and Smirnov's 139.
* 138: minimum 138 reached only by the 48 monomial matrices on each side; next-lowest supports 153 (P), 154 (Q),
  153 (R); distribution e.g. P-side {138:48, 153:48, 154:48, 155:48, 156:48, 157:48, …}.
* 139: minimum 139 (48 monomials each side); next-lowest 148 (P), 148 (Q), 143 (R).
* Conclusion: both schemes are steep local minima of support within their sandwich orbits (penalty ≥15 for the
  138, ≥4 for the 139 for any non-monomial single-sided transform). Multi-sided search deprioritised.

**B2 executed (`src/b2_shapes.py`, output `results/logs/results_b2_shapes.txt`).**
* 138: 169 hits; shape histogram (|u|,|v|,|w|): (3,3,1)×3, (1,1,2)×3, (3,2,2)×3, (2,3,2)×3, (3,1,2)×3, (1,3,2)×3,
  (1,2,2)×2, (2,1,2)×2, (2,2,3)×1; sum-of-sizes histogram {4:3, 5:4, 6:6, 7:10}; block supports |U|+|V| = 94,
  |W| = 44 (19 slots have |w| = 2, 3 have |w| = 1, 1 has |w| = 3); unwanted-cell multiplicities {2:65, 3:4};
  each needed cell covered by exactly one slot; 19 slots compute one needed cell, 4 compute two.
* Smirnov 139: 163 hits; sum-of-sizes {4:2, 5:6, 6:6, 7:7, 8:2}; unwanted multiplicities {2:68}.
* Laderman 153: 219 hits; shapes (2,2,2)×8, (1,1,1)×5, (3,3,3)×4, (7,1,1)×2, (1,7,1)×2, (1,1,7)×2;
  **4 needed cells covered by 3 slots each (1+1−1)** — Laderman already uses non-perfect pairing; the "each needed
  product computed once" property is a habit of the sparse schemes, not a theorem.
* No lower bound separating 137 from 138 came out of this; B2 was used only as structural information.

**06:xx. Mirror-compatible core enumeration (Lane B task 2).**
* Needed cells are exactly the triples (i,j,k) ∈ {0,1,2}³ via cell = (3i+j, 3j+k, 3k+i). The mirror acts on
  triples as (i,j,k) ↦ (f(k), 2−j, f(i)) with f = (0)(1 2); it fixes 3 triples ((0,1,0), (1,1,2), (2,1,1)) and pairs
  the other 24 into 12 pairs.
* The permutation symmetry group of ⟨3,3,3⟩ on triples (S₃ ≀ S₃, order **1296**) was generated (`src/cores.py`);
  the centraliser of the mirror in it has order **24**, with orbits of sizes 3, 6, 3 on the 12 cell-pairs.
* Smirnov's core structure ("structure A"): 3 fixed cells singly in the 3 self-mirror slots; 8 cell-pairs singly in
  8 slot-pairs; 2 slot-pairs each holding 2 cell-pairs ("doubles"). A double {c,d} can be combined two ways
  ({c,d} vs {c,σd}); its planting cost is the number of planted cells (4 if the two cells share an index, else 8).
* First count (ignoring the two combination ways): 1,485 cores → 152 orbits. Corrected count (`src/cores2.py`):
  132 doubles, **5,940 cores → 565 orbits**; by double cost: (4,4): 33, (4,8): 194, (8,8): 338. Smirnov's core is
  orbit `A_419` (cost 8+8, doubles ((0,0,0),(1,1,1)) and ((0,0,2),(1,2,1)) in triple notation). Core files
  `data/cores/A_000..A_564.txt` (format `t s e v`), index `data/cores/index.txt`.
* All 565 files validated: mirror-closed, exactly 27 needed cells covered once, 23 nonempty slots.
* Pipeline calibration: `walk5 cores/A_419.txt ones 138 11 20 …` → hits on seeds 13 (iteration 66,364), 19 (202,597), 20 (25,720); 3/10, all support 138. ✔

**06:xx. First screen attempt and the discovery of the process-kill behaviour.** Launched a screen of all 565
cores at cap 140 (3 seeds × 400k iterations) with `nohup &`; it died after 2 cores when the tool call ended.
Tested `setsid`; it survives between tool calls. Also the `pkill -f` self-kill incident happened here.

**06:xx–07:xx. `walk6.c` (symmetric walk generalised to any prime p and any orbit map).** Moves are evaluated
exactly by applying the whole orbit and reverting (as read from `walk5.c`, walk5 evaluates the mirrored position's
effect without applying the first change, i.e. approximately; walk6 is exact at the cost of two extra updates).
Calibration: `walk6 3 smirnov_core.txt ones mirror_map.txt 138 11 16 400000 600000 1.5` → hits on seeds 13
(945,258) and 16 (13,940), 2/6, both lift exactly to the 138. ✔

**Power check of screen settings** (`walk6 3 cores/A_419.txt … 140 10000 10009 150000 250000`): hits on seeds
10007 (21,092) and 10008 (327,825) → 2/10 at cap 140 with 400k iterations. This showed the screen would have
modest power per core.

**Cyclic symmetry (B3) built.** The Z₃ symmetry of ⟨3,3,3⟩ is `(U,V,W) ↦ (V,W,U)` with **no index remapping**
(checked algebraically: Σ e_{3j+k}⊗e_{3k+i}⊗e_{3i+j} = T after relabelling). A cyclic-symmetric 23-scheme has 2
fixed slots (u = v = w) and 7 slot-orbits, so **support ≡ 0 (mod 3)**: 138 or 135, never 137. Fixed triples
(0,0,0), (1,1,1), (2,2,2); 8 cell-orbits; centraliser of the cyclic map in the 1296-group has order 18;
252 cores → **44 orbits** (`data/cores/C_*.txt`, `data/cyc_map.txt`, cost 4: 11, cost 8: 33).
* `walk6 3 cores/C_000.txt ones cyc_map.txt 156 10000 10005 300000 500000` → 0/6 (best residual 6).
* Cap 180 on C_000, C_011, C_020, C_035, 4 seeds each (`cyc_cal.log`) → 0 hits.

**Mod-3 reductions and lifts for the mod-7 task.** The exact 138 reduces mod 5, 7, 11 with full support 138
(`data/ours138_mod5.txt`, `ours138_mod7.txt`); `PRIME=7 gfplift.py` on the mod-7 reduction recovers the exact 138.
So a mod-7 walk has a clean calibration target.

**07:xx. Core screen relaunched** at cap 139, 8 seeds × 200k iterations (`screenA139.log`, first version): all of
A_000–A_011 0 hits. Later shown to be *underpowered* (see below); these lines were discarded.

### Day 2 — 2026-10-02 (Friday)

**Jobs found dead at the start of the turn** (idle kill). This became the routine.

**Master queue (`scripts/queueM.sh`):** mod-7 calibration → structure-S screen → cyclic p=5 → core screen.
* **Mod-7 symmetric walk (task 3):** `walk6 7 smirnov_core.txt ones mirror_map.txt 138 10000 10011 400000 600000`
  → **0/12** (`mod7_cal.log`). Mod 3 with the same settings gives ~30%. The method cannot even recover the 138,
  which is valid mod 7 with full support. Judged too weak over GF(7), as plain mod 5 had been; not pursued.
* **Structure S (task 4, mirror-compatible non-perfect pairing; `src/cores_S.py`):** the 3 mirror-fixed needed
  cells are placed in mirrored slot-pairs with planted value 2 on the W entry (2+2 ≡ 1 mod 3, i.e. ½+½ after
  lifting); the 3 self-mirror slots hold {c, σc} doubles; the remaining 9 cell-pairs go to 7 slot-pairs
  {2,2,1⁵}. 40 random cores sampled (`data/cores/S_*.txt`, plant mode `given`). Validation of S_000: all 27
  needed cells at coefficient 1, 26 garbage cells, 86 planted nonzeros, no empty slot. Screen at cap 144,
  3 seeds × 1M: **S_000–S_009 all 0 hits**; cut after 10 to save compute. Inconclusive (26 garbage cells vs
  Smirnov's 12; cap 144 may be too tight).
* **Cyclic at p=5, cap 150, 3 seeds × 1M:** C_000, C_001: 0 hits (`cycP5_150.log`); interrupted by the idle kill.

**Discovery that short runs have no power.** Reference core A_419 at cap 141 with 3 seeds × 200k iterations: 0/3.
Hit times in calibrations were heavy-tailed (13,940 to 976,086 iterations; median ≈ 70k) but the full
~1M-iteration run is needed. All subsequent walk runs used 400k+600k iterations. **Earlier 8×200k screen lines
discarded.**

**Discovery that uncapped walks do not converge.** With cap 621 (no cap), Smirnov's core + mirror reaches only
residual 54 in 50k iterations; cyclic cores reach 6–18. The cap is what makes the method work. This retroactively
invalidated the "cyclic walk fails uncapped" reading from Day 1.

**Cyclic diagnostics (bug hunt that found no bug).** `DUMP=1` added to `walk6` to print the violated identities.
Cyclic at cap 621: the C count (18) once disagreed with a Python recount (9) because the dumped state was from a
different run; reproducing the exact run gave agreement (18 = 18) with cells (0,0,0), (4,4,4), (8,8,8) violated
because the two fixed slots' free entries had drifted to u₀ = −1 and +1 (cancelling). **Algebraic finding:**
mod 3, a cyclic orbit contributes `3·u_e v_e w_e ≡ 0` to each diagonal cell (e,e,e), so the diagonal must be
produced entirely by the 2 fixed slots; cyclic schemes should be probed at p = 5 or 7. Uncapped p=5 and p=7
runs: residual 9 and 24 (not informative, per the previous paragraph).

**Core screen at proper power** (`scripts/queueA.sh`, cap 139, 3 seeds × 1M, ~100 s per core):
`A_419 REF hits 1 minnz 138` (1/3). Then A_000–A_032 (the whole (4,4) class) and a random sample of the rest:
A_053, A_324, A_055, A_237, A_325, A_426, A_542, A_208, A_201, A_564 — **all 0 hits** (43 cores plus the reference). Viability check at
cap 144 (`v144.log`): A_419, A_000, A_324, A_542 all 0/3 — showing the per-seed hit rate is low and noisy even
for the reference, so the 3-seed screen is informative only in aggregate.

### Day 3 — 2026-10-03 (Saturday)

**Residual scan — a graded score.** One capped seed's *best residual* (minimum number of violated identities
reached) turned out to be a cheap ranking diagnostic (originally called a "distance-to-feasibility score"; see the
addendum: violated-identity counts are not a distance, and the score is informative only with a dump of the stuck
identities) (`scripts/resid.sh`, then
`scripts/resid_scan.sh`, ~25–35 s per core): A_419 → **2**; A_000, A_010, A_324, A_237, A_208, A_201 → 8; A_053 → 4;
A_055 → 9; A_426 → 10; A_325, A_542 → 11. The scan was then run over all cores in a shuffled order
(`cores/orderA.txt`), later restricted to the (8,8) class (`order88.txt`) and then to non-matching (8,8) cores
(`order_nm.txt`).

**Deep dive on low-residual cores** (`deep139.log`, 10 seeds × 1M at cap 139): A_053 0/10 (resid 4), A_059 0/10
(4), A_151 0/10 (4), A_271 0/10 (8). A_149 and A_311 were queued but cancelled.

**Deterministic obstruction found.** `walk6` modified to record the violated identities of the *best* state.
For A_053 **every seed** (3 tested, later also caps 160 and 200) leaves exactly the same four identities
violated: (0,0,3), (0,1,0), (2,6,2), (8,6,0). The first two are the garbage cells of A_053's cost-4 double
(u = {a₀₀}, v = {b₀₀, b₀₁}, w = {C₀₀, C₀₁}: a₀₀b₀₀ → C₀₁ and a₀₀b₀₁ → C₀₀); the other two are their mirror images.
This explains the scan arithmetic exactly: every (4,4) core floors at 8 = 2 × 4, every (4,8) core at 4.
**Empirical law: cost-4 doubles are dead under the mirror**; 227 of the 565 cores are ruled out by it.
For (8,8) cores (A_271, A_311, A_324) the failing sets vary by seed and include needed cells — ordinary search
hardness — though A_271 also keeps stuck garbage cells (a₀₁b₀₀ → C₀₀/C₀₁) of its first double.

**Matching-garbage rule.** A double {(i,j,k),(i′,j′,k′)} with j = j′ produces a genuine product a_ij·b_jk′ routed to
the wrong C-entry ("matching garbage"). Across the scan: cores whose two doubles both produce matching garbage
floor at **exactly 8** (27/27); mixed ones at ≥4; Smirnov's doubles produce only non-matching garbage.
**Necessary but not sufficient**: 189 non-matching cores scanned have floors 2 (Smirnov), 4 (×3), 5 (×3),
6 (×14), 7 (×2), 8 (×54), 9 (×23), 10 (×61), 11 (×16), 12 (×12). A_528 (8,8, residual 4): stuck cells
(0,1,1), (3,0,3) and mirrors = matching garbage of its first double (a₀₀b₀₁ → C₁₀, a₁₀b₀₀ → C₀₁). A_545
(8,8, residual 4): stuck cells are the *needed* cells of its second double, (2,7,3), (6,2,8), and their mirrors
(5,7,4), (6,0,2) — always double-covered in the best state; a different deterministic floor. A_538: residual 6,
cells vary.

**Exact symmetric global SAT (`src/symsat3.py`).** Whole-scheme mod-3 SAT with the mirror imposed (variables only
on orbit representatives, weighted cardinality: self-mirror positions weigh 1, pairs weigh 2), planted core,
budget. Smirnov's core at budget 138: 187,461 vars / 658,329 clauses, **no answer in ~25 shared-CPU minutes**
(killed by the idle reset). A_053 with no budget (to make the cost-4 obstruction a theorem): 120,807 vars /
524,675 clauses, **no answer in ~25 min**, killed twice by idle resets. Status: unfinished, needs a machine that
stays up (jobs 3–4 in `scripts/run_parallel.sh`).

**Request to broaden (user, 2026-10-03):** "don't be stuck with Smirnov; explore SDP, graph theory, information
theory, lattices, physics". Response, in order of what produced results:

* **Physics — frozen backbone (actionable).** Dumping the best-state violated identities of the *symmetric walk
  at cap 137* on Smirnov's core: 4 of 5 seeds fail on exactly {(7,4,7), (6,1,3), (8,7,2)} ("backbone A": one
  self-mirror cell plus a mirror pair); 1 seed on {(6,7,5), (3,0,3), (2,8,2)} ("backbone B"). The two triples are
  **not** equivalent under the mirror's centraliser (orbit of A has size 12 and does not contain B;
  `src/symgroup.py`, full tensor symmetry group on cells of order 1296 rebuilt with block permutations).
  In the exact 138: (7,4,7) gets 4 (slot 0) − 2 (slot 18) − 2 (slot 21); (6,1,3) gets 4 (slot 10) − 4 (slot 12);
  (8,7,2) gets 4 (slot 8) − 4 (slot 20); (6,7,5) gets −2 (14) − 2 (16) + 4 (22); (3,0,3) gets −¼ (10) + ¼ (12);
  (2,8,2) gets −1 (8) + 1 (20). Slot pairs: 18↔21, 8↔10, 12↔20, 14↔16. **Honesty note:** the two self-mirror
  backbone cells (7,4,7) and (6,7,5) are exactly the two self-mirror *triple* cells already listed in handover
  fact 7; the walk rediscovered them independently as the frozen set at 137. What is new is the independent
  confirmation, the extra mirror pairs (8,10) and (12,20) attached to each backbone, and the exact follow-ups.
  The self-mirror backbone cell sits on W-position 7, one of the three positions the parity law says must change.
* **Backbone-guided exact instances (`src/gf3bb.py`, unrestricted mod-3 SAT):** self-mirror slots + pairs
  {(18,21),(8,10),(12,20)} (9 freed products, budget 59 for them): ran >35 min alone, undecided; 7-product k=2
  version >20 min, undecided. Both killed by idle resets, repeatedly.
* **GF(5) exact neighbourhood solver (`src/gfplns.py`)** — the first exact test of the "thirds" coefficient class
  (mod 5, 1/3 ≡ 2; every mod-3 tool is blind to schemes with a 3 in a denominator). One-hot values, one-hot product
  values, mod-p counters. Bug on first run (zero-indicator clauses inverted → budget-138 calibration UNSAT);
  fixed; calibration: m=2 at budget 138 → SAT (recovers the 138) for sets [4,18] and [2,8]; m=2 at 137 → UNSAT
  in 0 s. Campaign m=4, budget 137, random 4-product sets (`gf5_m4_137.log`, `gf5_m4_137b.log`):
  [14,16,17,18], [5,6,15,16], [8,15,16,21], [4,11,12,21], [0,8,11,15], [14,19,20,22], [0,7,17,21], [4,11,14,19],
  [1,5,6,10], [2,6,16,18], [2,10,12,21], [0,1,16,21], [2,7,13,14] — **13 trials, all UNSAT** (3–25 min each on the
  shared core).
* **SDP/SOS, graph theory, information theory, lattices:** assessed (Section 5.13); no new computational lever.

**Multi-core bundle (`scripts/run_parallel.sh`)** written because the single core could not carry the queue:
backbone exact instances, 8 GF(5) campaigns, the two global symmetric SATs, the residual scan in 4 chunks,
cyclic p=5 at cap 150, backbone statistics over 40 seeds.

**Symmetric exact neighbourhood solver (`src/gf3bbsym.py`).** The mod-3 neighbourhood SAT with the mirror
imposed on the freed products (mirrored positions equal), the natural exact question since the backbone came
from the symmetric walk. Calibration: k=1 ({(18,21)}) at 138 → SAT in 1 s; at 137 → UNSAT in 3 s. Results at
budget 137, self-mirror slots + two pairs:

| freed pairs | result | time |
| --- | --- | --- |
| (18,21), (8,10) | UNSAT | 186 s |
| (18,21), (12,20) | UNSAT | 178 s |
| (8,10), (12,20) | UNSAT | 215 s (rerun: 203 s) |
| (14,16), (8,10) | UNSAT | 141 s |
| (14,16), (12,20) | UNSAT | 218 s |

The k=3 symmetric instance (all three backbone-A pairs) did not finish at budget 138 in 280 s and at budget 137
within a turn.

### Day 4 — 2026-10-04 (Sunday)

**Case split of the k=3 symmetric instance (`scripts/k3cases.sh`).** Branch on which of the 9 self-mirror W
positions (W e ∈ {0,5,7} of slots 0, 2, 22, in that order) are nonzero, odd popcount by the parity law: 256
cases, each a set of 9 unit clauses. Verified: the 138's own pattern `001101010` is SAT at budget 138 and the
neighbour `001101011` is UNSAT at 138. Reduced to **60 canonical cases** because the three freed self-mirror slots
are interchangeable (sort the three 3-bit blocks; `data/k3_patterns.txt`). Added **lexicographic symmetry
breaking** to `gf3bbsym.py` (the three freed pairs are interchangeable → lex order on pair representatives; freed
self-mirror slots with identical pattern blocks → lex order), validated (138 SAT at 138 in 5–6 s with and without
a pattern; k=1 137 UNSAT in 5 s). Per-case time limit: 240 s first (too short: timeouts dominated), then 900 s. A speed check of the
lex-breaking version on a known k=2 instance (186 s before) did not finish within 280 s on the shared core, so
the gain could not be measured; the constraints are sound and were kept.

Results (`results/logs/k3cases_A.log`): **15 UNSAT, 2 TIMEOUT (900 s), 0 SAT**:
`000000001 000000010 000000100 000000111 000001101 000010011 000010110 000100101 000100110 001001001 001001010
001010010 001100100 010010010 010010100` UNSAT; `001001100`, `001010100` TIMEOUT. 43 cases not yet run.
Cases decide in 1–15 min each; roughly 3–4 per turn on this machine.

**Residual scan final state:** 287/565 cores scanned (all 33 of class (4,4), 19 of 113 (4,8), 9 of 81 (8,4), 226 of 338 (8,8));
histogram {2:1, 4:7, 5:4, 6:16, 7:3, 8:123, 9:27, 10:76, 11:17, 12:13}; cores at ≤5: A_419 (2), A_053, A_059,
A_151, A_246, A_528, A_538, A_545 (4), A_271, A_304, A_322, A_364 (5).

**This report and the publishable repository were produced on request.**

---

## 5. Results by theme

### 5.1 Calibrations (all passed)
* `gfplift` PRIME=3 and PRIME=7 recover the exact 138 from its mod-3 and mod-7 reductions.
* `walk5`, Smirnov core, cap 138, seeds 11–20: 4/10 (13, 15, 18, 19). `walk5` on core A_419 (Smirnov's up to
  symmetry): 3/10 (13, 19, 20). `walk6` p=3 + mirror: 2/6 (13, 16). Power check cap 140: 2/10. All 12 hit files
  are valid mod 3, support 138, lift exactly, and **are the known 138 up to the tensor symmetry group**
  (verified during the final review with `symgroup.pkl`: 6 are literally identical after slot sorting and the
  per-slot sign gauge; the other 6 — from the relabelled core A_419 and the cap-139/140 runs — lie in the 138's
  orbit under the 1296 permutation symmetries × diagonal sign changes, an orbit of 41,472 canonical forms).
  Before this check the statement "every hit is the same 138" had been taken from the handover untested.
  Files in `results/calibration/`.
* `gfplns` p=5: m=2 at 138 SAT (recovers the 138), m=2 at 137 UNSAT.
* `gf3bbsym`: k=1 at 138 SAT (1 s), at 137 UNSAT (3 s); pattern mechanism verified on the 138's own pattern.

### 5.2 Own ideas (B1–B5): what became of each
* **B1** (basis change): executed exactly, negative (§5.3).
* **B2** (shape targets): executed as analysis; produced the Laderman non-perfect-pairing observation and the
  block-support asymmetry of the 138; no target derived.
* **B3** (cyclic symmetry): built; two laws (support ≡ 0 mod 3; mod-3 diagonal pathology); 44 cores; walks at
  caps 150–180 (mod 3) and 150 (mod 5) found nothing; inconclusive because the walk is weak in this world.
* **B4** (two-block search with exact third block): not implemented (judged no better than the capped walk).
* **B5** (fractional cores): became structure S (§5.9) and, unexpectedly, reappeared as the 4−2−2 cancellation
  motif in the backbone analysis (§5.11).

### 5.3 Basis change cannot sparsify (exact, mod 3)
See Day 1. Script `src/b1_sweep.py`. The sandwich action was validated by exact rational identity checks before
use. Note the asymmetry: for the 139 the R-side is softest (143), for the 138 all sides are ≥153.

### 5.4 Structure of the 138, 139 and Laderman
Numbers in Day 1 / `results/logs/results_b2_shapes.txt`. Two facts used later: Laderman's 1+1−1 coverage of four
needed cells; the 138's W block is light (44) and its U, V blocks heavy (94).

### 5.5 The mirror, the needed-cell triples, and the symmetry group
* Mirror on positions: U↔V with `eU2V`, `eV2U`; W by `eW`; fixed positions 18, 23, 25, 72, 77, 79, 612, 617, 619.
* Needed cells = triples; mirror on triples (i,j,k) ↦ (f(k), 2−j, f(i)), f = (0)(1 2); fixed triples (0,1,0),
  (1,1,2), (2,1,1) whose W-indices are 0, 7, 5 — exactly the self-mirror W positions.
* Group of order 1296 (S₃³ ⋊ S₃, realised both as permutations of triples and as block permutations × index
  permutations on all 729 cells); centraliser of the mirror: 24; of the cyclic map: 18.

### 5.6 Mirror-compatible cores: enumeration, screen, scan, obstructions
* 565 structure-A orbits (5,940 cores); classes (4,4): 33, (4,8): 194 (113 + 81 counted as (8,4) in the index),
  (8,8): 338. Smirnov = A_419.
* Hit screen at cap 139 (3 seeds × 1M): 43 cores (all 33 of class (4,4) plus 10 random others), only the reference A_419 hits (1/3). Underpowered 8×200k screen discarded.
* Residual scan: 287 cores; only A_419 at 2.
* Obstructions: cost-4 doubles dead (deterministic, cap-independent up to cap 200); matching-garbage rule
  (necessary, not sufficient); A_545-type floor (needed cells of a double always double-covered).
* Deep dives: A_053, A_059, A_151, A_271 — 0/10 each at cap 139.
* **Verdict:** Smirnov's core is exceptionally well placed under the mirror and, among the scanned cores, unique
  at its residual level. 278 cores remain unscanned (166 of classes (4,8)/(8,4), which the cost-4 law predicts
  dead, and 112 of class (8,8)).

### 5.7 Cyclic symmetry
Laws: support ≡ 0 (mod 3); orbits contribute 0 to diagonal cells mod 3. Cores: 44 orbits. Tests: mod 3 cap 156
(C_000, 6 seeds, 0), cap 180 (C_000, C_011, C_020, C_035, 4 seeds each, 0); p=5 cap 150 (C_000, C_001, 3 seeds, 0).
Laderman is *not* cyclic under the plain block rotation in the given basis (only slot 22 maps to itself), so no
known test object was available. Inconclusive.

### 5.8 Mod-7 symmetric walk: negative
0/12 at cap 138 on Smirnov's core (the 138 is a valid mod-7 scheme with full support). Dropped.

### 5.9 Structure S (mirror-compatible ½+½ non-perfect pairing): inconclusive
Construction verified (27 needed cells at coefficient exactly 1, 26 garbage cells). 10 of 40 sampled cores at
cap 144: 0 hits. Not tested at a looser cap.

### 5.10 Exact symmetric global SAT: unfinished
Two instances (Smirnov core at budget 138; A_053 with no budget) never returned within the ~25 min they were
given before idle resets. Included in the multi-core bundle.

### 5.11 Frozen backbone at 137 and the exact follow-ups
Backbone A = {(7,4,7), (6,1,3), (8,7,2)} ↔ slot 0 + pairs (18,21), (8,10), (12,20); backbone B = {(6,7,5), (3,0,3),
(2,8,2)} ↔ slot 22 + pairs (14,16), (8,10), (12,20). Relation to handover fact 7 stated above. Exact results:
all five k=2 symmetric neighbourhoods UNSAT (table above); k=3 symmetric split 15/60 UNSAT, 2 timeouts, 0 SAT;
unrestricted k=2/k=3 instances undecided (>20 / >35 min). Note the relation to Lane A's work: Lane A proved all
10 unrestricted k=1 instances UNSAT and was running the 45 unrestricted k=2 instances; the symmetric results here
are a restriction (mirror imposed) of five of those 45, obtained in minutes rather than >10 minutes each.

### 5.12 GF(5) exact neighbourhoods (the "thirds" class)
13 random 4-product neighbourhoods of the 138 at budget 137 mod 5: all UNSAT. Every mod-3 result is blind to
schemes with a 3 in a denominator; these are the first exact statements about that class near the 138.

### 5.13 Assessment of the other fields requested
* **SDP / sums of squares.** The constraint set is 729 cubic equations in 621 unknowns; a full Lasserre
  hierarchy is out of reach. The realistic use is certifying infeasibility *over the reals* of a small freed
  neighbourhood (the real analogue of the mod-3 SAT), which matters precisely for schemes with thirds. Not
  attempted. L1/LP relaxations give nothing: W is uniquely determined by (U,V), so there is no convex subproblem
  with freedom, and the pure covering LP bound is 27 (one all-ones product covers every needed cell); the cost is
  cancellation, not coverage.
* **Graph theory.** Needed cells are the 27 triangles of K₃,₃,₃; a product is a box S_u × S_v × S_w of edges;
  support is the sum of box side-sizes; garbage must cancel. Clean language (it describes the dead cost-4 doubles:
  a box containing a triangle's edge pair a_ij·b_jk pointed at the wrong third edge), but counting bounds
  (AM–GM on sizes, hits = 27 + 2P + 3Q) are far from 138 and cannot separate 137 from 138.
* **Information theory.** No lever beyond the hit-parity counting law already in use.
* **Lattices.** Hensel lifting + rational reconstruction (already used) is the 2-D lattice trick. LLL needs a
  linear solution space with freedom; the only ones here are tangent spaces at known schemes, whose single genuine
  deformation direction Lane A already followed (homotopy: one coefficient → 0, others blow up).
* **Physics.** Simulated annealing is already the walk. The frozen-backbone / frozen-variable view of CSPs near
  threshold produced the one real lever (§5.11). Belief propagation / cavity method for the mod-3 CSP is a
  plausible stronger solver but a project. Gauge fixing by sparsity is what the basis-change sweep showed.
  Renormalisation/decimation ("integrate out W") reduces to idea B4.

---

## 6. Bugs, mistakes and false starts (all of them)
1. `pkill -f` killed the worker's own shell (handover pitfall #1), losing a queue launch.
2. First screen (cap 140) and later queues died because `nohup &` without `setsid` does not survive tool-call ends;
   then *everything* died at turn ends (idle kill). Hours of planned compute never ran; all scripts were rewritten
   to be resumable.
3. The first core screen used 8 seeds × 200k iterations and had essentially zero power (the reference core
   scored 0/3 at cap 141 with 200k). Its results were discarded.
4. First core count (152 orbits) ignored the two ways of combining a double; corrected to 565.
5. `gfplns.py` first version had the zero-indicator clauses inverted (UNSAT at budget 138 on the 138 itself);
   caught by the calibration, fixed.
6. Two attempts to time-limit CaDiCaL in-process (`signal.alarm`, `threading.Timer` + `interrupt()`) were
   silently ineffective (unsupported by the binding); replaced by external `timeout`; one case was logged with an
   empty result and had to be re-run.
7. A running bash script (`screen_p.sh`) was edited in place once; avoided afterwards by kill-and-relaunch.
8. The cyclic "C count 18 vs Python 9" scare was not a bug (different runs); confirmed by dumping the exact state.
9. The uncapped-walk diagnostic for cyclic cores was misread as evidence of infeasibility until the control
   (Smirnov's core uncapped also fails) was run.
10. The initial 4-minute per-case cap in the k=3 split was too short (timeouts on even the simplest patterns);
    raised to 15 minutes after wasting ~1 hour.
11. The backbone cells were presented as a new discovery before noticing they coincide with handover fact 7's
    triple cells; corrected in this report.
12. The resumable scan was found pointing at a file the worker never created (`orderAll3.txt`); someone had
    worked in the workspace between turns. Data kept; script reset.

---

## 7. Claims and their status

| Claim | Status |
| --- | --- |
| The 138 and the 139 are strict local minima of support in their GL₃(𝔽₃)³ sandwich orbits under single-sided moves (penalty ≥15 / ≥4) | **Proven** (exhaustive, mod 3) |
| Cyclic-symmetric 23-schemes have support ≡ 0 (mod 3) | **Proven** (counting: 2 fixed slots with u=v=w, 7 orbits of 3) |
| Mod 3, cyclic orbits contribute nothing to diagonal cells (e,e,e) | **Proven** (3·uvw ≡ 0) |
| No mirror-symmetric mod-3 scheme differs from the 138 only on the self-mirror products plus any two of the backbone pairs {(18,21),(8,10),(12,20),(14,16)} that were tested (5 of 6 combinations), with support ≤137 | **Proven** (SAT certificates not exported; CaDiCaL UNSAT) |
| 15 of the 60 canonical self-mirror W patterns admit no mirror-symmetric 137 within the k=3 backbone-A neighbourhood | **Proven** (same) |
| 13 random 4-product neighbourhoods of the 138 have no 137 over GF(5) | **Proven** |
| Cost-4 doubles are dead under the mirror (stuck garbage, cap-independent) | **Empirical** (deterministic across seeds and caps 139–200; exact SAT unfinished) |
| Matching-garbage rule (j = j′ doubles floor the walk) | **Empirical**, necessary not sufficient |
| Smirnov's core is the unique core at residual 2 among 287 scanned | **Empirical** (one seed each) |
| Frozen backbone at 137 is {(7,4,7),(6,1,3),(8,7,2)} in ~80% of seeds | **Empirical** (5 seeds; 40-seed job in bundle) |
| Mod-7 symmetric walk cannot find the 138 | **Empirical** (0/12) |
| Laderman uses 1+1−1 non-perfect pairing | **Fact** (computed) |

---

## 8. Negative results (compact)
* No 137 from: 565-core symmetric screen (43 cores at full power), residual scan (287 cores), deep dives (4 cores
  × 10 seeds), cyclic walks (mod 3 and 5), mod-7 walk, structure-S walks (10 cores), GF(5) exact m=4 (13 sets),
  mirror-symmetric exact k=2 (5 instances), k=3 split (15 cases), walk at cap 137 (backbone dumps).
* No other core reaches Smirnov's residual level.
* No sparser point in the sandwich orbit of the 138 or 139 (single-sided).

## 9. Open items and recommended next steps
1. Finish the k=3 symmetric split (43 cases; `TMO=1800 ./k3cases.sh`), then backbone B
   (`PAIRS="14,16;8,10;12,20" LOG=k3cases_B.log`). All-UNSAT would mean a 137 is not a small mirror-symmetric
   rewiring of the 138.
2. Run the unrestricted backbone instances (`gf3bb.py`) and the global symmetric SATs on a machine that stays up
   (bundle jobs 1, 3, 4). An UNSAT on `symsat3.py cores/A_053.txt 621` makes the cost-4 law a theorem.
3. Extend the GF(5) exact campaign (m=3 exhaustive is 1,771 instances; bundle job 2) — the thirds class is the
   largest unexplored coefficient world.
4. Finish the residual scan (192 (8,8) cores) and dump stuck cells for every core at residual ≤4.
5. Structure S at a loose cap (≥150) and cyclic p=5 with more seeds, to decide viability.
6. If the symmetric world closes, move the backbone recipe (dump → free touched slots → exact solve) to the
   non-symmetric walk at cap 137.
7. No literature or known-collection check was performed in Lane B (handover §6/§8), because no candidate
   scheme ever arose; it remains mandatory before claiming any record.

---

## 10. Inventory of logs (results/logs/)
`resid_scan.log` (287 lines), `screenA139.log`, `deep139.log`, `resid.log`, `v144.log`, `S144.log`, `cycP5_150.log`,
`cyc_cal.log`, `mod7_cal.log`, `power.log`, `gf5_m4_137.log`, `gf5_m4_137b.log`, `gf3bb_A.log`, `gf3bb_k2.log`,
`gf3bbsym_k2.log`, `gf3bbsym_k3.log`, `k3cases_A.log`, `symsat_138.log`, `symsat_A053_nocap.log`, `diag1.log`,
`results_b2_shapes.txt`. Schemes written by solvers (`results/schemes/`) are all support-138 calibration outputs.

---

## Addendum (2026-10-04/05): review of the parallel session and follow-up experiments

A second, independent "Lane B" session (codebase `sparse3x3`, here called B2) worked from the byte-identical
handover, data and inherited code. Full comparison, verifications and corrections:
`docs/COMPARISON_WITH_PARALLEL_SESSION.md`. Summary of what changed for this report:

* **Credit.** The shape law (no factor with more than 3 nonzeros; satisfied by the 138, violated by Smirnov's 139)
  and its use in the walks are B2's. We had computed the same shape histogram (§5.4) without using it.
* **Wording.** "Best residual" is a ranking diagnostic, not a distance to feasibility (B2's pseudo-solutions and
  our own deterministic floors both show this).
* **Corrections to B2** (verified with `src/audit.py`, `src/what139.py`): its two "new 139" classes are one class
  (mirror images), and that class is a single flip of the 138 on slots 1, 2 (shared u-factor a₀₁); it lifts exactly
  (support 139, ±2^k). All 111 of B2's campaign schemes were re-validated.
* **New tools:** `src/walk6s.c` (orbit-aware shape cap); `MAXSHAPE` option in `src/gf3bbsym.py`.

**New results (logs in `review/`):**

| Experiment | Result |
| --- | --- |
| `walk5s` (B2) with cap, Smirnov core, cap 138, seeds 11–20 | 9/10 (uncapped baseline on same seeds: 4/10) |
| `walk6s` with cap, Smirnov core, cap 138, seeds 11–16 | 5/6 (uncapped: 2/6) |
| `walk6s` with cap, cap 139, 3 seeds: Smirnov core vs 9 rival cores | Smirnov 2/3; rivals 0 hits, residuals worse than uncapped by 0–4 |
| Mod-7 symmetric walk with cap, Smirnov core, cap 138, 12 seeds | 0/12, best residual 5 |
| Symmetric exact, cap, k=2 (18,21),(8,10) | UNSAT 17 s (uncapped 186 s) |
| Symmetric exact, cap, k=3 cases `001001100`, `001010100` | UNSAT 70 s, 20 s (uncapped: timeouts) |
| **Symmetric exact, cap, full k=3 backbone A** (self-mirror + (18,21),(8,10),(12,20)) | **UNSAT, 1,498 s** |
| **Symmetric exact, cap, all 45 choices of two mirrored pairs** (+ self-mirror products) | **45/45 UNSAT**, 3–22 s each, 7 min total |
| Symmetric exact, cap, full k=3 backbone B (self-mirror + (14,16),(8,10),(12,20)) | UNSAT, 765 s |

The shape-capped UNSATs exclude only schemes whose rebuilt products obey the shape law. Every sparse scheme
known obeys it, but it is not a theorem; the uncapped results (5 k=2 instances, 15/60 k=3 cases) stand as before.

**Updated claim table entries:**
| Claim | Status |
| --- | --- |
| No mirror-symmetric mod-3 scheme with support ≤137 differs from the 138 only on the self-mirror products plus any two mirrored pairs, if the rebuilt products obey the shape law | **Proven** (45/45 UNSAT) |
| Same for the self-mirror products plus pairs (18,21),(8,10),(12,20) | **Proven** under the shape law |
| The shape law rescues no rival mirror-compatible core and does not make mod-7 walks work | **Empirical** (9 cores × 3 seeds; 12 seeds) |
| B2's two 139 classes are one flip-class of the 138 | **Proven** (direct computation) |

**Updated next steps:** run the remaining shape-capped symmetric k=3 instances (118 other pair triples; ~10–25 min each
on one core, trivially parallel), and the uncapped symmetric k=2 classification
(45 × ~3 min) to remove the shape-law assumption; then non-mirror cores with `walk6s`/`walk4s`.

---

## Addendum 2 (2026-10-05): methods inspired by the published Navier–Stokes work

Sources: OpenAI's account (Sept 8, 2026: parallel "prove"/"disprove" groups, an easier relative solved first (Euler)
and transferred, diversity plus periodic consolidation, Lean verification; the solution's terms "become big yet cancel
in a precise way") and Buckmaster–Alpöge's forced-Euler program (extend an existing human program one rung at a time;
relax with a forcing term, then make it admissible). Both results were, at the time of writing, contested or
unverified for the Millennium Prize; only the methodology is used here. Tools in `src/deformation/`.

| Method (Navier–Stokes lesson) | Result |
| --- | --- |
| Blow-up with precise cancellation → can the 138's deformation be tamed by symmetries at its ends? (`curve.py`, `tau.py`, `tropical.py`) | Kernel 53 = 52 gauge + 1 genuine (confirmed). τ* grows to ~2 at both ends: **both ends are degenerations** under the torus gauge (numerical; non-diagonal gauge untested). An earlier exponent-fit reading of one end as "borderline" was fitting noise. |
| Larger families: Smirnov's 139 has 3 genuine directions (Laderman 6, 139 flip class 1) | `zsolve.py` (Levenberg–Marquardt with chosen coefficients fixed to 0; positive control: generic flip of the 138 → 138 exactly). **All 139 single coefficients: no solution** (local). Pairs (the 137 route): 3 of 9,591 tested, none. |
| Forcing relaxation → rank-24 flip graph with plus transitions and reductions (`flipplus.c`, mod 1,000,003, multipliers ±1, ±2, ±½) | Calibrated: flips alone bottom at 138 (matches B2). From the 138: 5 configurations, ~1,770 detours, ~1,135 returns: **all ≥ 138**. Laderman admits no flips. |
| Easier relative first → exact minimum support in smaller formats (`smallfmt.py`) | ⟨2,2,2⟩ r7: rank 6 UNSAT over GF(2); min support **36 over GF(2)** (proven) and **36 over GF(3)** (orbit sweep of Strassen over all 110,592 GF(3) sandwiches + de Groote uniqueness): no dyadic advantage in the rigid case. ⟨2,2,3⟩ r11 running. |
| Formal verification as judge | `validate_submission.py` + `fp2json.py` (exact dyadic reconstruction; the 138 and Smirnov's 139 round-trip). |

Bugs and corrections this round: (1) a step-by-step "drive to zero" was unsound because a single coefficient's size is
not gauge-invariant (replaced by the direct zero-solve); (2) a first positive control (the 139 flip class) was invalid
because it sits at a special flip parameter where an entry cancels; (3) the first mod-prime → rational converter accepted
½ as the integer −500,001 (caught by the validator; now minimises height).

Conclusion so far: every local move from the 138 returns to the 138. A 137, if it exists, is likely structurally
distant; the open directions are the smaller-format ladder, non-mirror cores, Smirnov pairs, and non-perfect pairing.

**Ladder status (2026-10-13).** ⟨2,2,2⟩ r7: settled (36 over GF(2) and GF(3); no dyadic advantage). ⟨2,2,3⟩ r11:
upper bound 48 over both fields (Strassen + 4 naive products; valid mod 2 and mod 3); minimum **unknown**. Attempts:
CaDiCaL descent (no answer at 47 in >15 min, process restarted mid-query twice); warm-start phase hints (support-48
query: 0.2 s instead of >15 min, but 47 still undecided); cube-and-conquer on Glucose4 (945 cubes on product 0's u/v
pattern; first 12 cubes all hit their 60 s limit); CryptoMiniSat with native XOR (correct on ⟨2,2,2⟩: SAT 36 in 0.3 s,
UNSAT 35 in 37.9 s vs CaDiCaL 14.4 s; no answer at ⟨2,2,3⟩/47 in 260 s); GF(3) warm-started from a known support-48
scheme timed out at 110 s even at support 48. Conclusion: with these encodings the exact ⟨2,2,3⟩ minimum needs hours
of uninterrupted solver time; it is in the kit (`kit_ladder.sh`, resumable, 1 h per GF(2) query). Tools:
`smallfmt.py` (warm starts), `ladder2.py` (resumable descent), `cubes.py` (cube-and-conquer, Glucose4 with working
interrupts), `xorfmt.py` (CryptoMiniSat XOR encoding). Environment: pysat's CaDiCaL ignores interrupts (Glucose4 honours
them); long single processes were restarted mid-turn twice (start times later than launch times).
