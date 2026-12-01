# One Coefficient Short: Hunting a Sparser 3×3 Matrix Multiplication Scheme

*A research blog in six parts, October 2026.*

Multiplying two 3×3 matrices the obvious way takes 27 multiplications. Since 1976 we have known how to do it in 23, and nobody has done better. This blog is not about beating 23. It is about a quieter number: how many nonzero coefficients the 23-multiplication recipe needs. The best published recipe (Smirnov, 2013) needs 139. One we had in hand needs 138. We spent nine days (4–12 October 2026) of one desktop's compute trying to get to 137.

We did not get there. What we got instead is a precise map of *why* it is hard, a set of proofs that nothing better exists near the best known schemes, two tricks that make such proofs 36× cheaper, and a catalogue of instruments that looked informative and were not.

## Parts

1. [The problem and what we inherited](01_problem.md): the hill, the metric, the 138, and what the earlier worker lanes had already done (and one thing their tools got silently wrong).
2. [Certificates: proving there is nothing nearby](02_certificates.md): exhaustive SAT sweeps, the Kruskal trick, and the span restriction.
3. [Searching without a map](03_search.md): flip graphs from scratch, core classes, MAP-Elites, and why everything drifts to Smirnov's structure.
4. [The step is bigger than the net](04_stepsize.md): the one measurement that reframed the campaign.
5. [Everything published, re-measured](05_literature.md): 17,376 schemes, five low-addition schemes, six cyclic decompositions.
6. [Instruments that failed their controls](06_failures.md): what we did not use as evidence, and why that matters.

Then a [summary table and recommendations](07_summary.md), and two addenda: [Part 7 — Phase 2: pursuing everything](08_phase2.md) [Part 8 — Phase 3: proving things instead of finding them](09_phase3.md), [Part 9 — Phase 4: rank 22](10_phase4.md), [Part 10 — Phase 5: a hundred ways, zero points](11_phase5.md), [Part 11 — Phase 6: clues from other fields](12_phase6.md), [Part 12 — Phase 7: asking the literature first](13_phase7.md), and [Part 13 — Phase 8: three 138s, one island](14_phase8.md).

![Every method stops at 138 or above](../figures/fig6_all_efforts.png)

*Every method tried, by the best support it reached. Nothing crosses the dotted line.*

All code, logs, pre-registrations and data are in the accompanying archive; the technical report (`reports/REPORT.md`) has the numbers behind every sentence here.
