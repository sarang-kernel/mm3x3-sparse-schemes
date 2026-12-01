# Part 13 — Phase 8: three 138s, one island
<!-- phase8-2026-10-28 -->

We started this phase by counting what we already had.  Every support-138 file on disk reduces to three exact schemes.  One is the inherited 138.  The other two came out of our own phase-5 re-completion tests and had been filed as copies.  They are not copies: no signed permutation or rescaling of the bases, and no change of basis that keeps their common mod-3 pairing of products, turns one into another (a change of basis that pairs the products differently has not been ruled out).  But all three have the same zero pattern, and reduced mod 3 they are the same scheme.  We then listed every scheme on that pattern whose coefficients are signed powers of two up to 2⁸.  The list has exactly these three entries.

> Correction (1 and 2 November 2026). A and B are not two schemes: a symmetry of the problem that pairs their products differently from their common mod-3 image, and so lies outside these tests (a slot permutation followed by permutation and diagonal changes of basis), carries A onto B product for product (kernel-checked, theorem Mm3x3.Equivalence.A_equiv_B in campaign/lean/mm3x3_lean_verification). The 138s in hand are two schemes up to symmetry, R and A, and R and A are inequivalent under the full symmetry group over the rationals and every extension field (reverification/gl_equivalence). On R's support pattern the dyadic schemes are exactly R, A and B for every bound on the exponents (reverification/dyadic). See ERRATA.md. <!-- correction blog-p8 -->


The rest of the phase measured how isolated the 138 is.  We tried all 177 billion changes of basis over F₃, and none makes it sparser.  We explored its flip graph exhaustively over five finite fields and over the dyadic rationals, and each component contains exactly one 138.  Detours through rank 24 lead back to it, and nothing supported inside its own pattern is sparser.  In every place we could search completely, the 138 sits alone.

![The 138 is alone in every flip component]({{artifact:art_94027a89-e7ea-4a08-a06b-4586c6da7626}})
