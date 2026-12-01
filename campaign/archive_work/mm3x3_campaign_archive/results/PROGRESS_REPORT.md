# 3×3 matmul hill: campaign progress report (Oct 9 2026)

> **Citation erratum (23 Oct 2026, phase 7).** "Rudich et al." = I. Rudich and L.-M. Rousseau (two authors); the F₂ bound was already 21 in September and became 23 (Tomar) on 8 Oct. Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

## Standing
| Item | Value |
|---|---|
| Hill baseline (Laderman) | support 153 |
| Best public, submittable now | Smirnov 2013, rank 23, support 139 (+14 points) |
| Best in hand | rank 23, support 138 (+15), attribution to C. Sharma et al. unresolved |
| Target | support 137 at rank 23 (or rank 22) |
| Found | nothing below 138 |
| Running now | nothing |

## Everything done
| # | What we did | Method | Result | Verdict |
|---|---|---|---|---|
| 1 | Verify the handover bundle and the 3 uploaded archives | Exact check of all 729 identities | All schemes valid. The 3 archives hold the same byte-identical 138. Laderman = 153 (hill baseline), Smirnov = 139. | Done |
| 2 | Review the hill spec; build submission package | Format and rule check | Smirnov 139 and the 138 both pass every rule; two ready-to-submit dirs. Nothing submitted yet. | Ready |
| 3 | Audit of inherited tools | Re-derivation mod p | Mirror symmetry needs scaling λ=(−2)^k; all-ones core planting and unscaled mirror valid only mod 3 (silent empty searches). Mod-7 lead reopened. | Bugs found |
| 4 | Mirror-symmetric exact SAT (k=1), budget 137 | SAT at p=5, p=7 | 20/20 UNSAT at each prime. | No 137 |
| 5 | Mirror-symmetric exact SAT (k=2), p=5 | SAT, 7-min cap | 3 UNSAT, 42 timeouts. | Inconclusive |
| 6 | Rebuild any 4 products of the 138, mod 3 | Exhaustive SAT | 8855/8855 subsets UNSAT (4465 orbit reps), 23.7 CPU-h. | No 137 |
| 7 | Rebuild any 4 products of the 138, mod 5 | Exhaustive SAT | 8855/8855 UNSAT, 112 CPU-h. | No 137 |
| 8 | Flip-graph search from schoolbook (no Smirnov input) | Mod-3 flips + basis descent | Rank 23 in 16/28 seeds; best 143. Could not reach 139/138 (calibration fail). The 143's core = Smirnov's core. | Drifts to Smirnov |
| 9 | Population of 70 walks → classify cores → plant | Flip graph + core classifier | 47 rank-23 schemes; 8 core classes. 7 are new (best 144–162) but share Smirnov's block shape; none improved. Planting tool works only on Smirnov's core. | No gain |
| 10 | Rebuild any 4 products of C01 (new-core 144), mod 3 | Exhaustive SAT | 8855/8855 UNSAT, 33.4 CPU-h. A non-Smirnov core does not descend locally. | No gain |
| 11 | Column generation (from pasted ideas) | Exact CPU pricing over all ternary products | Pricing exact and fast (3–6 s). LPs vacuous: rank LP = 1, support LP ≤ 27. Integer step re-finds only Smirnov. | Vacuous |
| 12 | Recombination MIP over 1296 symmetric copies | Integer program, 17,496 columns | Could not find even the known 139 in 15 min (calibration fail). | Tool unusable |
| 13 | Rank-22 search mod 5 | Mod-5 flip walker | From schoolbook: stuck at 27 (calibration fail). From rank 23: 45 seeds × 10M steps, no rank 22. | No rank 22 |
| 14 | Speed up the exact sweeps | Kruskal uniqueness filter + span restriction | 72–90% of instances proven UNSAT without SAT; rest ~2.5× faster. 5-product sweep: ~208 h → 5.7 h. | ~36× faster |
| 15 | Rebuild any 5 products of the 138, mod 3 | Exhaustive (Kruskal + SAT) | 33649/33649 UNSAT (27538 by Kruskal, 3066 reps by SAT), 5.72 h wall. | No 137 |
| 16 | Literature check (Oct 2026) | Search | Rank ≥ 22 proven for integer schemes (Rudich et al., arXiv 2610.01639). Mod-3 flip-graph frameworks already published. | Context |

## What is now proven about the 138 (mod 3)
No scheme with support ≤ 137 differs from it in 5 or fewer products. Mod 5 is proven only for 4 or fewer.

## Open options
- 5-product rebuild mod 5 (covers denominators divisible by 3): est. 1–2 days locally, to be measured.
- 6-product rebuild mod 3 (100,947 subsets): not yet estimated.
- Finish the 42 open k=2 symmetric instances at p=5.
- A 137 far from the 138: needs a search method not yet built.
