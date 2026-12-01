# Handover: sparsest 3×3 matrix multiplication with 23 products (target: support 137)

You are joining a running hunt as a **parallel worker**. Another session (Lane A) keeps working in its
own environment; you own **Lane B** (section 7). Nothing is shared automatically between you: the human relays
results. Read sections 1–3, then **write down five ideas of your own before you read section 4** (section 9
explains why).

---

## 1. The problem and the rules (hill `alejandrozu/matrix-multiplication-tensor-3x3`)

- A scheme is 23 products. Product t computes `L_t(A) = Σ_i U[t][i]·A[i]`, `R_t(B) = Σ_j V[t][j]·B[j]`,
  `M_t = L_t(A)·R_t(B)` (order kept, so schemes work over noncommutative rings), and
  `C[row][col] = Σ_t W[t][3·col + row] · M_t`.
- A and B are **row-major** (index 3·row + col). **W is column-major** (index 3·col + row). Getting this wrong
  produces exactly 36 failing identities: that is the signature of a convention bug.
- Correctness = all **729 Brent identities hold exactly over the rationals**. Mod-p validity is not enough.
- Score: rank first (fewer products), then **support** = number of nonzero coefficients in U, V, W. Lower is
  better. Naive additions = support − 55.
- Submission: a directory with exactly one file `solution.json`:
  `{"u": [[...9...] ×23], "v": [...], "w": [...]}`; integers as JSON ints, other rationals as `[num, den]`
  with den > 0; |num|, den ≤ 1,000,000.

## 2. Where things stand (as of 2026-10-01)

| Scheme | Support | Coefficients | Status |
| --- | --- | --- | --- |
| **Best known: `data/best138_solution.json`** | **138** | ±1, ±2, ±4, ±8, ±½, ±¼, ±⅛ | Reproduced independently by Lane A from a friend's report (C. Sharma et al., Sep 30 2026). Passes all checks below. Official hill run not done by us. |
| Smirnov 2013 (`data/smirnov139_solution.json`) | 139 | ±1 | Best with ±1 coefficients; floor of the ±1 world as far as anyone knows |
| Best non-Smirnov families | 140 | ±1 | From the 17,376-scheme Heule–Kauers–Seidl collection |
| Laderman 1976 (hill baseline) | 153 | ±1 | — |

**Goal: support 137 (or lower), rank 23, exact rationals.** Rank 22 is a famous open problem; don't expect it.

## 3. Verified facts you can build on

1. **Reduction law.** A rational scheme whose coefficients are units mod p (no p in numerators or
   denominators) reduces mod p to a valid scheme **with the same support**. So: ±1-only schemes ↔ mod 2;
   powers of two (±2^k) ↔ visible mod 3 (2 ≡ −1); thirds and 3 ↔ visible mod 5 or 7.
2. **The 138's zero pattern is impossible mod 2.** Every mod-2 method is blind to it by construction. This is
   why weeks of ±1 work (including ours) never found it.
3. **Planted core.** In Smirnov's 139 (and the 138) each of the 27 needed products a_ij·b_jk·c_ki is computed
   by exactly one product (19 products compute one each, 4 compute two). Fixing those 81 "core" entries to 1
   and searching the rest mod 3 with a hard cap on nonzeros is what found the 138 (`walk3.c`).
4. **The 138 is exactly mirror-symmetric mod 3** under Smirnov's order-2 symmetry (a transpose-type map; a
   permutation of the 621 coefficient positions, `data/mirror_map.txt`; it maps product slot t to `pi[t]`,
   `data/pi.txt`). Smirnov's 139 is symmetric only in its zero pattern. Searching only symmetric schemes finds
   the 138 in ~30% of starts vs ~1/300 unrestricted, and every hit is the **same** 138.
5. **Parity law.** The mirror fixes only 9 of 621 positions, inside the 3 self-mirror products (slots 0, 2,
   22). For a symmetric scheme: support = (nonzeros on those 9) + 2 × (mirrored pairs). The 138 has 4 there,
   so **a symmetric 137 needs an odd count there**, i.e. it must change slots 0, 2 or 22.
6. **Counting law (cancellation spectrum).** Each product spreads into |u|·|v|·|w| cells of the 9×9×9
   identity cube; the 27 needed cells must total 1, all others 0. Smirnov's 139: 163 cell-hits, all 68 unwanted
   cells cancel in **pairs**. The 138: 169 hits, 65 pairs + **4 three-way cancellations** (e.g. 1 + 1 − 2 = 0),
   which need coefficients like 2 or ½. Hits = 27 + 2·pairs + 3·triples.
7. **Where the 138's triples sit** (slot:value):
   - cell (7,7,8): slots 3, 8, 16 (−1, −1, 2) ↔ mirror twin cell (6,4,4): slots 5, 10, 14 (−4, −4, 8)
   - cell (7,4,7): slots 0, 18, 21 (4, −2, −2): self-mirror, anchored on self-mirror slot 0
   - cell (6,7,5): slots 14, 16, 22 (−2, −2, 4): self-mirror, anchored on self-mirror slot 22
   - **Self-mirror slot 2 carries no triple.** Untested lead: a 137 that anchors a third self-mirror triple on slot 2.
8. **Rigidity.** Each factor block (U, V or W) is uniquely determined by the other two. The 138 has only 1
   genuine zero-preserving deformation direction (Smirnov's 139 had 3); pushing any coefficient to 0 along it
   makes others blow up (a degeneration, not a scheme).

## 4. Already tried: do not repeat without a new twist (details: the "Edison's Diary" doc, 48 entries)

| Approach | Outcome |
| --- | --- |
| Mod-2 flip-graph walks, symmetry-aware annealing, parallel tempering, penalties on known families, seeds from all 17,376 published schemes | Everything converges to Smirnov's 139; best other families 140/141 |
| Exact SAT (mod 2) around Smirnov's 139 | All 8,855 4-product rebuilds certified impossible at 138 (drat-trim + cake_lpr, 200 in Lean); all 33,649 5-product rebuilds impossible |
| Mod 3, unconstrained walks | Floor 139 near Smirnov; the 138 needs the planted core + cap |
| **Mod-3 capped walk around the 138 at cap 137** (wipe 9–21 products, full restarts) | 0 of 2,400; often 1 violated identity short |
| Same with one needed product unplanted (27 variants) | 0 of 540 at cap 137 |
| Smirnov's core in 9 other bases | 0 hits at 138 or 137 (540 runs each) |
| Mod 5 capped walk | Too weak from scratch (can't even find the 138); around the 138: 0 of 800 at cap 137 |
| **Exact mod-3 SAT** (`gf3lns.py`) | No 137 from 5 random 4-product sets; **none from the 3 self-mirror products + any one mirrored pair (all 10 cases, proven)**; "+ any two pairs" (45 cases) running in Lane A, ~>10 min per case |
| Symmetric capped walk at cap 137 | 0 of 180+ so far (Lane A, still running) |
| Exact assembly from aligned parts (`assemble.py`) | Optimum 138 over a 95-part library (proven); library too uniform |
| Continuous deformation, real-valued random starts + pruning, cyclic/transpose/swap symmetry classes, CP-SAT, crossover of unaligned families, plain global SAT | All failed (see diary) |

## 5. Toolbox (`code/`, data in `data/`)

Setup: `pip install python-sat pycryptosat ortools sympy numpy scipy`; put `code/*` and `data/*` in one
working directory; `gcc -O3 -march=native -o walk3 walk3.c -lm` (same for `walk4`, `walk5`, `flip3`).

| File | What it does | Calibration (run this first; expected result) |
| --- | --- | --- |
| `walk3.c` | Mod-3 capped walk, planted core. `./walk3 smirnov_core.txt ones CAP SEED_FROM SEED_TO 400000 600000 1.5 OUTDIR` | cap 139, seeds 1–10 → ~2 hits |
| `walk4.c` | Generalised: any prime p, start scheme, free m random products. `./walk4 P core|none ones|given init.txt|none M CAP S0 S1 N1 N2 T OUTDIR`. Env `TARGETED=1` always frees slots 0, 2, 22 plus mirrored pairs | `./walk4 3 smirnov_core.txt ones ours138_mod3.txt 14 138 1 20 200000 200000 1.5 out` → 20/20 |
| `walk5.c` | Symmetric walk (every move mirrored; needs `mirror_map.txt`). Same args as walk3 | cap 138, seeds 11–20 → ~4 hits, all the same 138 |
| `gf3lns.py` | **Exact mod-3 SAT**: free m products of a scheme, ask for support ≤ budget. `python3 gf3lns.py ours138_mod3.txt M TRIALS BUDGET SEED` | m=4, budget 138 → all SAT; budget 137 → UNSAT (~10 s each) |
| `gf3target.py` | Exact check: self-mirror slots + every choice of k mirrored pairs | k=1, budget 138 → 10/10 SAT |
| `gfplift.py` | Exact lift mod p → rationals (Hensel + rational reconstruction), same support. `PRIME=3 python3 gfplift.py scheme.txt out.json` | `PRIME=3` on `ours138_mod3.txt` → exact, support 138 |
| `lift_real.py` | Alternative lift: real solve + snapping to ±2^k + exact W | — |
| `crosscheck_mm.py`, `crosscheck2.py` | Independent verification of `mm3x3-submission/solution.json`: format, symbolic noncommutative proof, random exact tests, corruption detection | On the 138: all pass |
| `assemble.py` | Exact assembly from aligned parts (CP-SAT) | 138 alone → 138 optimal |
| `flip3.c`, `lns.py`, `symsat.py`, `symmap.py`, `findsym.py` | Mod-2 machinery (symmetry scan over 4.7 M basis changes, exact mod-2 SAT, the involution) | — |

Scheme text format (`*.txt`): first line `23`, then 23 lines of 27 integers (u, v, w); mod-3 files use −1 for 2.

## 6. Standard for claiming a result

A candidate counts only when: valid mod p → lifted (`gfplift.py`) → **all 729 identities exact over Q** →
`crosscheck_mm.py` + `crosscheck2.py` pass (symbolic noncommutative check, 2,000 exact random tests,
2×2-matrix-entry tests) → coefficients within 1e6. Then check it is not a known scheme in disguise
(Lane A once "beat" a record with Smirnov's own scheme). Report: support, coefficient set, how found, seed,
file.

## 7. Parallel lanes (avoid overlap)

**Lane A (other session) owns:** exact mod-3 SAT around the 138 (`gf3target.py` k=2, then k=3), the
symmetric walk at cap 137 with seeds 1–600, and the **slot-2 triple** lead (fact 7).

**Lane B (you) owns, in suggested order:**
1. **Your own ideas first** (section 9). Spend real effort here before touching our methods.
2. **Other cores in the symmetric walk.** Every success so far used Smirnov's core. Enumerate other ways to
   assign the 27 needed products to 23 slots that are compatible with *some* order-2 tensor symmetry, plant
   them, and run `walk5`-style symmetric searches at cap 138 first (calibration: does any non-Smirnov core
   give ≤ 138?), then 137.
3. **Mod 7 symmetric walk.** Mod 7 sees thirds; restricting to symmetric schemes may make it tractable where
   plain mod 5 was not.
4. **Non-perfect-pairing designs.** Every known sparse scheme computes each needed product exactly once. A
   137 may need a needed product split across terms (½ + ½) *and* more triples. Search those explicitly.
Use seeds ≥ 10,000 for any walk so results are distinct from Lane A's.

## 8. Pitfalls that cost us time

- `pkill -f PATTERN` kills your own shell when PATTERN appears in the command line. Use
  `ps -eo pid,args | awk '/pat/ && !/awk/{print $1}' | xargs -r kill`.
- `int(Fraction(1,2)) == 0`: test harnesses written for integer schemes silently break on ½.
- Mod-3 values stored as 0/1/2: `v % 2` turns −1 (=2) into 0. Derive patterns with `v != 0`.
- A "too good" result (rank drops, impossible gains) is almost always a bug; unit-test each move type.
- Generalised code must be tested on the *new* case: a hard-coded `% 3` survived a mod-3 test.
- Background jobs can be killed when the workspace idles; log to files, design jobs to resume.
- Check literature and known collections before claiming any record.

## 9. How to not be boxed in (read before section 4 in spirit)

Every one of our 30+ failed experiments shared one hidden assumption: coefficients in {−1, 0, 1}. More compute,
better solvers and cleverer moves inside that box all ended at 139. The 138 came from **changing the question**.
Practices that would have found it sooner:

1. **List the assumptions your method can't see past** before running it: coefficient class, field, rank,
   symmetry, "each needed product made once", the basis you're working in. For each, ask what an object
   violating it would look like and whether your search could even represent it.
2. **When a whole family of methods agrees, suspect the shared representation, not the answer.** Agreement
   among similar tools is weak evidence.
3. **Study the best object you have, structurally** (its symmetry, its cancellation spectrum, which slots are
   special), and turn each regularity into a law (facts 4–7). Laws point at where the next improvement must be.
4. **Prefer reasoning that produces a target** ("a symmetric 137 must change slots 0, 2, 22 and add a triple")
   over open-ended search.
5. **Calibrate every new method on a known answer** before trusting its silence.
6. **Borrow from other fields deliberately**: coding theory (supports as codewords), design theory (cancellation
   as a block design), graph theory (needed products are triangles in K_{3,3,3}: product a_ij·b_jk·c_ki uses edges
   ij, jk, ki), information theory (bits per cell-hit), tropical geometry (where coefficients go to 0 or ∞).
   Write each as a concrete, testable hypothesis.
7. **Report negative results precisely** (what was proven, what was only not found) so nobody repeats them.
