# Part 9 — Phase 4: rank 22

*Addendum, 20 October 2026.*

The hill scores rank before support, so the real prize was always a 22-multiplication scheme — an open problem since Laderman's 23 in 1976.  The user asked us to try.  Before writing a line of code we checked the literature, and the ground had moved.

## The ground moved
In 2026 the lower bound over the two-element field rose month by month — 20, 21, 22 — and on 8 October Tomar proved that the F₂-rank is exactly 23 (Lean-verified, ≈478,000 processor-hours).  Because any integer scheme reduces mod 2, **no rank-22 scheme with integer coefficients exists.**  Every ±1 search, every mod-2 flip graph, every "ternary" campaign that ever hunted a 22 was hunting in an empty set.  What survives is strange and specific: a rank-22 scheme over the rationals, if there is one, must contain a coefficient with an even denominator.  It cannot be seen mod 2.  Its shadows live mod 3, mod 5, mod 7 — and the one known scheme with that 2-adic shape is our own 138, whose coefficients run from 1/8 to 4.  So phase 4 worked only at odd primes, and treated the 138's ring Z[1/2] as the target.

## What we could prove on one desktop
*Symmetry.*  A general symmetric-SAT encoder (any rank, any prime, any orbit structure) decided 38 symmetry classes at rank 22: over F₃ there is no cyclically symmetric rank-22 scheme with 19 or 22 fixed products, and no S₃-symmetric one with 16 fixed products — every orbit type, both involution classes, one of them needing a complete 511-cube split.  35 classes, including all the mirror symmetries and almost everything mod 5, timed out and stay open.  The instrument could not re-find rank-23 schemes unplanted in two hours, so these are UNSAT-only results, resting on planted checks.

*Rigidity.*  Around each of the 15 known rank-23 schemes we asked, for every set of m removed products, whether the leftover tensor could be rebuilt from m − 1.  Flattening ranks — exact integer arithmetic — refute every subset with m ≤ 3: **no rank-22 decomposition over the complex numbers shares 20 or more of its terms with any known scheme.**  The surviving 4-subsets all fail mod 3 and mod 5: within four products, nothing mod 3 either.  At five products the certificate is complete mod 3 for nine of the fifteen schemes.

## What we could only search
Flip graphs mod 3, 5 and 7 from all 17,376 published schemes and our own: 18,239 walks, 5,331,200,000 moves, reductions attempted after every single move — the rank never dropped below 23.  Along the way the walker mapped something no one had bothered to record: mod 3, the published schemes live in very different places.  Smirnov's family and the HKS schemes sit in components with over a million rank-23 neighbours; Laderman's original scheme is an isolated vertex; the 138 sits in a component of about a thousand.

## Where it stands
No 22.  Three true things that were not written down before: the shape any rational 22 must have (2-adically singular, with a mod-2 syzygy at its leading level), a list of symmetric structures it cannot have over F₃, and a proof that it lives at least four products away from everything known.  The honest summary of fifty years and this week: if a rank-22 scheme exists, it is not a small change to anything anyone has found, and it is not an integer scheme.

![Track B: minimum rank and component sizes](../figures/fig9_trackB_distributions.png)
