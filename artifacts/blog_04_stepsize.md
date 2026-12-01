# Part 4 — The step is bigger than the net

Halfway through, a reader of our tables asked the question that reframed the campaign: *how far apart are the 139 and the 138?* If the last known improvement was a small step, 4–5-product sweeps are the right instrument. If it was a large one, they never had a chance of finding anything.

We aligned the two schemes over all 663,552 signed-monomial symmetries (signed permutations of rows and columns in each slot, cyclic shifts of the three roles, transposition) and counted shared products as rank-one tensors modulo 3. The best alignment shares **4 of 23**. The step from 139 to 138 changed 19 products. (Control: Smirnov aligned with himself scores 23 of 23.)

![Step size]({{artifact:art_ac50b339-c4be-42ec-a402-70beff6c0d4f}})

Then we ran the missing positive control: the same 5-product sweep around Smirnov's 139, modulo 3, at budget 138 — the sweep the earlier mod-2 work could not do because mod 2 is blind to the 138. All 8,855 four-subsets and all 33,649 five-subsets are UNSAT (13 hours; one timeout resolved UNSAT on rerun). The gate that matters passed: a copy of the 138 worsened by one flip to 142 was repaired to 141, and to 138 at budget 138. The method finds real improvements when they are within reach. The 138 is simply not within reach of the 139 by any 5-product change, and no other 138 is either.

We then measured how far exact search reaches at all, again using the flip-worsened 138 as the target: it finds the known improvement when 6 or 7 products are freed (6–7 minutes) and fails at 8, 9, 10 (30 minutes) and 12 (3 hours). Ten structured 6–7-product neighbourhoods of the 138 — products sharing an input coordinate, flip clusters, the three-way cancellation triples — all timed out at 3 hours: inconclusive.

The picture: improving steps in this regime appear to be large (the only example is 19 products), exhaustive certificates reach 5, and exact search reaches 7, or 12 inside a symmetric subspace (Part 5). The net is smaller than the fish.

[Next: Part 5 — Everything published, re-measured](05_literature.md)
