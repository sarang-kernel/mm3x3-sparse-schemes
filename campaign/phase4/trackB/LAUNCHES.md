# Track B launches
1. Main run (runs/main): declared config.json 2026-10-19 20:57:05; first start 21:00 stopped at ~21:04 (job-claim race, partial logs discarded), relaunched 21:04:33 with exclusive-lock claiming. S=200000, plateau 1000, exc 10000, p=3 for 17,376 HKS (1 seed) + 14 non-HKS (10 seeds), p=5,7 for non-HKS.
2. Launch 2 (runs/launch2): declared 2026-10-19 22:39:08, to run after the HKS queue empties: 14 non-HKS starts x 10 seeds x S=4,000,000 mod 3, same walker and policy. Walks not finished by the wall deadline are not counted.
3. Launch 3 (runs/launch3): declared 2026-10-20 04:12:51: 303 HKS class representatives x 1 seed x S=4,000,000 mod 3, same walker and policy; STOP at the wall deadline, unfinished walks not counted.
