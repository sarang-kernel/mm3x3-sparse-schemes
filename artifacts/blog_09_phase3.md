# Part 8 — Phase 3: proving things instead of finding them

*Addendum, 19 October 2026.*

After phase 2 the honest summary was: every exact method had circled the same two schemes, and nothing had moved.  The user asked for something structurally different — ideas from topology-in-dance, quantum error correction, the history of mathematics, and modern computational mathematics — so phase 3 was built around questions other than "is there a 137 next door?".

## A dance of schemes
Karl Schaffer's "dancing topologically" asks what can be reached from where without breaking a rule.  Our rule: stay a valid rank-23 scheme with support at most 150.  Five schemes, every pair, both directions.  The 138 and its one-flip 139 are connected (a control); a published HKS 139 walks all the way to Smirnov's 139 (its endpoint is Smirnov's scheme term for term).  But from the 138 to *any* of the three ±1 139s, no walk ever shared more than 4 of 23 products with its target.  The 138 sits in a different room of the house.

## A floor, proven
The history-of-mathematics prompt — Hurwitz proving that 1, 2, 4, 8 are the only normed-division dimensions — suggested asking what can be *proven* impossible.  The result is small but real: **any rank-23 scheme, over any field, has at least 29 nonzeros in each of its three factor slots, so support at least 87.**  The proof fits in half a page: every entry of A must be touched by at least three products (the slice of the tensor there has rank 3), and entries touched by exactly three force those products into single rows of B and C, so such entries cannot share products.  Known schemes have 44–51 per slot (Figure 8a).  The floor is 50 below the target; the gap is cancellation, which slice arguments cannot see.

![Figure 8]({{artifact:art_dd8ef27d-bbda-45d1-b6b6-c058e8ca7eca}})

*Left: per-slot nonzero counts of the six known rank-23 schemes against the proven floor.  Right: 102 of 103 sampled UNSAT certificates re-proved with DRAT proofs checked by drat-trim; checking costs about as much as solving.*

## Search from below
Could a SAT solver, with nothing planted, decide whether a rank-23 scheme of support ≤ B exists mod 2 or mod 3 — climbing B until it meets 137 from below?  Pre-registered gates said: first show you can find Laderman at B = 153 and the 138 at B = 138.  Neither finished in two hours.  B = 69 is refuted in seconds (trivially); B = 80 shattered into cubes that would not close in 16 CPU-hours — and 80 is already below the proven 87.  Global support-bounded SAT is nowhere near 137 on a desktop; the ladder is recorded so nobody repeats it without far more compute.

## Proofs you can check
The computational-mathematics prompt had two concrete suggestions.  *Proof logging*: 103 of this campaign's archived UNSAT certificates, sampled across six families, were re-solved with CaDiCaL writing DRAT proofs and every proof was checked by drat-trim, compiled from source.  102 verified, one timed out, none rejected; a known-SAT instance produced no proof, and deleting a single core lemma made the checker reject the proof every time it could.  Along the way a Windows defect in PySAT's proof output was found and worked around.  *Cube-and-conquer*: it passed its gate (recovering a planted improvement in one cube) but on the six open 7-product neighbourhoods it ran at 21 cubes per hour against 3,066 cubes — 143 hours per pass — so all six stay open.

## What the other prompts gave
Magic-state cultivation and T-count compilers are tensor-rank problems too, but over GF(2) for a different tensor; nothing transfers.  Newton polygons are tropical geometry, already tried by a parallel lane (pseudo-solutions only).  Neural networks are what a scheme *is* — a two-layer bilinear network — and the continuous methods that follow from that view were tried in phases 1 and 2 and stalled in degenerations.

## Where it stands
No 137.  Two new things that are true: a support floor of 87 for every rank-23 scheme, and checkable proofs behind a sample of the certificates.  The open cases are listed, with the cost of closing each, in the report's §12.
