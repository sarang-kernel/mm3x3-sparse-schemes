# Part 12 — Phase 7: asking the literature first
<!-- phase7-2026-10-23 -->

Before writing to anyone, we checked what the authors had already published, in their papers, their code and their data.

**Smirnov's approximate algorithm was public all along.** Benson and Ballard ship it in their *fast-matmul* repository. We verified it: 20 products whose sum is the 3×3 product plus terms in ε, ε², … ε¹⁰. The hope was that at a well-chosen ε the leftover error would be a tensor of rank 2, which would give an exact algorithm with 22 multiplications. It is not: the error is as "full" as a tensor of this shape can be at every ε we tried. Absorbing up to six of the products into it does not help either.

**Every published F₂ scheme sits at support 139 or above.** Kauers' collection holds 62,239 rank-23 decompositions over the two-element field. For each one we searched all 4.7 million changes of basis for the sparsest form. The minimum is 139, reached by exactly one class: Smirnov's. Any integer scheme reduces mod 2 to an F₂ scheme that is at least as sparse. So an integer scheme with 137 or 138 nonzeros would need an F₂ shadow that nobody has published yet. Our 138 escapes this argument only because its coefficients include 1/8.

**The "two new 139s" are new only over the integers.** Mod 2 they collapse onto Smirnov's class, like the other two.

**The citation audit** found an outdated sentence about the state of the art and two misnamed authors, and showed that several standard results we had used were uncited. One claim was too strong: that our move set is "provably incomplete" holds only for our capped moves, since Kauers and Moosbauer proved the full flip graph is connected. All of these are fixed, with an errata table.

What is left for people: who found the 138, whether Smirnov ever saw fewer than 139 nonzeros, and whether Kauers holds unpublished integer or F₃ data. The drafts are in the archive.
