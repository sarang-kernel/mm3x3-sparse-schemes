# Mod-3 census of the Heule–Kauers–Seidl collection (17,376 schemes)

Source: www.algebra.uni-linz.ac.at/research/matrix-multiplication (all 17,376 `.exp` files; saved as hks_3x3_rank23_collection.tgz).
Overlap: P1 used these as seeds for mod-2 walks; P13 ran real-valued continuation from the 4,812 with published support ≤ 155.
Neither did a mod-3 basis-optimised census or a core classification.

## Method
Each scheme was parsed, checked exactly over Z, given 10 random-restart GL3(F3) basis descents (flipgf3 GAUGEHOP), and its best basis was core-classified (classify_cores.py).

## Results
- All 17,376 are exact over Z, and all remain valid after the basis change. The change lowers support for 7,044 (mean 159.3 → 158.2).
- Support histogram ≤ 146: [(139, 3), (140, 3), (141, 5), (142, 11), (143, 15), (144, 39), (145, 70), (146, 109)].
- 28 core cells (15 perfect-pairing cells hold 14,133 schemes). Smirnov's class holds 9,531 schemes, best 139 (Smirnov's own and 2 others).
- MAP-Elites (idea 5) had already found 25 of these 28 cells; 3 are new. The archive's other 90 cells do not occur in the collection.
- **Best outside Smirnov's class: 142, twice**:
  - a non-perfect cell (MAP-Elites cell0002, whose best was 145);
  - the C01 class (cell0001, whose best was 144).

| best mod-3 support | scheme id | MAP-Elites cell | perfect pairing | schemes in cell |
|---|---|---|---|---|
| 142 | 12a3b2djm4n/i49w199c23ci-000 | cell0002 | False | 2837 |
| 142 | 14a2b2dj4n/i8w187c467g-000 | cell0001 | True | 1688 |
| 144 | 13a3b2dj4n/i16w193c239e-000 | cell0006 | True | 415 |
| 145 | 13a2bdgjm4n/i139w199c23ci-000 | cell0004 | False | 124 |
| 145 | 13a3b2dj4n/i16w201c346j-000 | cell0034 | True | 1674 |
| 146 | 8a4b4d4k3n/i92w179c347f-000 | cell0017 | True | 9 |
| 151 | 12a3b2djm4n/i49w215c38ah-000 | NEW | True | 83 |
| 151 | 12a3b3dj4n/i26w233c48ae-000 | cell0023 | False | 146 |
| 151 | 13a3b2dj4n/i16w209c347c-000 | cell0030 | False | 50 |
| 152 | 12a3b2d2j4n/i27w207c346d-000 | cell0012 | False | 50 |

## Follow-up: exhaustive 4-product rebuilds of the two non-Smirnov 142s (budget 141, mod 3)
| scheme | Kruskal-certified | SAT instances | result | gates (A/B/C) |
|---|---|---|---|---|
| `12a3b2djm4n/i49w199c23ci-000` (non-perfect cell) | 8,200 | 655 | **all UNSAT** | 5/5 valid 142 · 6/6 UNSAT · control 146 → 145 SAT |
| `14a2b2dj4n/i8w187c467g-000` (C01 class) | 7,417 | 1,438 | **all UNSAT** | 5/5 valid 142 · 6/6 UNSAT · control 149 → 146 SAT |

Both 142s are optimal under every 4-product rebuild mod 3, like the 138, the 139 and our C01 144. So far, every class's best scheme examined this way is locally rigid at radius ≥ 4.
Run folders: Documents\mm3x3-sweeps\m4_h142np, m4_h142c01 (27 min each, 3 workers).
