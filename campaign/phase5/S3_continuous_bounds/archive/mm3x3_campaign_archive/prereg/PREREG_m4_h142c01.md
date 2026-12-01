# PREREG: all 4-product rebuilds of the published non-Smirnov 142 `14a2b2dj4n/i8w187c467g-000` (HKS collection, best mod-3 basis), budget 141

- Why: the census found two schemes at 142 outside Smirnov's core class (the best non-Smirnov supports known to us).
  Are they locally improvable, unlike the 138 and the 139?
- Subsets: all 8,855. 7417 are Kruskal-certified; 1438 go to the span-restricted mod-3 SAT (60M conflicts, 1800 s).
  LIMIT/TIMEOUT are never counted as UNSAT.
- Gates:
  - (A) 5 random sets at 142 return a valid 142;
  - (B) 6 Kruskal-certified sets UNSAT at 141;
  - (C) positive control: this scheme plus one support-raising flip (support 149); rebuilding [0, 1, 11, 16] at budget 148 must return SAT.
- Stop: first SAT ≤ 141 (then classify the core and compare with Smirnov's class); STOP file; 6 h deadline; completion.
