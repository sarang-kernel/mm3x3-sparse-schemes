# Part 3 — Searching without a map

The earlier lanes' searches all started from Smirnov's scheme or planted its "core" (the 81 coefficients that produce the 27 required terms). We wanted to know whether that anchoring was a choice or a necessity.

## A flip-graph walker that starts from nothing
We wrote a walker over GF(3) whose every state is an exact, valid scheme: *flips* trade a multiple of one factor between two products that share another factor; *merges* reduce rank when two products share two factors; *plus* moves raise rank to escape. Starting from the 27-product schoolbook algorithm, 16 of 28 seeds reached rank 23 unaided — a nice sanity result in itself. Supports after annealing with basis changes: 143, 144, 147, 148, … Ten of sixteen beat Laderman's 153.

But the walker could not reach 139 or 138 from a cold start. Its best minima, 143 and 144, survived 30 million annealing steps, 400 basis restarts and about 100 exact 4-product rebuilds. That is a failed calibration for the job "find the known optimum", and we say so wherever we quote the walker's negatives. Interestingly, the 143 — exact over the rationals with ±1 coefficients — has Smirnov's core up to symmetry. Even an unbiased walk drifts to Smirnov's structure.

Two bugs caught along the way: Laderman's scheme has no factor-sharing pairs mod 3 and is an isolated vertex, so a walker started there reports its start value forever; and sampling flip partners at random failed 28% of the time, which had pinned the rank at the ceiling until we switched to exact enumeration.

## Core classes
We classified every rank-23 scheme by its core, canonicalised under the 1,296-element monomial symmetry group. A population of 70 walks gave 47 rank-23 schemes in 8 core classes — seven of them new, none in the earlier lane's enumeration of 565 — but all with the same block shape as Smirnov's core (19 products computing one needed term each, 4 computing two). The new classes started at 144–162 and none improved under the inherited planting walker. We then found out why: that walker only works on Smirnov's core. Given any other core it fails to reconstruct even the scheme the core came from, at caps 20–30 above the known answer. So every earlier "planting core X reached 139" result had only ever tested Smirnov-shaped cores.

## MAP-Elites
Quality-diversity search keeps the best scheme in every core class and mutates parents chosen uniformly across classes, so weak classes are not discarded. Two 8-hour runs, about 35,000 flip-walk mutations (17,962 + 17,004), 134 classes in the end (19 of our 21 perfect-pairing classes are absent from the earlier 565). Weak classes improved — 156 → 147, 169 → 151, 178 → 163 — but every class's floor coincided with a scheme that exact search later proved locally optimal: 138 for Smirnov's class, 142 and 142 for the next two, 144 for the next.

![Landscape]({{artifact:art_b70467f9-304b-449b-87a4-50a2c2de74c8}})

[Next: Part 4 — The step is bigger than the net](04_stepsize.md)
