# Support of the 2025–2026 low-addition rank-23 schemes (checked Oct 12 2026)

> **Citation erratum (23 Oct 2026, phase 7).** 52 = arXiv 2609.06588 by Hugo Nielsen. Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Why: six recent papers report rank-23 schemes with 52–60 additions after common-subexpression sharing. They postdate the
Heule–Kauers–Seidl collection and had never been checked for *support*, which is what the hill scores. A cheap lookup.

Sources (arXiv): 52 = 2609.06588 (Nielsen; Karstadt–Schwartz basis change, scheme composed here with BU/BV/BW from the paper's
own verification script), 55 = 2607.28676 (Karunaratne & Idamekorala), 56 = 2604.27645 (Sun), 58 = 2512.21980 (Perminov), 60 = 2508.03857 (Stapleton).
59 = 2601.05272 gives no scheme in the paper (external repository only; not fetched).

Authors taken from the arXiv abstract pages' author fields (checked Oct 12 2026).

All five parsed schemes are exact over Z (all 729 identities), coefficients in {-1,0,1}.

| scheme | support as published | best support after GL3(F3) basis change mod 3 (40 restarts) | perfect-pairing core | core class (MAP-Elites cell) | class best known |
|---|---|---|---|---|---|
| 52 (Nielsen 2026, composed with basis change) | 149 | 148 | yes | SMIRNOV | 138 |
| 55 (Karunaratne & Idamekorala 2026) | 177 | 155 | no | cell0002 | 142 |
| 56 (Sun 2026) | 175 | 153 | yes | cell0001 | 142 |
| 58 (Perminov 2025) | 175 | 153 | yes | cell0001 | 142 |
| 60 (Stapleton 2025) | 152 | 147 | yes | cell0034 | 145 |

## Conclusion
- None is close to 138: the lowest is 149 (the 52-addition scheme, which is in Smirnov's core class). Low addition count comes from
  sharing, not sparsity, as the mm3x3 README warned.
- None brings a new core class: they fall into Smirnov's class and three classes already in the archive (cell0001, cell0002, cell0034),
  each of which already has a better scheme (138, 142, 142, 145).
- No new seed or candidate for the hill from this direction.
