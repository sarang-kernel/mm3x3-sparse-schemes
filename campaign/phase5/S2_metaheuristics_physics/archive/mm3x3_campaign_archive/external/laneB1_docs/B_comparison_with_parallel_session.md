# Comparison with the parallel session's codebase (`sparse3x3_codebase.zip`, v1.0, 2026-10-04)

Reviewed 2026-10-04/05. Review scripts: `src/audit.py`, `src/what139.py`; logs in `review/`.

## 1. What the other codebase is
A second, independent "Lane B" session ran Oct 2–4 in its own sandbox and on the user's 8-core machine. Its
`docs/HANDOVER_2026-10-01.md`, all its data files (except its own `laderman_core.txt`) and all inherited Lane A
code are **byte-identical** to ours (checked with `cmp`). The two codebases are therefore an independent
replication from the same starting point. Both sessions call themselves "Lane B"; for publication they should
be renamed (e.g. B1 = this repository, B2 = `sparse3x3`).

Its main contributions: the **shape law** (no factor of any product in the 138 has more than 3 nonzeros) built
into the walks as `MAXSHAPE=3` (`walk4s.c`, `walk5s.c`); a compute campaign of ~6,000 seeds at cap 137 (0 hits)
and a cap-139 harvest (111 schemes); belief propagation and a battery of 26 methods, all converging to
"pseudo-solutions"; a three-sided basis-change descent mod 3 and annealing mod 5/7; Jacobian kernel and flip walks.

## 2. Independent verification of their claims (our code, their files)
| Claim | Check | Result |
| --- | --- | --- |
| 111 campaign schemes, all valid mod 3, three classes 64/25/22 | `audit.py` on all files | **Confirmed** exactly; all have max factor size 3 |
| The 139 classes: hits 171, 4 triples, 21/23 products shared with the 138 | `audit.py` | **Confirmed** |
| A 139 lifts to an exact rational scheme | `gfplift.py` PRIME=3 + exact check | **Confirmed**: exact, support 139, coefficients ±2^k |
| Pseudo-solutions (6 violations, support 132) and (3, 135) | `audit.py` | **Confirmed** |
| The shape-cap patch only adds the cap and `fopen` guards | `diff walk5.c walk5s.c`, `diff walk4.c walk4s.c` | **Confirmed** |
| Shape cap makes the symmetric walk far more efficient | `MAXSHAPE=3 walk5s`, cap 138, seeds 11–20 (our uncapped baseline on the same seeds: 4/10) | **Confirmed: 9/10** |

## 3. Corrections to their report
1. **The two "new 139 classes" are one class.** 139b is literally the mirror image of 139a (`what139.py`).
2. **It is a single flip of the 138**, not a deformation step or a new family. In the 138, slots 1 and 2 share the
   u-factor a₀₁; 139a replaces them by the flip identity u⊗[v₁⊗w₁ + v₂⊗w₂] = u⊗[(v₁−v₂)⊗w₁ + v₂⊗(w₁+w₂)]
   (one extra nonzero, two extra hits); 139b is the same flip on the mirrored pair (2, 4). Their report left
   "flip or deformation step" undetermined.
3. **Possible gap in `walk5s.c`**: the shape cap is checked on the moved entry's factor only. In the W block of a
   self-mirror slot the mirrored partner lands in the same factor, so in principle the cap can be exceeded by one.
   None of their 111 outputs exceeds 3. Our `walk6s.c` checks every factor touched by the whole orbit move.
4. The two BP states reported as identical "(5, 133)" at μ = 0.1 and 0.3 are different states (they share 4 and 6
   products with the 138); only the (violations, support) numbers coincide.

## 4. Corrections to our own report prompted by theirs
1. We computed the 138's shape histogram (REPORT §5.4) but did not turn it into a constraint; the shape law and
   its use in the engines are theirs.
2. Our "best residual" was described as a *distance-to-feasibility score*. Their pseudo-solution results, and our
   own deterministic floors, show violated-identity counts are not a distance. It is a ranking diagnostic that is
   informative only together with a dump of the stuck identities.
3. Our cap-137 walk evidence (a handful of diagnostic seeds) is negligible next to their 6,000 seeds; the walk
   evidence for "no 137 in Smirnov's basin" is theirs.

## 5. Side-by-side
| Topic | Theirs (B2) | Ours (B1) |
| --- | --- | --- |
| Basis change | Three-sided block descent mod 3 (60 restarts), annealing mod 5/7: floors 138/139 | Exhaustive single-sided sweep mod 3 (proven); same 48 monomials as their E003 |
| Laderman | Non-perfect pairing (E038, E092) | Same, found independently |
| Shape law | Discovered and used (2–20× engine gain) | Histogram only |
| Cap-137 walks | 2,000 symmetric + 4,000 non-symmetric shape-capped seeds, 0 hits | Diagnostic seeds (frozen backbone) |
| Exact SAT around the 138 | Handover's k=1 only; `bpsat` for pseudo-solutions | Symmetric k=2 (all 45, see §6), k=3 backbone A, GF(5) m=4 |
| Other cores | Top priority, not done; observed Smirnov's doubles share no entry (E091) | 565 mirror-compatible orbits, 287 scanned; cost-4 law; matching-garbage rule. Their E091 filter = our cost-8 class |
| Mod 7 | Non-symmetric uncapped 0/6; shape-capped job queued, never run | Symmetric uncapped 0/12; **symmetric shape-capped 0/12** (run in this review) |
| Non-perfect pairing | Laderman core cannot be recovered with `ones` planting | Structure S, 0/10 at cap 144 |
| Physics | BP, tempering, population annealing, GA → pseudo-solutions | Frozen backbone → exact instances |
| SDP / lattices / information theory | Assessed: no lever | Same conclusions |
| Jacobian kernel, flips | 53 = 52 gauge + 1; flip-minimal 138/139 | Not done |

## 6. New experiments run during the review (combining both)
* `walk6s.c` (our `walk6` + orbit-aware `MAXSHAPE`): Smirnov core, cap 138, seeds 11–16: **5/6** (uncapped 2/6).
* Rival cores at cap 139 with the cap, 3 seeds each (seeds 40000–40002; best residual from seed 40000), uncapped
  residual in parentheses: A_419 (Smirnov) **2/3 hits** (1/3); A_528 8 (4); A_545 6 (4); A_538 8 (4); A_246 7 (4);
  A_322 6 (5); A_304 6 (5); A_364 7 (5); A_271 9 (5); A_053 4 (4). No rival hits; the cap helps only the 138's basin.
* Mod-7 symmetric + shape cap, Smirnov core, cap 138, seeds 10000–10011: **0/12**, best residual 5.
* Exact symmetric solver with the cap (`MAXSHAPE=3 gf3bbsym.py`): calibration 138 SAT, k=1 137 UNSAT. Speed:
  k=2 (18,21),(8,10) 17 s vs 186 s; k=3 cases `001001100` and `001010100` (uncapped timeouts at 900 s) UNSAT in
  70 s and 20 s; **full k=3 backbone-A instance UNSAT in 1,498 s** (never finished uncapped); backbone-B k=3: UNSAT in 765 s.
* **All 45 choices of two mirrored pairs (+ the 3 self-mirror products), symmetric, shape-capped, budget 137:**
  **45/45 UNSAT** (3–32 s each; `review/exact_shape3.log`).

Meaning of the shape-capped UNSATs: no mod-3 scheme with support ≤ 137 exists that keeps the 138's other
products, rebuilds the freed ones mirror-symmetrically, **and gives every freed factor at most 3 nonzeros**. The
cap is a regularity of every sparse scheme found so far, not a theorem, so these results are weaker than the
uncapped ones (5 k=2 instances and 15/60 k=3 cases proven without the cap).

## 7. Joint evidence map
**Proven (exact, mod 3):** k=1 (Lane A, unrestricted); symmetric k=2: 5 backbone instances uncapped, all 45
shape-capped; symmetric k=3 backbone A: 15/60 cases uncapped, complete shape-capped; backbone B shape-capped: UNSAT; GF(5) m=4: 13 random sets.
Basis change: single-sided exhaustive (ours).
**Searched heavily, not found:** Smirnov's basin with the shape cap (B2: 6,000 seeds); mirror-compatible cores
(B1: 287 of 565 scanned, rivals worse under the cap); basis changes mod 3/5/7 (both); flips (B2); mod 7 walks (both).
**Untested by either:** non-mirror perfect-pairing cores (~1.8×10⁵ classes by B2's estimate); non-perfect pairing
with an engine that can recover Laderman; unrestricted (non-symmetric) k=2/k=3; GF(5) beyond 13 sets.
