# Lane B notes (started 2026-10-01)

## 0. Calibration (done)
- `gfplift.py` PRIME=3 on `ours138_mod3.txt` -> Hensel + rational reconstruction, exact support 138, coefficients ±2^k, k=-3..3. OK.
- `walk5` smirnov_core cap 138 seeds 11-20 -> 4 hits (13,15,18,19), all nz 138. Matches handover (~4). ~10 s/seed on 1 core.
- Environment: 1 CPU. All walks here are 10-30x slower than Lane A's; favour exact/cheap computations.

## 1. My own five ideas (written before using the inherited methods; I had already read sec. 4, noted honestly)

**B1. Sparsify over the sandwich orbit (basis change), exactly.**
Support is not invariant under the GL3^3 symmetry of <3,3,3> (A->PAQ^-1, B->QBR^-1, C->P^-T... ). The 138 was found in a
fixed basis; its orbit is 24-dimensional and may contain a sparser point. Hidden assumption of every method so far:
"the basis is the standard one". Concrete test: (a) mod 3, apply every single-sided g in GL3(F3) (11232) to each of the
three slots of the 138 (and of Smirnov's 139), record min support; (b) hill-climb over elementary transforms (I + c E_ab,
c in {±1,±2,±1/2}) applied to the exact rational 138 with support as the objective (annealing, tensor identity preserved
exactly by construction). Cheap, exact, and a different question from everything in sec. 4 except findsym (mod 2, 139).

**B2. Shape-histogram targets from the counting law.**
support = Σ(|u_t|+|v_t|+|w_t|); hits = Σ|u_t||v_t||w_t| = 27 + 2·pairs + 3·triples (+4·quads...). Tabulate the 138's and
139's shape histograms; enumerate which 23-tuples of shapes with total 137 are consistent with (i) each slot covering the
needed cells it must, (ii) the hit count parity law. This turns "137" into a short list of concrete shape targets
(e.g. "one (2,2,1) product must become (2,1,1)"), which a planted/capped walk can be pointed at.

**B3. Cyclic (order-3) symmetry mod 3 instead of order-2 mirror.**
<3,3,3> is Z3-invariant under (U,V,W)->(V,W,U) with transposes. 23 = 2 + 3·7: two fixed products, seven orbits.
For a cyclic-symmetric scheme support = fixed + 3·orbit-count, so support ≡ (nonzeros in 2 fixed products) mod 3.
A 137 ≡ 2 mod 3 cyclic scheme is a different target from the mirror world. Sec. 4 lists cyclic classes as failed, but
(I believe) in the ±1 / mod-2 box; cyclic + mod 3 + planted core is new.

**B4. Two-block search with exact third block (use rigidity as a solver, not a fact).**
Given U,V the 729 identities are linear in W (207 unknowns) and W is unique when it exists. A walk over (U,V) only, scoring
by "min violated identities over all W" (a least-residual linear solve mod 3) halves the nonlinear degrees of freedom and
makes the W-support an exact function of (U,V). Also gives an exact test "does ANY W exist for this (U,V)".

**B5. Non-perfect pairing / fractional cores.**
Allow a needed product to be computed as ½+½ (or 1+1−1) across slots, i.e. plant cores with coefficient 2 (= -1 mod 3)
and with some needed cells covered by 2 or 3 slots. Overlaps with handover item 7.4; the new twist is to derive which
splits are compatible with the mirror (a split cell must be mirrored to a split cell) before searching.

Order of attack given 1 CPU: B1(a) (minutes, exact) -> B2 (minutes) -> handover 7.2 (other mirror-compatible cores)
-> B3 -> 7.3 mod 7 -> B5/7.4.

## 2. Log
- **B1(a) NEGATIVE (proven, mod 3):** single-sided GL3(F3) sweep (all 11,232 matrices on each of P, Q, R) over the
  138 and Smirnov's 139. Only the 48 monomial matrices preserve support; every other transform raises it by >=15 (138:
  next-lowest 153/154/153 on P/Q/R) and >=4 (139: 148/148/143). Both are steep local minima of support within their
  sandwich orbits. Multi-sided search deprioritized (first step costs >=15). Script: `b1_sweep.py`.
- **B2 (shape analysis, `b2_shapes.py`):** 138: sum-of-sizes histogram {4:3, 5:4, 6:6, 7:10}; block supports |U|+|V| = 94,
  |W| = 44 (19 slots have |w| = 2). 139: {4:2,5:6,6:6,7:7,8:2}. **Laderman already uses non-perfect pairing**: 4 needed
  cells are covered by 3 slots each (1+1-1), so "each needed product once" is a habit of the sparse schemes, not a law.
- **Mirror-compatible cores (`cores.py`, `cores2.py`):** needed cells = triples (i,j,k) in {0,1,2}^3 via cell = (3i+j, 3j+k, 3k+i).
  Mirror fixes 3 triples, pairs 24. Symmetry group of <3,3,3> acting on triples has order 1296; centraliser of the mirror
  has order 24. Structure A (3 fixed singles, 8 single slot-pairs, 2 double slot-pairs): 5,940 cores -> **565 orbits**
  (double planting cost (4,4): 33, (4,8): 194, (8,8): 338). Smirnov's core = `cores/A_419.txt`; `walk5` on it at cap 138 ->
  3/10 hits (pipeline calibrated). Core files: `cores/A_*.txt`, index `cores/index.txt`.
- **B3 cyclic symmetry:** the Z3 symmetry of <3,3,3> is (U,V,W) -> (V,W,U) with NO index remapping (checked algebraically).
  A cyclic-symmetric 23-scheme has 2 fixed slots (u=v=w) + 7 slot-orbits, hence **support ≡ 0 (mod 3)**: 138 or 135, never 137.
  Fixed triples (0,0,0),(1,1,1),(2,2,2); 8 cell-orbits; centraliser order 18; 252 cores -> 44 orbits (`cores/C_*.txt`, `cyc_map.txt`).
- **Tooling:** `walk6.c` = walk5 generalised to any prime p and any orbit map (file of 621 ints, arbitrary cycle structure);
  moves evaluated exactly (apply orbit, revert). Calibrated: p=3 + mirror_map, Smirnov core, cap 138 -> 2/6 hits, lift exactly.
- **Environment pitfalls hit:** (1) plain `nohup &` jobs die when the tool call ends; `(setsid nohup cmd &)` survives.
  (2) `pkill -f` killed my own shell exactly as warned. Single CPU: everything is queued sequentially via `queue*.sh`.
- **7.3 mod-7 symmetric walk — NEGATIVE:** `walk6 7 smirnov_core.txt ones mirror_map.txt 138`, 12 seeds x 1M iterations:
  0 hits (mod 3 same settings: ~30%). The walk cannot even find the 138 (which is valid mod 7 with full support), so
  the method is too weak over GF(7), as it was over GF(5). Not pursued further.
- **Compute reality:** detached jobs die when the human's turn ends (workspace idles). Compute happens only while I poll.
- **Residual scan (`resid_scan.sh`, `resid_scan.log`):** one capped seed's best residual is a cheap graded score. Smirnov's
  core: 2. Of 101 scanned cores: {4:3, 5:1, 6:3, 7:1, 8:~60, 9-12: rest}. Deep dive (10 seeds, cap 139) on A_053, A_059,
  A_151, A_271: 0 hits.
- **OBSTRUCTION (empirical, deterministic): cost-4 doubles are dead under the mirror.** For A_053 the SAME four identities
  are violated in the best state of every seed: the two garbage cells of its cost-4 double (u={a00}, v={b00,b01},
  w={c00,c01}: a00 b01 -> C00 and a00 b00 -> C01) plus their mirror images. Hence floor 8 for every (4,4) core (2 doubles x 4)
  and floor 4 for every (4,8) core. This rules out all 227 cores containing a cost-4 double (33 + 194) in one stroke.
  (8,8) cores: floors 5-12, failing cells vary by seed (ordinary hardness), though A_271 also keeps stuck garbage
  cells (a01 b00 -> C00/C01) of its first double. Only the (8,8) class (338 cores) can host another Smirnov-strength core.
- **Obstruction is algebraic:** A_053's four stuck identities persist at caps 160 and 200 (cap-independent). Exact symmetric
  SAT with no budget (`symsat3.py cores/A_053.txt 621`) was launched to make it a theorem but was killed by the idle reset
  after ~25 min without answering; worth a longer run on a machine that stays up.
- **Matching-garbage rule (empirical):** a double {(i,j,k),(i',j',k')} with j = j' produces "matching" garbage a_ij b_jk'
  routed to a wrong C entry; every core whose two doubles both do this floors at exactly 8, mixed ones at >=4 (A_528: stuck
  cells a00 b01 -> C10 and a10 b00 -> C01). Smirnov's doubles produce only non-matching garbage. The rule is necessary,
  not sufficient: many non-matching (8,8) cores still floor at 8-12, and A_545 has a different deterministic floor (its
  second double's own needed cells + mirrors are always double-covered). 203 of the 338 (8,8) cores are non-matching;
  `cores/order_nm.txt` lists the ~100 not yet scanned.
- **Verdict so far on 7.2:** 173/565 cores scanned; Smirnov's core is the unique one at residual 2 and the only core that
  has ever produced a 138 here. Deterministic floors (not bad luck) explain most of the rest.
- NOTE: between turns (16:06) an extra 32-core batch (cores/orderAll3.txt) was run by someone else with my unchanged tools; kept as data. 207/565 scanned at that point.

## 3. Broader angles (requested 2026-10-03): assessment + what was actually done

**Physics — frozen backbone (DONE, actionable).** Treating the capped walk as a CSP near its SAT/UNSAT threshold: at cap 137
around Smirnov's core the best states violate the SAME identities in 4/5 seeds: backbone A = {(7,4,7) self-mirror, (6,1,3),
(8,7,2)} = self-mirror slot 0 + pairs (18,21),(8,10),(12,20); backbone B (1/5) = {(6,7,5),(3,0,3),(2,8,2)} = slot 22 +
pairs (14,16),(8,10),(12,20). The two are NOT equivalent under the mirror's centraliser. In the 138 these cells are cancelled
by a 4-2-2 pattern (self-mirror slot contributes 4, a mirror pair -2 each): the 1/2+1/2 motif lives in the garbage
cancellation. Self-mirror cell (7,4,7) sits on W-position 7, one of the three self-mirror W positions the parity law says must
change. => the exact k=3 gf3target instances to run FIRST are pairs {(18,21),(8,10),(12,20)} and {(14,16),(8,10),(12,20)}
(`gf3bb.py`, logs gf3bb_A/B.log). General recipe for Lane A: dump stuck cells at 137 (DUMP=1 in walk6), free exactly the
slots they touch, solve exactly.

**SDP / sums of squares.** The constraint set is 729 cubic equations in 621 unknowns; full Lasserre is hopeless. Where SOS could
matter: certifying infeasibility over the REALS of a small freed neighbourhood (the real analogue of gf3lns), which the mod-3
SAT cannot do for schemes with 3 in denominators. Not attempted here (Lane A's `patsolve.py`/`homotopy.py` are the real-valued
tools). L1/LP relaxations give nothing: W is uniquely determined by (U,V), so there is no convex subproblem with freedom, and
the pure covering LP bound is 27 (one all-ones product covers every needed cell) because cancellation, not coverage, is the cost.

**Graph theory.** Needed cells = the 27 triangles of K_{3,3,3}; a product = a box S_u x S_v x S_w of edges; support = sum of box
side-sizes; garbage = non-triangle cells in boxes, which must be hit an even/cancelling number of times. This is a clean
"box cover with cancellation" problem. Counting bounds (AM-GM on sizes, hits = 27 + 2P + 3Q) are far from 138 and will not
separate 137 from 138. Useful as a language: the dead cost-4 doubles are boxes that contain a triangle's edge pair a_ij b_jk
pointed at the wrong third edge, and that garbage is never cancelled under the mirror (empirical, deterministic).

**Information theory.** No lever found. The counting law (hits mod 2) is the only entropy-like invariant and it is already used.

**Lattices.** Hensel + rational reconstruction (already used) IS the 2-D lattice trick. LLL would help to find a small-integer
vector in a linear solution space; here the only linear spaces with freedom are tangent spaces at known schemes, and Lane A's
homotopy already followed the single genuine deformation direction (one coefficient -> 0 while others blow up). No new lever.

**Coefficient class blind spot (worth a real experiment).** Every exact result so far is mod 3, which only covers schemes with
no factor 3 in any denominator. A 137 "with thirds" is invisible to all of them. The mod-5/7 walks are too weak, but an exact
GF(5) neighbourhood solver (gf3lns generalised to 5 values) around the mod-5 reduction of the 138 (`ours138_mod7.txt` exists;
mod-5 analogue trivial) would test that class exactly. Not yet built.

**Belief propagation / cavity method.** Plausible better-than-WalkSAT solver for the mod-3 CSP; a project, not a quick win.
- **Symmetric exact neighbourhood solver `gf3bbsym.py`** (mod 3, mirror imposed on freed products; calibrated k=1: 138 SAT 1s,
  137 UNSAT 3s). Budget 137, self-mirror slots + pairs: {(18,21),(8,10)} UNSAT 186s; {(18,21),(12,20)} UNSAT 178s;
  {(8,10),(12,20)} UNSAT 215s (and 203s rerun); {(14,16),(8,10)} UNSAT 141s; {(14,16),(12,20)} UNSAT 218s.
  => no mirror-symmetric 137 differs from the 138 only on the self-mirror products plus any two backbone pairs.
  Unrestricted versions: 7-product >20 min, 9-product >35 min undecided (need a machine that stays up).
