# Part 2 — Certificates: proving there is nothing nearby

Local search tells you where it got stuck. Exact search can tell you that nothing better exists within a stated distance. We used a SAT solver for the latter: fix most of a scheme's 23 products, free a few, and ask whether the freed ones can be rebuilt with fewer nonzeros in total, modulo a prime. UNSAT is a theorem about that neighbourhood.

## Pre-registration and gates
Every sweep was pre-registered: the instance set, the limits, the stop rules, and what each outcome would mean, written and saved before launch. Every sweep had gates: rebuild random subsets back to the scheme's own support (must succeed), confirm UNSAT on cases independently known to be UNSAT, and, from the 139-sweep onward, recover a *known improvement* — a copy of the scheme deliberately made worse by one flip must be repaired to a lower support. Timeouts were never counted as UNSAT; they were finished in declared resumption launches or reported as unresolved.

## What was proved
| Scheme | Rebuild | Bound | Modulus | Instances | Result |
|---|---|---|---|---|---|
| the 138 | any 4 products | 137 | 3 | 8,855 | all UNSAT |
| the 138 | any 4 products | 137 | 5 | 8,855 | all UNSAT |
| the 138 | any 5 products | 137 | 3 | 33,649 | all UNSAT |
| Smirnov 139 | any 4 or 5 products | 138 | 3 | 8,855 + 33,649 | all UNSAT |
| best non-Smirnov schemes (142, 142, 144) | any 4 products | support − 1 | 3 | 8,855 each | all UNSAT |

So: no rational scheme with support ≤ 137 whose coefficients avoid the prime 3 (which includes every ±2^k scheme, like the 138 itself) differs from the 138 in five or fewer products. Changing four products also fails if the coefficients avoid 5 (which includes thirds). A 137 within four products of the 138 would need coefficients divisible by both 3 and 5 — something like 1/15.

![Certificates]({{artifact:art_47c62857-d6fe-4f40-b63e-d7ad2c0369fc}})

## Making it affordable
The first 4-product sweep of the 138 cost 24 CPU-hours; the mod-5 version cost 112. A 5-product sweep was estimated at about 208 hours of wall time on our 6 usable cores — out of reach. Two observations changed that.

**Kruskal's theorem.** If the freed products' factor matrices are "independent enough" (their k-ranks sum to at least 2m + 2 for m freed products), their sum has only one decomposition into m products. Then no rebuild can change the support, and the instance is UNSAT without any solver call. The check takes microseconds and holds over any field. It settles 90% of 4-product subsets of the 138, 82% of 5-product subsets, 76% for Smirnov's 139. We audited it: every Kruskal-certified instance we also sent to the solver came back UNSAT.

**Span restriction.** When a flattening of the freed products' sum has full rank m, every rebuilt factor in that slot must lie in an m-dimensional subspace: 243 candidate vectors instead of 19,683 for m = 5. Encoding that into the SAT instance gave a further 2.5× on average and 10–15× when two slots are restricted.

Together: the 5-product sweep of the 138 took **5.7 hours**.

![Speed-up]({{artifact:art_1e87cf3a-2f66-41ed-9453-c76909f1794b}})

## What the certificates do not say
They say nothing about schemes with thirds beyond radius 4, nothing about changes of six or more products, and nothing about schemes far from every known one. Part 4 explains why that last gap is the one that matters.

[Next: Part 3 — Searching without a map](03_search.md)
