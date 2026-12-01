# Paper version 1.3 (draft): the parts that concern Phase 12 (review excerpt, generated from paper/PAPER.md and paper/build_log.json)

Part A lists the 60 statements that the build changed or added outside Section 16 (old text at the anchor, then the new text, with the section in which it stands). Part B is Section 16 in full (the Phase 12 report with section and table references renumbered).

## Part A: statements changed or added outside Section 16

### A1. In: Searching for sparser rank-23 schemes for 3x3 matrix multiplication: a record of methods, certificates and failures

OLD: Version 1.2, 3 November 2026; it corrects version 1.0 of 30 October 2026 and version 1.1 of 2 November 2026 as listed in ERRATA.md. Computations ran from 4 to 28 October 2026 on one 8-core desktop computer.

NEW: Version 1.3 (draft), 17 November 2026; it extends version 1.2 of 3 November 2026 by Phases 9 to 12 (Sections 13 to 16); the corrections to versions 1.0 and 1.1 are listed in ERRATA.md. Computations ran from 4 October to 17 November 2026: Phases 1 to 11 on one 8-core desktop computer, and Phase 12 on a shared GPU node with exact computations beside the walks. One registered run of Phase 12 was pending at this date (Section 16.3).

### A2. In: Abstract

OLD: and three further phases on 3 and 4 November 2026.

NEW: and three further phases on 3 and 4 November 2026. A twelfth phase, begun on 14 November 2026, ran flip-graph walks on a GPU with exact computations beside them; one registered run of that phase was pending when this version was written (Section 16).

### A3. In: Abstract

OLD: The three later phases added exact methods

NEW: Phases 9 to 11 added exact methods

### A4. In: Abstract

OLD: was found in any of the eleven phases.

NEW: was found in any of the twelve phases. In Phase 12 one flip-graph walk modulo 3, from a scheme of a published collection that does not derive from the 138, reached support 138 on the support pattern of the 138; its states lift to exact schemes of known classes, and no walk was recorded below 138 (Section 16).

### A5. In: Abstract

OLD: have no solution (Sections 14 and 15).

NEW: have no solution (Sections 14 and 15). Phase 12 extended the exact closure of Smirnov's flip component over the dyadic rationals (grid of denominator 8, numerators at most 64) from cap 144, reached in Phase 6, to cap 145, again without a scheme of support 138 or less (Section 16).

### A6. In: Abstract

OLD: A later re-verification in the Lean 4 proof assistant (Section 20) checked the main claims

NEW: A re-verification in the Lean 4 proof assistant (Section 20), which predates Phase 12 and does not cover it, checked the main claims

### A7. In: 1.1 The problem

OLD: All computations ran on one 8-core desktop.

NEW: The computations of Phases 1 to 11 ran on one 8-core desktop; Phase 12 added flip-graph walks on a shared GPU node (Section 16).

### A8. In: 1.4 Questions and course of the study

OLD: The work ran in eight phases between 4 and 28 October 2026.

NEW: The work ran in twelve phases. The first eight ran between 4 and 28 October 2026; Phases 9 to 11 followed on 3 and 4 November 2026 and Phase 12 from 14 November 2026, with one registered run still pending at this version (Sections 13 to 16).

### A9. In: 1.4 Questions and course of the study

OLD: and Phases 7 and 8 together prepared computations for a cluster.

NEW: and Phases 7 and 8 together prepared computations for a cluster. Phase 9 (3 November) classified the family of support-138 schemes on the pattern of R. Phase 10 (3 and 4 November) added members of that family and exact searches on support patterns. Phase 11 (4 November) ran 50 algorithms and 90 configurations of them from starts that do not derive from R. Phase 12 (from 14 November) went beyond the one desktop of the first question: it ran flip-graph walks on a GPU of a shared node, with exact computations beside them.

### A10. In: 1.5 What we found

OLD: The only known improvement in this regime, from the 139 to the 138, changes 19 of the 23 products once the two schemes are optimally aligned.

NEW: The only known improvement in this regime, from the 139 to the 138, changes 19 of the 23 products once the two schemes are optimally aligned. (Phase 12 found a further route to the 138, a flip-graph walk with no planted core from a collection scheme of support 142; its distance in products was not measured, Section 16.2.1.)

### A11. In: 1.5 What we found

OLD: candidate patterns met by the rebuilds have no solution.

NEW: candidate patterns met by the rebuilds have no solution.

Phase 12 (from 14 November 2026) ran flip-graph walks on a GPU, modulo 3 and modulo 2, from starts that do not derive from R and from R itself (Section 16). One walk of 262,144 in one run, from a scheme of the collection of Heule, Kauers and Seidl (support 142 after a change of basis, Section 5.6.2), reached support 138 modulo 3. Its states are the scheme of R modulo 3 and lift to exact schemes in the classes of R and A, which are one scheme modulo 3. The 138 had been reached before without starting from R, by the inherited walks with Smirnov's core planted (Sections 3.3.6 and 5.1.1); what is new is a flip-graph walk with no planted core from a start allowed by the rule of Section 9.3. It happened once: no other walk of Phase 12 from such a start reached 138, and statements that such starts reach 139 at best hold for Phases 1 to 11. No walk was recorded at support 137 or below or at rank 22. Phase 12 also closed Smirnov's flip component over Z[1/2] at cap 145, on the dyadic grid of Section 11.4.3, where it contains no 138, and ran one of the three strata of the six-product rebuilds of R modulo 3 at budget 137: 7,214 of its 7,219 instances are UNSAT without certificate and 5 are undecided. A registered long run of Phase 12 was pending when this version was written.

### A12. In: 1.5 What we found

OLD: and in Phase 11 the controls of 11 of the 50 strict-track algorithms failed (Section 15).

NEW: and in Phase 11 the controls of 11 of the 50 strict-track algorithms failed (Section 15). In Phase 12 the host stopped one GPU run before its final checks, and no solver-run positive control of the six-product rebuild passed (Sections 16.5 and 17.11).

### A13. In: 1.5 What we found

OLD: | the 138 | none found | inherited, origin unresolved, not ours to claim |

NEW: | the 138 | none found | inherited, origin unresolved, not ours to claim; Phase 12 reached its scheme modulo 3 from a collection scheme of support 142 (Section 16), which does not settle its origin |

### A14. In: 1.5 What we found

OLD: exact closure over Z[1/2] at cap 144 |

NEW: exact closure over Z[1/2] at cap 144, extended to cap 145 on the same grid in Phase 12 (Section 16.2.4) |

### A15. In: 1.5 What we found

OLD: | 50 algorithms and 90 configurations from starts independent of the 138, best support 139 | not audited | negative search results, many of them samples |

NEW: | 50 algorithms and 90 configurations from starts independent of the 138, best support 139 | not audited | negative search results, many of them samples |
| GPU flip-graph walks with plus transitions from independent starts and from R (Phase 12): one walk reached a known 138 modulo 3, none was recorded lower | Kauers and Moosbauer 2023; Arai, Ichikawa and Hukushima 2024; earlier GPU flip-graph searches not audited | a known scheme found again by a new route, once; otherwise negative; the walks are samples |

### A16. In: 1.6 Outline of the paper

OLD: 90 configurations of them and 11 methods that start from R. Section 17 collects

NEW: 90 configurations of them and 11 methods that start from R. Section 16 covers Phase 12, with flip-graph walks on a GPU, the lifting of their states to exact schemes, and the exact computations run beside them. Section 17 collects

### A17. In: 4. Methods, instruments and conventions

OLD: Every computation ran on one Windows machine with 8 logical cores and 16 GiB of RAM, with no GPU and no remote compute. This limit shaped the design.

NEW: Every computation of Phases 1 to 11 ran on one Windows machine with 8 logical cores and 16 GiB of RAM, with no GPU and no remote compute. This limit shaped the design. Phase 12 is the exception: its walks ran on one GPU at a time of a shared Linux node with eight GPUs, and its exact computations on up to 16 cores of that node (Section 16.1).

### A18. In: 9.7.6 Methods 110 and 111: the structure of the flip graph

OLD: beyond that the dyadic picture is open.

NEW: beyond that the dyadic picture was open at that time (the component was closed at cap 144 in Phase 6 and at cap 145 in Phase 12; Sections 11.4.3 and 16.2.4).

### A19. In: 9.7.8 What slice S2 shows

OLD: The second is an exact Z[1/2] BFS from Smirnov's scheme at caps 145 to 150 on a larger machine, at about 2.6 KB per state.

NEW: The second is an exact Z[1/2] BFS from Smirnov's scheme at caps 145 to 150 on a larger machine, at about 2.6 KB per state (cap 145 was closed in Phase 12, Section 16.2.4).

### A20. In: 11.4.3 The exact dyadic flip component of Smirnov's 139

OLD: At cap 145 the run is a sample and decides nothing beyond the states it saw. Closing cap 145 needs about 10 GB per 4 M states, and it remains an item for a larger machine.

NEW: At cap 145 this run was a sample and decided nothing beyond the states it saw; closing cap 145 needed about 10 GB per 4 M states, more than this machine had. Phase 12 closed cap 145 on a larger machine, on the same grid and with the same answer: 16,412,789 states, lowest support 140 besides the seed, no rank drop (Section 16.2.4).

### A21. In: 11.5.2 Results

OLD: It says nothing about basins that contain no known scheme, about caps above start support plus 8, or about exact schemes over the integers.

NEW: It says nothing about basins that contain no known scheme, about caps above start support plus 8, or about exact schemes over the integers. These limits matter in practice: in Phase 12 a walk with plus transitions at cap 165/170 reached the 138 from one of these starts, the collection scheme of support 142 in a non-perfect cell (Section 16.2.1).

### A22. In: 11.9 What Phase 6 changes

OLD: The second is local search with the support-capped move set of flips, reductions and bounded plus excursions from any known scheme mod 3:

NEW: The second is local search with the support-capped move set of flips, reductions and bounded plus excursions from any known scheme mod 3, closed for that move set at the caps and excursion depths enumerated:

### A23. In: 11.9 What Phase 6 changes

OLD: and the barrier from Smirnov's 139 exceeds every cap tested.

NEW: and the barrier from Smirnov's 139 exceeds every cap tested. In Phase 12 a walk with caps of 165 and 170 and no bound on the steps spent at rank 24 reached the 138 from a collection scheme of support 142 (Section 16.2.1).

### A24. In: 11.9 What Phase 6 changes

OLD: BFS at caps 145 to 150 on a larger machine, the theoretical question

NEW: BFS at caps 145 to 150 on a larger machine (cap 145 was closed in Phase 12, Section 16.2.4), the theoretical question

### A25. In: 12.4.2 The job families and why each was chosen

OLD: | J2 dyadic BFS closure | is the 138 reachable from Smirnov's 139 over Z[1/2] at caps 145 to 148? |

NEW: | J2 dyadic BFS closure | is the 138 reachable from Smirnov's 139 over Z[1/2] at caps 145 to 148? (cap 145 was closed in Phase 12, Section 16.2.4) |

### A26. In: 12.4.2 The job families and why each was chosen

OLD: At cap 145 the desktop run was truncated at about 1.5 million states (1,187,006 of them at support 145) without reaching the target.

NEW: At cap 145 the desktop run was truncated at about 1.5 million states (1,187,006 of them at support 145) without reaching the target. Phase 12 closed cap 145 on a larger machine, with no 138 and no rank drop (Section 16.2.4); caps of 146 and above remain.

### A27. In: 12.4.4 The open problems

OLD: and the flip basins of all 318 known schemes are closed modulo 3 with floors of at least 139.

NEW: and the capped pure-flip basins of all 318 known schemes are closed modulo 3, with floors of at least 139 except the 138's own (Section 11.5); with plus transitions and a higher cap, a walk of Phase 12 reached the 138 from one of them (Section 16.2.1).

### A28. In: 12.4.4 The open problems

OLD: and the missing piece is a disk-backed or parallel BFS for caps of 147 and more (job J2).

NEW: and the missing piece is a disk-backed or parallel BFS for caps of 147 and more (job J2). Phase 12 has since closed cap 145 with the same answer (Section 16.2.4), so cap 146 is the first open cap.

### A29. In: 13.5 What Phase 9 changes

OLD: so they share the unresolved provenance of R (Section 12.1.6).

NEW: so they share the unresolved provenance of R (Section 12.1.6). In Phase 12, exact schemes in the classes of R and A were also obtained from an independent start, by a walk modulo 3 and Hensel lifting; R and A are one scheme modulo 3, so the class of each lift is fixed by the lifting and not by the walk (Section 16.2.1).

### A30. In: 15.10 Points, and what Phase 11 changes

OLD: reached support 139 at best, within the coverage stated in Section 15.9.

NEW: reached support 139 at best, within the coverage stated in Section 15.9. A walk of Phase 12 later reached support 138 from such a start (Section 16.2.1).

### A31. In: 17. Failures, errors and corrections

OLD: a final subsection describes the failures of Phases 9 to 11, which the records do not cover.

NEW: a final subsection describes the failures of Phases 9 to 12, which the records do not cover.

### A32. In: 17.1 Sources of the failure record

OLD: The failures of Phases 9 to 11 are not among these records. They are taken from the limits sections of the Phase 9 to 11 reports and from the amendment and correction lines of the Phase 11 ledger,

NEW: The failures of Phases 9 to 12 are not among these records. They are taken from the limits sections of the Phase 9 to 12 reports, from the amendment and correction lines of the ledger and, for Phase 12, from its pre-registration and review ledgers,

### A33. In: 17.4 Solver and platform crashes and their workarounds

OLD: All work after the inherited lanes ran on one Windows desktop with 8 logical cores, 16 GiB of RAM, no GPU and no remote compute; solver throughput saturated at 6 worker processes (README.md).

NEW: All work of Phases 1 to 11 after the inherited lanes ran on one Windows desktop with 8 logical cores, 16 GiB of RAM, no GPU and no remote compute; solver throughput saturated at 6 worker processes (README.md). Phase 12 also used a shared GPU node, whose watchdog stopped one job (Section 17.11).

### A34. In: 17.4.2 Operating system and process control

OLD: extending it is estimated at about 10 GB per 4M states (phase6/RESULT_phase6.md).

NEW: extending it is estimated at about 10 GB per 4M states (phase6/RESULT_phase6.md). The component was closed at cap 145 in Phase 12 on another machine (Section 16.2.4).

### A35. In: 17.9 Counts of failure records

OLD: the failures of Phases 9 to 11 are described in the last subsection without record counts.

NEW: the failures of Phases 9 to 12 are described in the last subsection without record counts.

### A36. In: 17.10 Lessons

OLD: ### 17.11 Failures in Phases 9 to 11

NEW: ### 17.11 Failures in Phases 9 to 12

### A37. In: 17.11 Failures in Phases 9 to 12

OLD: Phases 9 to 11 kept their own records, the limits sections of their reports and, for Phase 11, the amendment and correction lines of the hash-chained ledger; Sections 13.4, 15.2 and 15.9 give the details, and we summarise them here by the kinds used above.

NEW: Phases 9 to 12 kept their own records: the limits sections of their reports, for Phases 11 and 12 the amendment and correction lines of the hash-chained ledger, and for Phase 12 its pre-registration and review ledgers; Sections 13.4, 15.2, 15.9 and 16.5 give the details, and we summarise them here by the kinds used above.

### A38. In: 18.1 What is proven

OLD: | Smirnov's flip component over Z[1/2] is closed at cap 144 and contains no 138 | exhaustive search | 11 |

NEW: | Smirnov's flip component over Z[1/2], on the grid of denominator 8 with numerators at most 64, is closed at cap 144 and at cap 145 and contains no 138 and no rank drop | exhaustive search | 11, 16 |

### A39. In: 18.1 What is proven

OLD: with reference to the weak connectivity of the full flip graph (Kauers and Moosbauer 2023; Section 11).

NEW: with reference to the weak connectivity of the full flip graph (Kauers and Moosbauer 2023; Section 11). Phase 12 observed an instance, once: the capped pure-flip basin of a collection scheme of support 142 does not reach 138, but a walk with plus transitions at a higher cap reached the 138 from it (Section 16.2.1).

### A40. In: 18.2 What is observed but not proven

OLD: the lowest support any of them reached was 139, and the two tracks scored 0 points (Section 15). These searches agree.

NEW: the lowest support any of them reached was 139, and the two tracks scored 0 points (Section 15). In Phase 12, GPU walks with plus transitions reached support 138 once from such a start, a collection scheme of support 142 whose capped pure-flip basin does not reach 138, on the pattern of R; no other walk from a start that does not derive from R went below 139, and no walk was recorded below 138 (Section 16). These searches agree: none went below support 138.

### A41. In: 18.2 What is observed but not proven

OLD: | Flip-graph walker, mod 3 | validity perfect; cannot reach the 139 or the 138 from a cold start | weak |

NEW: | Flip-graph walker, mod 3 | validity perfect; cannot reach the 139 or the 138 from a cold start | weak |
| GPU flip-graph walker with plus transitions, mod 3 and mod 2 (Phase 12) | controls passed: 139 from the schoolbook scheme, 138 from the family of R | used as a sample: not found at the depth reached |
| Six-product rebuild SAT with span restriction, mod 3 (Phase 12) | no solver-run positive control passed (one run with glucose4 timed out); a control by assignment and a five-product UNSAT reproduction passed | search result only, not a certificate |

### A42. In: 18.2 What is observed but not proven

OLD: The one improvement known in this regime, from Smirnov's 139 to the 138, changed 19 of the 23 products

NEW: The one improvement in this regime whose distance we measured, from Smirnov's 139 to the 138, changed 19 of the 23 products

### A43. In: 18.2 What is observed but not proven

OLD: No flip walk reduced the rank below 23. In Phase 4,

NEW: No flip walk reduced the rank below 23; the GPU walks of Phase 12, which are samples, recorded no such state either (Section 16). In Phase 4,

### A44. In: 18.5 What the evidence implies about a rank-22 scheme

OLD: No flip walk found a reduction in 5,331,200,000 moves.

NEW: No flip walk found a reduction below rank 23, neither in the 5,331,200,000 moves of Phase 4 nor in the GPU walks of Phase 12 (Section 16).

### A45. In: 18.3 What was not covered

OLD: A support-137 scheme far from every known scheme lies outside every neighbourhood certificate we hold.

NEW: Phase 12 ran one of the three strata of the general six-product rebuild of the 138 modulo 3 (7,219 of 16,359 orbit representatives): 7,214 are UNSAT without certificate and 5 are undecided, so this is a search result and not a certificate (Section 16.2.3). A support-137 scheme far from every known scheme lies outside every neighbourhood certificate we hold.

### A46. In: 18.3 What was not covered

OLD: had not been run, because we judged that it needed far more compute than one desktop (Section 5).

NEW: had not been run, because we judged that it needed far more compute than one desktop (Section 5).

Phase 12 left three things open: the long strict run registered for its second block, the 5 undecided instances and the 9,140 orbit representatives of the two strata of the six-product rebuild that were not run, and any further walk at the configuration of the one run that reached 138, which neither the ladder nor the registered long run tests (Section 16).

### A47. In: 18.4 What the evidence implies about a support-137 scheme

OLD: under rank-24 excursions, and inside its own support pattern (Section 12).

NEW: under rank-24 excursions, and inside its own support pattern (Section 12). The statement about excursions holds for the depths and caps that were enumerated. In Phase 12, sampled walks with plus transitions from the family of R at caps 150/155 to 170/175 (1.30 x 10^14 walk steps) recorded no state below 138, nor did the one walk that reached the 138 from a collection scheme of support 142 (Sections 16.2.1 and 16.2.2); these are samples, not an enumeration.

### A48. In: 18.4 What the evidence implies about a support-137 scheme

OLD: The only known improvement changed 19 of 23 products, every objective-driven search ends in one core class whose floor is the 138, and every basin we enumerated has a floor of 139 or more outside the basin of the 138.

NEW: The only improvement whose distance we measured changed 19 of 23 products, every objective-driven search ends in one core class whose floor is the 138, and every capped pure-flip basin we enumerated has a floor of 139 or more outside the basin of the 138; the one walk that reached 138 from another basin (Phase 12) used plus transitions and arrived at the 138 itself.

### A49. In: 18.6 Open problems and the computations we recommend next

OLD: The answer is no at cap 144, and a cap of 145 or more needs at least 10 GB.

NEW: The answer is no at cap 144 and, since Phase 12, at cap 145, on the dyadic grid of Section 11.4.3 (Section 16.2.4); higher caps are open.

### A50. In: 18.6 Open problems and the computations we recommend next

OLD: Fourth, a disk-backed or parallel breadth-first search over Z[1/2] for caps of 147 and above. At cap 145 the dyadic component from Smirnov's 139 had grown beyond 1.5 million states without a 138 (Section 11).

NEW: Fourth, a breadth-first search over Z[1/2] at caps of 146 and above, disk-backed or parallel from cap 147 on. At cap 145 the dyadic component from Smirnov's 139 closed in Phase 12 with 16,412,789 states and no 138 (Section 16.2.4).

### A51. In: 18.6 Open problems and the computations we recommend next

OLD: a closed component without the 138 would extend the negative answer of cap 144.

NEW: a closed component without the 138 would extend the negative answer of cap 145.

### A52. In: 18.8 Conclusion

OLD: We searched on one 8-core desktop for a rank-23 scheme for 3x3 matrix multiplication with support at most 137, and for a scheme of rank 22.

NEW: We searched, on one 8-core desktop in Phases 1 to 11 and on a shared GPU node in Phase 12, for a rank-23 scheme for 3x3 matrix multiplication with support at most 137, and for a scheme of rank 22.

### A53. In: 18.8 Conclusion

OLD: Fifty further algorithms, run in Phase 11 from starts that do not derive from the 138, reached support 139 at best.

NEW: Fifty further algorithms, run in Phase 11 from starts that do not derive from the 138, reached support 139 at best. In Phase 12 one flip-graph walk modulo 3 from such a start reached support 138, on the pattern of R and in known classes; it happened once, and no walk was recorded below 138 (Section 16). One registered run of Phase 12 was pending when this version was written.

### A54. In: 18.8 Conclusion

OLD: The only known improvement in this regime changed 19 of 23 products,

NEW: The only improvement in this regime whose distance we measured changed 19 of 23 products,

### A55. In: 18.8 Conclusion

OLD: or compute far beyond one desktop.

NEW: or compute far beyond what was used here.

### A56. In: 19.1 What the archive contains

OLD: the package of computations prepared for a cluster (hpc),

NEW: the package of computations prepared for a cluster (hpc), the Phase 11 directory with the hash-chained ledger (phase11_methods/ledger.jsonl), which also holds the entries of Phase 12, the Phase 12 directory (phase12_gpu: pre-registration, engine, job scripts, result files, and the council and code-review ledgers),

### A57. In: 19.2 Software

OLD: All programs are written in Python 3.11 or in C.

NEW: All programs of Phases 1 to 11 are written in Python 3.11 or in C. Phase 12 adds a CUDA kernel with a Python driver (flipgpu_kernel.cu and flipgpu.py in phase12_gpu, hashes in ENGINE_SHA256.json), which need an NVIDIA GPU, CuPy and the CUDA toolkit, and bfsdy12.c, a copy of bfsdy.c that differs only in a compile option for the size of the hash table.

### A58. In: 20.4 Claims re-checked on 2 November

OLD: and the component of Smirnov's 139 over Z[1/2] at cap 144 from Phase 6, were re-implemented in compiled Lean from the documented move sets of the original programs (level N).

NEW: and the component of Smirnov's 139 over Z[1/2] at cap 144 from Phase 6, were re-implemented in compiled Lean from the documented move sets of the original programs (level N). The cap-145 closure of Phase 12 is not re-verified in Lean; its control reproduced the cap-144 figure of 900,515 states before it ran (Section 16.2.4).

### A59. In: 15.1 Design: tracks, registration and the ledger

OLD: The ledger file now holds 556 entries. Entries 546 to 556 were appended

NEW: The ledger file now holds 568 entries. Entries 546 to 568 were appended

### A60. In: 17.11 Failures in Phases 9 to 12

OLD: (end of Section 17.11)

NEW: Phase 12. Section 16.5 lists the limits and deviations of Phase 12; we summarise them by the same kinds. Defects in instruments. The first review of the GPU engine found eight issues (four to fix and four nits), all fixed before the controls. Three of the 13 named starts of the first strict start file lie above every cap, so their walks stayed above the caps and took no part in the search in the first two strict runs; starts above their cap had already caused a scope error in a figure of Phase 6 (Section 11.5.2). Crashes, platform and budgets. The watchdog of the shared node stopped one GPU run (G02) after 10.8 of 11.7 wall hours, before its end-of-run checks and without a summary; its records were checked offline, and its depth is not known (Section 16.2.1). The outputs of another run were not copied back by its own job, the second ladder rung ran on GPUs shared with other jobs, and no solver-run positive control of the six-product rebuild passed (the one run, with another solver on the desktop, timed out), so that sweep rests on two weaker controls (Section 16.2.3). Deviations from the registration. The duty and the choice of GPU were changed with the user's approval, and in one job the higher duty was spent as depth, outside the condition of that approval. Rules. The registered rule of the first ladder rung carried the reference configuration forward although both alternatives ranked above it, and the futility rule was ambiguous about earlier events; its reading was fixed after the first ladder rung, with the result of G02 known, and one of three reviewers reads it the other way (Section 16.3). The long strict run registered for Block 2 had not been run when this version was written.

## Part B: Section 16 in full

## 16. Phase 12: GPU flip-graph walks, lifting, and the CPU work beside them

This section follows the Phase 12 report (phase12_gpu/RESULT_phase12.md), which make_report12.py generates from the result files under phase12_gpu and from ledger entries 546 to 568 (phase11_methods/ledger.jsonl, head b247844620e9be98), which are dated 14 to 17 November 2026. Paths are relative to phase12_gpu.

### 16.1 Engine, hardware, starts and controls

Engine. The engine (flipgpu_kernel.cu, flipgpu.py) runs one random walk per CUDA thread on rank-23 and rank-24 schemes over F3 or F2. A walk moves by flips, by reductions (a vanishing product or a merge of two products lowers the rank) and by plus transitions, which raise the rank by one (Arai, Ichikawa and Hukushima 2024). A plus transition is tried with the plus probability at each step at which the rank is below the rank cap of 24. A cap is written as a pair such as 155/160: the support cap of the walk and the higher cap for the result of a plus transition. Supports of walk states are supports modulo p. At the end of each completed run the driver checks exactly a random sample of 4,096 current walk states, the lowest best states up to its nbest limit (200 in G00 to G02, 2,000 from G03 on; PREREG_phase12.md) and every recorded state. G02 ended before these checks, and its records were checked offline (Section 16.2.1). Two read-only review rounds of the engine (SOL_LEDGER.md) found no blocker; the eight findings of round 1 were fixed and round 2 approved the code.

Hardware. The walks ran on one GPU at a time of a shared node with eight NVIDIA H100 GPUs (GPU 1 for G00 to G02; from G03 on a GPU chosen by free memory, Section 16.5), one job at a time, under a wrapper of the node whose watchdog stops a job when its GPU has less than 6 GB of memory free. Busy time is the time the GPU kernel runs; the driver sleeps between launches so that busy time is a fixed share of wall time, the duty (0.5 for G00 to G02, 0.9 from G03 on; Section 16.5). The exact computations beside the walks used up to 16 CPU cores of the same node, and part of the six-product sweep ran on the local desktop.

Starts. The strict start file (starts/starts_strict.npz) holds 17,389 rank-23 schemes: the 17,376 schemes of the collection of Heule, Kauers and Seidl, which share 50 percent of the walks, and 13 named schemes with 3.85 percent of the walks each: the four support-139 schemes (Smirnov's, Lane A, c235e and class D), two collection schemes in the bases in which their support is 142 (hks142_C01 and hks142_nonperfect; Section 5.6.2), Laderman's scheme and six cyclic schemes (bilr). None derives from R; all are starts allowed by the independence rule of Section 9.3. Among the named starts is Smirnov's 139, whose planted core gave the 138 in the inherited work (Section 3.3.6); the start of the walk that reached 138 in Phase 12 lies outside Smirnov's core class (Section 16.2.1). Most walks from a 139 seed have best support 139, so counts at 139 are split by start category in Section 16.2. Three of the cyclic schemes (bilr_addtlone, bilr_addtltwo, bilr_zfzt; supports 186, 186 and 201, PREREG_phase12.md) lie above every cap: their walks take only flips that do not raise the support, cannot take a plus transition and stay above the caps. They hold 11.5 percent of the walks of G01 and G02. This was found by council round 1 after G01 had run. The second version of the file (starts_strict_v2.npz and its F2 copy), used by G04 and by every Block 2 unit, gives these three weight 0, the other ten named schemes 4.35 percent each and the collection 56.5 percent. The R track starts from 18 schemes of the family of R (starts/starts_R.npz).

Controls. Table 16.1 gives the controls of job 8fa52158 (PREREG_phase12.md); every exact check passed. In the R family control 260,353 walks have best support 138; the last column counts walks with at least one accepted move at rank 23, not walks that reached a given support.

| run | walks | walk steps | steps per busy second | lowest support at rank 23 | walks with an accepted move at rank 23 |
|---|---|---|---|---|---|
| schoolbook over F3 | 65,536 | 2.70 x 10^11 | 3.02 x 10^9 | 139 | 115 |
| R family over F3 | 262,144 | 3.65 x 10^11 | 4.12 x 10^9 | 138 | 262,077 |
| schoolbook over F2 | 65,536 | 2.42 x 10^11 | 3.70 x 10^9 | 139 | 4,458 |
| strict starts over F3 | 262,144 | 3.12 x 10^11 | 3.47 x 10^9 | 139 | 250,764 |

### 16.2 Block 1

Block 1 is four registered runs: two strict runs over F3 (G01, G02), restarts from the family of R (G03) and one strict pilot over F2 (G04). Table 16.2 gives each run's registered configuration, its depth and its outcome. The shares of accepted flips and of flip tries that found no partner are given with the walk steps, because most steps are tries that do not move the walk.

| run | track | field | start file | cap / plus cap | T range | plus probability | seed | walk steps | busy GPU hours | accepted / no-partner share of tries (percent) | walks at rank 24 at the end (percent) | lowest support at rank 23 | lowest recorded rank | records | exact checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G01 | strict | F3 | starts_strict.npz | 155 / 160 | 0.3 to 2.0 | 0.002 | 101 | 5.57 x 10^13 | 5.7 | 4.2 / 72.4 | 88.2 | 139 | none recorded | 0 | all passed |
| G02 | strict | F3 | starts_strict.npz | 165 / 170 | 0.5 to 3.0 | 0.0005 | 102 | not recorded | not recorded (at most 5.4) | not recorded | not recorded | 138 | 23 | 257 | end-of-run checks did not run; 257 records lifted and verified offline |
| G03 | R allowed | F3 | starts_R.npz | three caps, table of Section 16.2.2 | 0.3 to 1.5 | three values, table of Section 16.2.2 | 2001 to 2034 | 1.30 x 10^14 (34 restarts) | 10.1 | 3.1 / 75.9 | 99.1 | 138 | 23 | 204,562 | all passed |
| G04 | strict | F2 | starts_strict_f2_v2.npz | 155 / 160 | 0.3 to 2.0 | 0.0005 | 301 | 5.06 x 10^13 | 2.8 | 5.1 / 67.5 | 99.7 | 139 | none recorded | 0 | all passed |

The shares of tries and the rank-24 shares of Table 16.2 are taken over all walks. In G01 about 30,247 walks (by the start weights) belong to the three starts above the caps; they cannot take a plus transition and stay at rank 23. Among the other walks of G01 about 99.7 percent were at rank 24 at the end, as in G04, whose start file leaves these starts out.

Table 16.3 splits the first-best states of the strict runs by start category (a walk's first-best state is the first state at which it reached its lowest support at rank 23). Most best states at 139 belong to walks that started at a 139 seed.

| run | census | walks from the four 139 seeds / of them with best support 139 | walks from the other named starts / best at 139 or below | walks from the collection / best at 139 or below | distinct collection starts reaching 139 |
|---|---|---|---|---|---|
| G01 | final checkpoint | 40,209 / 39,525 | 90,288 / 363 | 131,647 / 6,196 | 3,402 |
| G02 | checkpoint of 16:35Z, 9 minutes before the stop | 40,450 / 40,232 | 91,076 / 2,299 | 130,618 / 16,555 | 8,856 |
| G04 | final checkpoint | 45,782 / 45,628 | 68,190 / 2,243 | 148,172 / 15,342 | 8,357 |

#### 16.2.1 Support 138 on the strict track (G02)

One walk of the 262,144 in G02 (walk 17629) reached rank 23 at support 138 modulo 3. Its start, by the start field of its records, is hks142_nonperfect: the collection scheme 12a3b2djm4n/i49w199c23ci-000 in the basis of Section 5.6.2, in which its support is 142. The run wrote 257 distinct coefficient arrays of this walk, all at rank 23 and support 138 and all on one raw support pattern, which is the pattern of R up to the slot and basis permutations of the census (results/G02/rc/census.json: 1 raw pattern, 0 off R by canonical key). Each was re-checked modulo 3 without the engine (audit/verify_modp.py), Hensel-lifted to an exact scheme and checked with verify.py: 257 lifted, 257 verified. A direct test shows that the walk reached the scheme of R modulo 3 (audit/g02_vs_R.py, results/G02/lc/vs_R_mod3.json): up to the order and scaling of products the arrays are 2 schemes (231 and 26 arrays), and each is the image of R modulo 3 under one of the 1,296 slot and basis permutations combined with diagonal sign changes. By trace fingerprint 40 lifts lie in the class of R (j = 1) and 217 in the class of A. R and A are one scheme modulo 3 (Section 12.2.1), and lifts of the same group of arrays fall into both classes (194 in the class of A and 37 in the class of R among the 231; 23 in the class of A and 3 in the class of R among the 26), so the class of a lift is fixed by the choices of the lifting, not by the walk.

Scope. The start is allowed by the independence rule (Section 9.3) and lies outside the core class of Smirnov's scheme (Section 5.6.2). It is one of the 318 starts of the Phase 6 basin census, whose pure-flip basins at a cap of the start support plus 8 have floors of 139 or more outside the basin of the 138 (Section 11.5), and one of the two collection schemes of support 142 for which every four-product rebuild modulo 3 at budget 141 is UNSAT (Section 5.6.2). The walk used plus transitions and a cap of 165/170, outside the move set of the census. The certificate concerns only schemes that differ from the start in at most four products, so it implies that the 138 differs from this start in at least five. Both results stand as stated; the walk shows concretely what they do not bound. The 138 itself had been reached before without starting from R, by the inherited walks with Smirnov's core planted, which were rerun as gates in Phase 1 (Sections 3.3.6 and 5.1.1). What is new is the route: a flip-graph walk with no planted core, from a collection scheme outside Smirnov's core class. In the scored sweeps of Phases 5 and 11, which used the independence rule, no method reached support 138. In the registration's terms the outcome is known138: a known scheme found again.

It happened once. By the start weights about 10,082 walks of G02 began at this scheme and one reached 138; none of about as many in G01 did, and none of the about 11,398 in each of the 15 ladder units of Block 2 (other settings, 30,000,000 steps per walk). The path of the walk was not recorded.

What the stop means. The host watchdog stopped G02 after 10.8 of its 11.7 wall hours (ledger 556). Its end-of-run checks did not run: the sample of 4,096 walk states and the best states were not checked, and its step and move counters and its busy time were lost, so its depth is not known; at duty 0.5 the wall time bounds the busy time by 5.4 hours. The statement that G02 recorded nothing at support 137 or below and nothing at rank below 23 rests on its records file up to the stop and on the census of its last checkpoint (16:35Z): 59,086 first-best states at support 139 or below, 1 at 138 on the pattern of R and 59,085 at 139 on the known 139 pattern. For the nine minutes between that checkpoint and the stop the statement rests on the records alone; the driver writes at most one record per walk per 500 steps, so a state below 138 that lasted less than that could have gone unrecorded there.

#### 16.2.2 The R track (G03)

G03 ran 34 restarts of 20 wall minutes from the R family, cycling three caps and three plus probabilities (results/G03). No restart reached support 137 or rank 22; every first-best state at 138 lies on R's pattern. Sampled support 138 records: u00: 70,999 records, 3 raw patterns, 0 off R's pattern; u04: 57,039 records, 3 raw patterns, 0 off R's pattern; u08: 76,524 records, 3 raw patterns, 0 off R's pattern. New support 138 patterns were therefore not observed in first-best, final and sampled states, and the Block 2 condition for R-track hours is not met. Table 16.4 gives the nine cells of cap by plus probability.

| cap / plus probability | restarts | busy GPU hours | walk steps | lowest support | walks at 139 per restart | rank-24 share | off-known patterns at <= 139 / <= 140 | exact checks |
|---|---|---|---|---|---|---|---|---|
| 150 / 0.0001 | 4 | 1.19 | 1.49 x 10^13 | 138 | 11 to 17 | 0.977 | 1 / 4 | all passed |
| 150 / 0.0005 | 4 | 1.19 | 1.60 x 10^13 | 138 | 85 to 104 | 0.996 | 1 / 4 | all passed |
| 150 / 0.002 | 4 | 1.18 | 1.56 x 10^13 | 138 | 355 to 384 | 0.999 | 1 / 4 | all passed |
| 160 / 0.0001 | 3 | 0.89 | 1.07 x 10^13 | 138 | 18 to 22 | 0.976 | 1 / 4 | all passed |
| 160 / 0.0005 | 4 | 1.18 | 1.60 x 10^13 | 138 | 90 to 137 | 0.996 | 1 / 4 | all passed |
| 160 / 0.002 | 4 | 1.19 | 1.52 x 10^13 | 138 | 365 to 388 | 0.999 | 1 / 4 | all passed |
| 170 / 0.0001 | 3 | 0.89 | 1.07 x 10^13 | 138 | 15 to 18 | 0.976 | 1 / 4 | all passed |
| 170 / 0.0005 | 4 | 1.19 | 1.60 x 10^13 | 138 | 81 to 105 | 0.996 | 1 / 4 | all passed |
| 170 / 0.002 | 4 | 1.19 | 1.51 x 10^13 | 138 | 360 to 401 | 0.999 | 1 / 4 | all passed |

#### 16.2.3 Six-product rebuilds of R at budget 137 modulo 3 (stratum 2)

A six-product rebuild frees six of the 23 products of R, keeps the other 17 and asks a SAT solver for a scheme modulo 3 of support at most 137. Of the 100,947 subsets of six products, 68,285 are settled by the Kruskal filter, and the rest reduce under the mirror symmetry to 16,359 orbit representatives (w3/m6_estimate/RESULT_m6_estimate.md). These fall into three strata by the number of freed slots to which the span restriction of Section 4.4.2 applies: 1,308 with none (stratum 0), 7,832 with one (stratum 1) and 7,219 with two (stratum 2). Only stratum 2 was run; the 9,140 representatives of strata 0 and 1 were not. Every one of the 7,219 representatives of stratum 2 was run on the shared node with cadical153 and a wall limit of 1,800 s: 7,214 are UNSAT (without certificate), 5 reached the limit and are undecided, 0 are SAT, and none was left unreached. The undecided sets of freed products are (0, 1, 2, 8, 17, 18); (1, 2, 8, 17, 18, 20); (0, 1, 2, 8, 9, 17); (0, 1, 2, 8, 16, 18); (0, 1, 2, 3, 9, 17) (ledger 559; entries 566 and 568 correct its wording). A second run with glucose4 on the local machine covered 1,328 of the same instances: 1,212 are UNSAT on both machines, 116 timed out locally and are UNSAT on the node, and no answer disagrees.

Controls. No solver-run positive control passed. The control specified for the cost estimate, the instance at budget 138 with freed products (0, 1, 2, 18, 19, 20), whose solution R is known (an instance of stratum 1), ran once with glucose4 on the local machine and timed out at 1,800 s; it was not repeated with cadical153 on the node or on an instance of stratum 2. Neither solver was therefore shown to find a known six-product solution unaided. Two weaker controls passed: with the six freed products of R given as assumptions the budget-138 instance is satisfiable and decodes to R, and a five-product instance of the certified sweep was reproduced as UNSAT (results/m6/m6_ctl_assume.out, m6_ctl_m5_unsat.out). The result is therefore a search result for one of three strata, with 7,214 uncertified UNSAT answers and 5 open instances, and not a certificate. The estimate for the full sweep of all 16,359 representatives is about 4,744 to 38,151 CPU hours (same file; provisional).

#### 16.2.4 Smirnov's flip component at support cap 145

The exact breadth-first search of the flip component of Smirnov's 139 over Z[1/2] (w3/bfsdy12.c, a copy of the campaign's program bfsdy.c that differs only in a compile option for the size of the hash table) works on the grid of entries n/8 with |n| at most 64; a move that leaves the grid or exceeds the support cap is rejected and counted. The registered control reproduced the cap-144 closure of Phase 6 first: 900,515 states and 12,334,474 edges in 718 s (results/W3_bfs/smir144.log). At support cap 145 the component closed with 16,412,789 states and 340,125,713 edges in 13,731 s; 2,113,613,018 moves were rejected above the cap and 1,010,688,569 because they left the grid. The lowest support other than the seed is 140 (histogram 139:1 140:4 141:1796 142:5666 143:292464 144:736882 145:15375976), and no move lowers the rank. Within this grid and at this cap, no state of support 138 or below and no rank drop is reachable from Smirnov's 139. The closure is not re-verified in Lean.

#### 16.2.5 The F2 pilot (G04)

G04 ran 190 wall minutes over F2 from the strict starts (5.06 x 10^13 walk steps, 2.8 busy GPU hours, plus probability 0.0005, not calibrated on F2). Its lowest support at rank 23 is 139 mod 2, with 0 records at 138 or below; 63,213 first-best states at 139, 63,213 of them on the known 139 pattern. Over F2 this is 'not found at this depth'; F2 was not used in Block 2. The registered 330 wall minutes at duty 0.5 were run as 190 wall minutes at duty 0.9, at about the same busy time (Section 16.5). G04 ran once; the retry clause of the registration, which names the same seed, was not used.

### 16.3 Block 2

Definitions (PREREG_phase12.md, 'Block 2 decision rules'). A unit is one run of 262,144 walks for exactly 30,000,000 steps per walk from the strict starts (second version), over F3, at T 0.3 to 2.0. Configurations are compared on the first-best states of mobile walks that did not start from a 139 seed, at five levels in this order: (1) candidates or verified results; (2) N138, walks at support 138 or below; (3) N139, distinct canonical support patterns off the known ones at support 139 or below; (4) D139, distinct non-seed starts whose walks reach support 139 or below; (5) N140, distinct canonical patterns off the known ones at support 140 or below. A raw pattern is the set of nonzero positions of a state, the canonical pattern its representative under the symmetries used by the census, and the known patterns are that of R at 138 and the one shared by the four 139 classes. One configuration ranks above another at a level when its lowest seed exceeds the other's highest seed there, and the first level that separates two configurations decides. A unit is ranked when it completed its 30,000,000 steps, its exact checks hold and its census shows no support mismatch; all 15 ladder units are ranked.

The ladder ran 15 units. In every unit the levels above D139 were zero: no candidate, no walk at support 138 or below, no state of rank below 23, and no canonical pattern off the known ones at support 139 or below among first-best states. Table 16.5 gives the levels that varied; the other columns are descriptive.

| unit | plus probability | cap | seed | busy minutes | accepted / no-partner share of tries (percent) | D139 | D139 per busy hour | N140 | N141 | mobile non-seed walks at rank 23 at the end (percent) | plus moves | ranked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1_u00 | 0.002 | 155/160 | 5100 | 33.6 | 4.7 / 69.5 | 1,657 | 2957 | 2 | 5 | 0.32 | 9,843,984 | yes |
| r1_u01 | 0.0005 | 155/160 | 5101 | 34.0 | 4.6 / 69.5 | 1,707 | 3014 | 1 | 4 | 0.34 | 9,918,134 | yes |
| r1_u02 | 0.0001 | 155/160 | 5102 | 35.1 | 4.6 / 69.7 | 1,715 | 2933 | 0 | 1 | 0.51 | 9,895,280 | yes |
| r1_u03 | 0.002 | 155/160 | 5103 | 33.5 | 4.6 / 69.5 | 1,692 | 3030 | 2 | 5 | 0.33 | 9,885,449 | yes |
| r1_u04 | 0.0005 | 155/160 | 5104 | 33.8 | 4.6 / 69.5 | 1,694 | 3003 | 1 | 3 | 0.34 | 9,902,410 | yes |
| r1_u05 | 0.0001 | 155/160 | 5105 | 35.3 | 4.6 / 69.7 | 1,721 | 2925 | 2 | 3 | 0.52 | 9,941,285 | yes |
| r1_u06 | 0.002 | 155/160 | 5106 | 33.5 | 4.7 / 69.5 | 1,641 | 2937 | 3 | 6 | 0.32 | 9,822,098 | yes |
| r1_u07 | 0.0005 | 155/160 | 5107 | 33.9 | 4.6 / 69.5 | 1,718 | 3043 | 3 | 5 | 0.33 | 9,950,806 | yes |
| r1_u08 | 0.0001 | 155/160 | 5108 | 35.1 | 4.6 / 69.7 | 1,719 | 2937 | 2 | 3 | 0.49 | 9,909,420 | yes |
| r2_u00 | 0.002 | 150/155 | 5200 | 55.6 | 4.1 / 70.7 | 1,295 | 1398 | 1 | 4 | 4.53 | 9,470,669 | yes |
| r2_u01 | 0.002 | 165/170 | 5201 | 49.1 | 4.8 / 69.4 | 1,834 | 2242 | 1 | 4 | 0.01 | 11,382,289 | yes |
| r2_u02 | 0.002 | 150/155 | 5202 | 56.6 | 4.1 / 70.7 | 1,258 | 1333 | 1 | 4 | 4.68 | 9,460,874 | yes |
| r2_u03 | 0.002 | 165/170 | 5203 | 45.4 | 4.8 / 69.4 | 1,797 | 2373 | 3 | 6 | 0.01 | 11,330,898 | yes |
| r2_u04 | 0.002 | 150/155 | 5204 | 52.8 | 4.1 / 70.7 | 1,287 | 1463 | 1 | 3 | 4.64 | 9,440,519 | yes |
| r2_u05 | 0.002 | 165/170 | 5205 | 50.3 | 4.8 / 69.4 | 1,931 | 2305 | 3 | 6 | 0.01 | 11,369,582 | yes |

Rung 2 ran on GPUs that showed 73 to 98 percent utilisation by other users' jobs when its units started (GPUs 4, 7, 1 of the node; ledger 564 and results/B2/rung2/B2_units.log, one reading per unit; 0 percent at every start of rung 1), which lengthens its busy time, so busy minutes and D139 per busy hour cannot be compared between the rungs.

Plus moves. A plus transition is tried with the plus probability p at each step at which a walk is at rank 23, so the steps spent at rank 23 are, in expectation, at least the number of accepted plus moves divided by p. Across the nine rung-1 units p varies twentyfold, yet the number of accepted plus moves per unit varies only from 9,822,098 to 9,950,806. By the bound the walks spent at least 0.06 percent of their steps at rank 23 at p = 0.002, 0.25 percent at p = 0.0005 and 1.26 percent at p = 0.0001 (means over three seeds). The bound grows as p falls, which is consistent with a lower plus probability buying more steps at rank 23 for about the same number of excursions to rank 24; the bound alone does not prove it, because no counter of the time at each rank was recorded. The share of walks at rank 23 at the end of a unit is a snapshot and not a time share. At the lowest p it is below the bound also over all walks (0.42 to 0.45 percent against 1.26), because the walks are not in a steady state: by the first checkpoint of a unit, at 4.8 to 8.0 million of the 30 million steps per walk, 88 to 94 percent of the unit's plus moves have been made (progress.jsonl of the 15 ladder units), and the share of walks at rank 23 falls from then on (at the lowest p from 0.70 to 0.73 percent at the first checkpoint to 0.42 to 0.45 at the end). Most later steps of a unit are spent at rank 24 with few returns to rank 23; at the end of every ladder unit at least 96.1 percent of all walks were at rank 24. Each unit restarts its walks, so a block of units repeats this early phase once per unit.

Rung 1 (plus probability at cap 155/160). Pairwise outcomes of the plus probabilities under the registered rule: 0.0001 against 0.0005: no separation at any level; 0.0001 against 0.002: 0.0001 ranks above at D139; 0.0005 against 0.002: 0.0005 ranks above at D139. The rule's outcome: plus probability 0.002 at cap 155/160 (no configuration ranks above every other: reference carried forward). The margins are small: the lowest seed at 0.0005 exceeds the highest seed of the reference by 2 starts (1,694 against 1,692), and the lowest seed at 0.0001 by 23. Disclosure: both lower plus probabilities ranked above the reference 0.002 at D139 and did not separate from each other, so the registered default, not the evidence, selected the reference; the default was written for the case where nothing separates and did not foresee a reference ranked below both others. The choice was kept, because changing it after the data were read would be a rule written afterwards. With three seeds each the one-sided rule has a chance rate of 1/20 per comparison at one level and in one direction; the registration puts it at about 0.2 over the ladder. D139 is a breadth measure (distinct starts whose walks reach 139); it partly reflects how long walks stay at rank 23, and it has no measured relation to reaching support 138.

Rung 2 (cap at plus probability 0.002). Pairwise outcomes: cap 150/155 against cap 155/160: cap 155/160 ranks above at D139; cap 150/155 against cap 165/170: cap 165/170 ranks above at D139; cap 155/160 against cap 165/170: cap 165/170 ranks above at D139. The rule's outcome: plus probability 0.002 at cap 165/170 (ranks above every other ranked configuration); the lowest seed at cap 165/170 exceeds the highest seed at cap 155/160 by 105 starts. The chosen cap has the highest D139 and the lowest share of walks at rank 23 at the end of a unit (cap 150: 4.53 to 4.68 percent; cap 155: 0.32 to 0.33 percent; cap 165: 0.01 percent), so the deciding level and this descriptive share order the caps in opposite ways. The choice rests on D139 because the registered levels above it were zero everywhere.

Futility test. Over the 15 ladder units: walks at 138 or below 0, states of rank below 23 0, off-known patterns at 139 or below 0. The registered rule stops Block 2 if no strict unit reached support 138, no candidate appeared on any track, and no off-known pattern at 139 or below appeared among first-best states. The rule did not say whether events of Block 1 count. The reading was first written down on 16 November 2026, after rung 1 and before rung 2 ran (the brief of council round 4), and was registered on 17 November, after the ladder and before any long-run unit (PREREG_phase12.md, 'Futility reading and long run'): the first and third clauses refer to the strict units of Block 2, and the second, 'on any track', includes G02's states at support 138, which the registration defines as candidates. On this reading the rule is not met, and it could not have been met once G02 had produced its 138, whatever the ladder showed. One of the three reviewers read the registration sentence of 16 November, 'G02's strict 138 counts as an event of Block 1, not of the ladder', as excluding G02 and would have stopped Block 2 here (COUNCIL_LEDGER.md, round 4). The reviewers advise; the reading adopted is the lead's.

Long run (registered; not run when this report was generated). One block of 36 units at plus probability 0.002 and cap 165/170 (T 0.3 to 2.0, the second start file, seeds 5300 to 5335); ledger entry 567 pins the registration. This is about 2.83 x 10^14 walk steps, and about 21 busy GPU hours at the rung-1 rate on an unshared GPU (34 busy minutes per unit) or 27 to 30 at the rate of the cap-165/170 units of rung 2, which ran on shared GPUs. It has not run because the change to the job script that enables it awaits an approval on the lead's side; this is an operational step and not a design decision. A block without an event would bound the rate of events at this configuration only. It does not test the configuration of G02 (T 0.5 to 3.0, cap 165/170, plus probability 0.0005, the first start file), which produced the only strict 138 and differs from the long-run configuration in plus probability, T range, start weights and the length of its walks (one run of 10.8 wall hours against units of 30,000,000 steps). The registration does not rerun G02's configuration, and the ladder did not test it.

### 16.4 Support-139 classes

The 198 support-139 files of Phase 11 are 87 distinct schemes mod 3. Each was mapped by an explicit change of basis and role map onto one of the four known classes (27 onto class D, 22 onto Smirnov's, 21 onto c235e, 17 onto Lane A), in 24.81 CPU hours; none is new modulo 3. The test works modulo 3, and equivalence modulo 3 does not imply equivalence over Q (Section 15.8).

G03's censuses show one canonical pattern off the known ones at support 139 next to R, in all 34 restarts. As a lift control, 2 of its raw patterns were solved exactly over Q: each gives a verified rank-23 scheme of support 139 whose trace fingerprint equals that of the known support-138 class A. Equal fingerprints do not prove equivalence, and no equivalence test was run; the result is consistent with class A in a less sparse form. Whether the pattern is that of the one-flip neighbours of the 138 at support 139 (Section 11.4.1) was not checked. It is not the pattern of the four 139 classes, and it gives no lead toward 137 (ledger entry 565).

### 16.5 Limits and deviations

Duty and choice of GPU (operational amendment of 15 November, PREREG_phase12.md). After the watchdog stopped G02, the jobs took a GPU with at least 16 GB of memory free (G03 the freest; from G04 on GPU 1 when it qualifies, otherwise the freest) and ran at duty 0.9 instead of the registered 0.5, with the user's approval, which was given for the case that this finishes the work sooner. G04 kept its registered depth and ran 190 instead of 330 wall minutes. In G03 the higher duty was spent as depth at unchanged wall time (about 18 instead of about 10 busy minutes per restart), which lies outside the condition of the approval; the user was informed.

G02 has no summary. The watchdog stopped it after 10.8 of 11.7 wall hours. Its end-of-run checks did not run, and its steps, counters and busy time are not recorded (Section 16.2.1).

Start files. G01 and G02 ran from the first strict start file, in which three starts lie above every cap; G04 and Block 2 ran from the second (Section 16.1). G01 and G02 are therefore not comparable with the later strict runs walk for walk.

Driver. The driver flipgpu.py changed between G02 and G03 (SHA-256 b29b700fcc6c to a4371a0cd097; ENGINE_SHA256.json); the kernel flipgpu_kernel.cu is the same file in every run (ffeed43393a3).

Shared GPUs. Rung 2 ran on GPUs that showed 73 to 98 percent utilisation by other users' jobs when its units started (GPUs 4, 7, 1 of the node; ledger 564 and results/B2/rung2/B2_units.log, one reading per unit; 0 percent at every start of rung 1), which lengthens its busy time (Section 16.3).

Rung 1. The registered default selected the reference configuration although both alternatives ranked above it (Section 16.3).

Futility rule. The rule was ambiguous about events of Block 1. Its reading was written down after rung 1 and registered after the ladder, in both cases with G02's 138 known, and one of three reviewers reads it the other way (Section 16.3).

Censuses. A census reads the first-best and the final state of each walk at the last checkpoint, and the recorded states in the three sampled G03 restarts; other states that a walk visited are not seen. Coefficients are written only at support 139 or below, with at most 5,000 rows at 139 per census. The census of G02 is that of its 16:35Z checkpoint.

Registered reporting items. The split of strict-track statistics by start category is given for the first-best states of G01, G02 and G04 (Section 16.2). The Block 2 levels are computed on mobile non-seed walks only, and their units are not split further.

Six-product sweep. No solver-run positive control passed, the UNSAT answers carry no certificate, 5 instances are undecided, and strata 0 and 1 were not run (Section 16.2.3). The local driver of the sweep crashed once; two answers that had exceeded 1,800 s were recovered afterwards and count as TIMEOUT (PREREG_phase12.md).

Engine defects and harvests. The eight findings of the first engine review were fixed before the controls; before the fix of the first of them, 66 percent of the strict control walks made an accepted move at rank 23, and 95.7 percent after it (PREREG_phase12.md). The outputs of G01 were not copied back by its own job, because a sign-in had expired, and were copied back inside the G02 job (ledger 554).

No result of Phase 12 is re-verified in Lean. The lifted schemes were checked by verify.py over the rationals, and walk states by audit/verify_modp.py modulo p.

GPU time. The runs with a recorded busy time used 29.1 busy GPU hours (G00 0.09, G01 5.74, G03 10.08, G04 2.79, the ladder 10.29, the controls run inside the later jobs 0.13; 4 control summaries are on file, and a control without one is not counted). G02 adds at most 5.4 (its wall time at duty 0.5), so the registered runs and their controls used at most 34.5 of the 200 busy GPU hours registered for Phase 12. Development runs before the controls of G00 are not counted.

The long strict run registered for Block 2 had not been run when this report was generated (Section 16.3).

### 16.6 Reviews of the plan, the tools and the write-up

The plan, the Block 2 decisions and this write-up were reviewed by a council of three independent read-only reviewers, and the code by a read-only review loop. A council score is one reviewer's rating out of 10 of what that round reviewed (COUNCIL_LEDGER.md gives the subject, the findings and the dispositions of each round). The identifiers are session identifiers in the project's records.

Table 16.6 gives the council scores (three independent read-only reviewers per round; scores out of 10).

| Delegate | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Reviewer A | 6/10 | 7/10 | 8/10 | 8/10 | 6/10 | 8/10 |
| Reviewer B | 6/10 | 7/10 | 8/10 | 7/10 | 6/10 | 8/10 |
| Reviewer C | 7/10 | 8/10 | 8/10 | 8/10 | 7/10 | 9/10 |

Table 16.7 lists the rounds of the code reviews (read-only review loop, one reviewer).

| ledger | change set | round | frame | verdict |
|---|---|---|---|---|
| SOL_LEDGER.md | engine | 1 | 3990387e | CHANGES |
| SOL_LEDGER.md | engine | 2 | 72a71a33 | APPROVE |
| REVIEW_LEDGER_tools.md | 1 | 1 | e9b31839 | CHANGES |
| REVIEW_LEDGER_tools.md | 1 | 2 | 2e721d69 | CHANGES |
| REVIEW_LEDGER_tools.md | 1 | 3 | 62d862a3 | APPROVE |
| REVIEW_LEDGER_tools.md | 2 | 1 | 2b27772b | CHANGES |
| REVIEW_LEDGER_tools.md | 2 | 2 | 6f8b8d46 | APPROVE |
| REVIEW_LEDGER_tools.md | 3 | 1 | 6a3fcffb | CHANGES |
| REVIEW_LEDGER_tools.md | 3 | 2 | eee86fc8 | APPROVE |
| REVIEW_LEDGER_tools.md | 4 | 1 | da2e779a | CHANGES |
| REVIEW_LEDGER_tools.md | 4 | 2 | 7f30bd42 | APPROVE |
| REVIEW_LEDGER_tools.md | 5 | 1 | acef38a6 | CHANGES |
| REVIEW_LEDGER_tools.md | 5 | 2 | 0cb83c5d | APPROVE |
| REVIEW_LEDGER_tools.md | 6 | 1 | 00e13581 | CHANGES |
| REVIEW_LEDGER_tools.md | 6 | 2 | 1c9de2fb | APPROVE |

### 16.7 What Phase 12 changes

A flip-graph walk without a planted core has reached support 138 from an allowed start. Before Phase 12, in the records of this campaign and of the lanes it inherited, the 138 had been reached only from R or schemes in its flip component, and by the walks with Smirnov's core planted (the inherited walkers, rerun as gates in Phase 1; Sections 3.3.6 and 5.1.1); in the scored sweeps of Phases 5 and 11 no method from a start allowed by the independence rule (Section 9.3) reached it. One walk of G02, from the collection scheme hks142_nonperfect (support 142 after a change of basis), reached the scheme of R modulo 3 (tested directly, Section 16.2.1), and its 257 recorded states lift to exact schemes in the classes of R and A. Earlier statements that independent starts reach 139 at best hold for Phases 1 to 11. It happened in one walk of one run, the schemes are known, and the end-of-run checks of that run did not run (Section 16.2.1).

The earlier censuses and certificates are statements about their own move sets and neighbourhoods. The start of that walk is one of the 318 starts of the Phase 6 basin census and one of the two collection schemes of support 142 that are four-product rigid at budget 141; the walk reached the 138 from it with plus transitions at a higher cap. Those results are not contradicted: the census does not bound walks with plus transitions at higher caps, and the certificate concerns only schemes within four products of the start.

Smirnov's flip component over Z[1/2] is closed at support cap 145, on the grid of denominator 8 with numerators at most 64. Phase 6 had closed it at cap 144 and had only a truncated sample at cap 145. The closed component has 16,412,789 states, and its lowest support other than the seed is 140; it contains no state of support 138 or below and no rank drop. The negative answer of cap 144 therefore extends to cap 145 on the same grid; caps of 146 and above are open.

Every instance of stratum 2 of the six-product rebuilds of R at budget 137 modulo 3 was run: 7,214 of 7,219 are UNSAT without certificate, 5 are undecided and 0 are SAT. Strata 0 and 1 were not run and no solver-run positive control passed, so this is a search result for one stratum with 5 instances open, and not a proof about six-product neighbourhoods.

Among the first-best and final states censused on the strict and F2 tracks, no canonical support pattern off the known ones appears at support 139 or below: the state at 138 lies on the pattern of R, and the best states at 139 lie on the pattern shared by the four known 139 classes. The one pattern off the known ones that the R track met at 139 gave, in both raw patterns solved, exact schemes of support 139 with the trace fingerprint of class A; this is consistent with class A in a less sparse form, and equivalence was not tested.

The main question is unchanged. Phase 12 recorded no scheme of support at most 137 and no scheme of rank 22 or less, modulo 3 or modulo 2. The walks are samples of the flip graph and decide nothing about states that they did not visit. The long strict run of 36 units registered in PREREG_phase12.md had not been run when this report was generated, so Phase 12 is not complete.
