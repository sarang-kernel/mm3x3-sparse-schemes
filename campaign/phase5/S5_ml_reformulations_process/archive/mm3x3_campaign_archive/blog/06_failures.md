# Part 6 — Instruments that failed their controls

A negative result is only as good as the instrument's demonstrated ability to find a positive one. These are the instruments we built, ran, and then declined to count as evidence.

**Recombination integer program.** Take the 17,496 symmetric images of Smirnov's 23 products and ask an integer-programming solver to pick 23 that sum to the target with support ≤ 139. The pool contains Smirnov's own scheme many times over; HiGHS found nothing in 15 minutes. An instrument that cannot find the planted answer cannot be trusted to say there is no better one. (We later learned this repeated an earlier lane's exact-assembly experiment, which had reached the same conclusion with a 95-part library. Lesson recorded: re-read the "already tried" list before every new experiment, not just at the start.)

**Column-generation LP.** The exact pricing routine works and is fast (all 97 million candidate pairs in 3–6 seconds). The relaxation is vacuous: the rank LP has value exactly 1, because the target tensor is the average of 64 dense ±1 products, and the support LP is bounded by 27. Not wrong — just uninformative.

**Mod-5 flip graph for rank 22.** Over GF(5), two random vectors are rarely proportional, and proportional factors are what flips need. From the schoolbook scheme the walker never reduced rank at all. From rank-23 starts it recovered a planted rank-24 → 23 step on one non-trivial seed; 450 million steps found no rank 22. Weak evidence, labelled as such.

**Unconstrained exact SAT beyond 7 products.** It cannot find a known improvement at 8 freed products in 30 minutes. We did not run the 8–12-product neighbourhoods we had designed, because neither UNSAT nor timeout would have meant anything.

**The fully global cyclic solve.** Sound (a planted known scheme is SAT in 1.5 s) but unable to find any of four known schemes in 30 minutes.

**The inherited planting walker on non-Smirnov cores.** Works on Smirnov's core, fails on every other, including reconstructing a core's own source scheme at generous caps.

Three reporting errors were also caught by review and corrected in the record: a claim that three cores had received extended runs when only one had; a core filename written from memory rather than computed (the computation agreed, but that is luck, not method); and a missing author attribution.

[Next: Summary and recommendations](07_summary.md)
