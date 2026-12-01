# Part 10 — Phase 5: a hundred ways, zero points

The user asked a fair question: after four phases, had we tried anything other than modular arithmetic and SAT solvers?  We answered by writing down every way we could think of — 131 methods from exact search, metaheuristics, continuous optimisation, algebra, combinatorics, machine learning and pure process — then 122 that we had genuinely not tried, each with a gate (a planted instance it must recover) and a budget.  The rule for scoring was strict and written down in advance: a method earns a point only if it *delivers* a verified rank-23 scheme of support ≤ 138, or any rank ≤ 22, from a start that is not the 138 or its neighbour.

Seven methods we ran ourselves; five workers took the rest in slices.  93 method-lines ran, 36 were decided not runnable with the reason logged, ≈51 CPU-hours were spent, and the score was **0**.

That number is less interesting than why.  The exhaustive breadth-first search in slice 2 showed that Smirnov's 139, mod 3, lives in a closed flip component of 26,244 states with exactly one support-139 state — itself.  Every annealer, tabu search, novelty search or Monte-Carlo tree search ever started from Smirnov was walking inside a sealed room; the schedule never mattered.  Slice 3 showed that every exact real solution of the rank-23 equations lies on a 30–48-dimensional family and is dense, so continuous optimisation converges — to points with no rational lift and 600 nonzeros.  Slice 4 closed symmetry classes (A4, transvections, Cohn–Umans) by proof.  The one instrument that *can* reach a 138 — our exact dyadic walker — does so only when it starts inside the 138's own component, which is exactly what the scoring rule forbade.

What phase 5 bought is an inventory: the cheap end of the method space is now run or decided, with gates and logs, in REPORT §14.

![Fig. 11 — the barrier ladder and the basin census]({{artifact:art_8e29d369-84ad-4d4b-b7f2-938dcfcedcbc}})
