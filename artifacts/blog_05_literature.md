# Part 5 — Everything published, re-measured

## 17,376 schemes
Heule, Kauers and Seidl's 2019 collection is the largest set of rank-23 schemes in existence. The earlier lanes had used it as seeds for mod-2 walks; nobody had measured it modulo 3 or classified its cores. We downloaded all 17,376, verified each exactly over the integers (all pass), gave each ten random-restart basis descents mod 3, and classified cores. The basis change lowers support for 7,044 of them. Best: 139 (Smirnov's and two others). Best outside Smirnov's core class: **142, twice**, in two different classes. Both 142s are 4-product rigid (8,855/8,855 UNSAT each). The collection has 28 core classes; our MAP-Elites archive had already found 25 of them and holds 90 more that the collection does not contain. Merging the collection's class-best schemes into the archive and running 8 more hours moved nothing at the top.

## Five low-addition schemes
Between 2025 and 2026 five papers reduced the number of *additions* a rank-23 scheme needs after common-subexpression sharing, from 60 down to 52. Additions and support are different metrics, and nobody had checked the support of these schemes. We rebuilt each from its paper's own listing or verification code (the 52-addition scheme had to be composed with its three basis-change matrices to multiply ordinary matrices). All are exact with ±1 coefficients. Supports: 149, 152, 175, 175, 177. Low addition counts come from sharing, not sparsity.

## Six cyclically symmetric decompositions
The 3×3 product is invariant under rotating the roles of A, B and C. Ballard, Ikenmeyer, Landsberg and Ryder (2018) found rank-23 decompositions with that symmetry; none of the 17,376 published schemes has it as written. We parsed their six (supports 147, 150, 153, 186, 186, 201) and built an exact solver for the symmetric subspace: a symmetric scheme is a few "cube" products plus orbits of three, so freeing one orbit changes three products but adds only 27 unknowns. The fully global solve failed its control (it cannot rediscover the 147 in 30 minutes), but partial rebuilds reach 9–12 products — nearly double the unconstrained ceiling. Every 3-generator rebuild of the 147, 150 and 153 is UNSAT at support − 3; of the 4-generator rebuilds of the 147, 118 of 126 are UNSAT and 8 unresolved; for the 150, 94 of the 110 finished so far are UNSAT and 16 unresolved. A cyclic scheme at 138 would be entirely new; none appeared.

![Solve times]({{artifact:art_0ec1b1f1-6005-460e-8ea2-b7257313fa30}})

[Next: Part 6 — Instruments that failed their controls](06_failures.md)
