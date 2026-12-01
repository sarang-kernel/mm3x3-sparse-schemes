# RESULT (idea 5): MAP-Elites over core classes — 8 h, 17,962 mutations

**Outcome: diversity yes, improvement over 138/139 no.** No rank-23 scheme ≤ 137 and no rank < 23 appeared.
The best non-Smirnov scheme stays at **144** (class C01, seeded and never improved). This agrees with the exhaustive
proof that C01's 144 cannot be improved by rebuilding ≤ 4 products (S10).

## Run
- Seeds: 47 population schemes, the 138 and Smirnov's 139. The initial archive had the 8 perfect classes of S9 (gate a passed).
- Each mutation was one flip-graph walk (300k steps, T 1.0→0.3, basis descent), started from a uniformly chosen cell's elite.
  Both the walk's best and its final state were offered to the archive. No walker BUG (gate b passed).
- 17,962 mutations, 307 insertions, 192 within-cell improvements, 6 workers, deadline reached.

## Archive at the end
- **115 cells**: 21 perfect-pairing core classes (8 seeded + **13 new**) and 94 non-perfect cells (best 144, 145, 145, 149).
- **19 of the 21 perfect classes are not among Lane B's 565 enumerated mirror-compatible core types.** Only the Smirnov class (cell0000, computed match: A_419.txt) and cell0060 (computed match: A_538.txt) are.

| cell | origin | first support | final best | in Lane B's 565? |
|---|---|---|---|---|
| cell0000 | seed | 143 | 138 | yes |
| cell0001 | seed | 144 | 144 | no |
| cell0006 | seed | 156 | 147 | no |
| cell0017 | found | 154 | 148 | no |
| cell0003 | seed | 151 | 151 | no |
| cell0020 | found | 151 | 151 | no |
| cell0034 | found | 169 | 151 | no |
| cell0016 | found | 152 | 152 | no |
| cell0019 | found | 156 | 152 | no |
| cell0018 | found | 163 | 153 | no |
| cell0009 | seed | 160 | 155 | no |
| cell0051 | found | 160 | 156 | no |
| cell0007 | seed | 157 | 157 | no |
| cell0027 | found | 163 | 157 | no |
| cell0011 | seed | 162 | 159 | no |
| cell0010 | seed | 160 | 160 | no |
| cell0033 | found | 161 | 161 | no |
| cell0060 | found | 167 | 161 | yes |
| cell0041 | found | 178 | 163 | no |
| cell0089 | found | 164 | 163 | no |
| cell0082 | found | 176 | 176 | no |

## What it means
- Uniform parent selection did keep weaker classes alive and improved them: 156→147, 169→151, 163→153, 178→163, 160→155.
  But it did not give any class a route below 144. The non-Smirnov classes bottom out 6+ above Smirnov's class.
- Combined with S9/S10: under flip-graph moves, every core class other than Smirnov's has a floor of ≥ 144.
  This makes Smirnov's core a strong candidate for the only route to ≤ 139 that this move set can reach.
- Remaining non-local options: idea 6 (exact assembly from a large library; needs the published scheme collection) and idea 7 (evolving the search operators).


## Launch 2: archive merged with the HKS census (8 h)
- Gate passed: after seeding, both 142s were elites (cell0001 C01-class and cell0002 non-perfect).
  15 cells were improved by published schemes; 3 cells were new.
- 17004 mutations; 16 within-cell improvements, 16 new cells. Final archive 134 cells.
- Best improvements: [(151, 147, 'cell0030'), (153, 150, 'cell0027'), (152, 151, 'cell0012'), (159, 154, 'cell0117'), (160, 156, 'cell0095'), (163, 159, 'cell0038')].
- **Top of the archive unchanged:** [(138, 'cell0000', 'seed', True), (142, 'cell0001', 'hks_seed', True), (142, 'cell0002', 'hks_seed', False), (144, 'cell0004', 'cell0004', False), (144, 'cell0006', 'hks_seed', True)].
  Nothing ≤ 137; no rank < 23. Neither 142 improved, nor did Smirnov's class (138).

## Conclusion across both launches (36k mutations)
Flip-graph walks with diversity preservation, seeded with every core class we and Heule–Kauers–Seidl have found, leave the floor where it was:
Smirnov's class 138, the next classes 142/142/144. The floors coincide with schemes that exact search proves are 4-product (138/139: 5-product) optimal.
