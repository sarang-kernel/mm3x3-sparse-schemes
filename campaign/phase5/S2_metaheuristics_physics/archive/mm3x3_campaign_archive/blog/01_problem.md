# Part 1 — The problem and what we inherited

## The object
A scheme writes the 3×3 product as a sum of 23 rank-one pieces: 23 products of the form (a linear combination of entries of A) × (a linear combination of entries of B), recombined into the nine entries of C. Its *rank* is the number of products; its *support* is the number of nonzero coefficients in the three coefficient tables U, V, W (23 rows of 9 each). A scheme is correct if 729 polynomial identities hold, one per triple of indices.

The hill scores rank first, then support, and names Laderman's 1976 decomposition (rank 23, support 153) as the baseline. Rank 23 has not been improved in fifty years; in October 2026 a lower bound of 22 was proven for integer coefficients. So in practice the contest is about support at rank 23.

## The numbers on the board
- **153** — Laderman (baseline).
- **139** — Smirnov 2013, coefficients ±1. Best published.
- **138** — a scheme in hand when we started, coefficients ±1/8 … ±4 and −8. The inherited notes attribute it to a report by C. Sharma et al.; that attribution was never resolved, so it has not been submitted.
- **137** — the target.

## A small fact that governs everything: primes
If a scheme's coefficients contain no factor of a prime p in any numerator or denominator, reducing it modulo p gives a valid scheme with the same support. The 138 uses halves and quarters, so it is invisible modulo 2 — which is why years of ±1 (mod-2) searching never found it — but perfectly visible modulo 3, where 2 ≡ −1. A hypothetical 137 that uses thirds would be invisible mod 3. Every proof below is stated with its modulus for this reason.

## What the earlier lanes had done
Two earlier worker lanes left a handover and three archives. We re-verified every scheme and every checkable claim from scratch; all held. Their record, briefly: mod-2 flip-graph searches seeded from all 17,376 published schemes converge to Smirnov's 139; exact mod-2 SAT proves that no change of 4 or 5 products improves the 139 to 138; about 90,000 capped local-search starts around the 138 at cap 137 found nothing, and about 70% of them end *exactly* one coefficient short, in a state that is provably the 138 minus one entry. In other words, the local search funnels into the 138 and nowhere else.

## The thing their tools got wrong
Two of the inherited tools assumed, without saying so, that they were working modulo 3. One planted the 81 "core" entries of Smirnov's scheme as the value 1 — true mod 3, false at every other prime (only 49 of 81). The other enforced a mirror symmetry as an exact equality of values — true mod 3, but the real symmetry multiplies by (−2)^k, which is 1 only when −2 ≡ 1. Run at p = 7, both tools searched a space that provably did not contain the 138, returned zero hits, and raised no error. A recorded negative result ("mod-7 walk: dropped") rested on that. We fixed both, showed the fixed tool repairs the 138 at p = 7 in 20 of 20 trials where the old one managed 0 of 20, and adopted a rule: unit-test every inherited tool at a new prime before believing its silence.

## What we changed about the goal
The earlier work had framed success as "137 or nothing". Against the hill's own baseline of 153, the 139 and the 138 are already 14- and 15-point improvements. We separated the two goals: bank the hill points (recommendation: submit the 139 now, the 138 once attributed) and treat 137 as the research question.

[Next: Part 2 — Certificates](02_certificates.md)
