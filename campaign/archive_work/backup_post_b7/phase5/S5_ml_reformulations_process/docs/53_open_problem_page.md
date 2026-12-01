# #53 Crowd / Polymath-style open problem page

Decision: NOT-RUNNABLE as a scored method (publishing is not a search run).  The archive (mm3x3_campaign_archive.tgz: README, MANIFEST,
blog/, results/, 15 verified rank-23 schemes, HKS census) is already the content of such a page.  Suggested page skeleton:
- Statement: find an exact rank-23 bilinear algorithm for 3x3 matmul with <= 137 nonzero coefficients, or any rank-22 algorithm over Q (F_2 is closed by Tomar 2026).
- What is known: 138 (ours, dyadic, isolated flip component), 139 (Smirnov; Lane A), HKS 17,376 schemes are all +-1 (mod-2-visible, cannot be rank 22 by Tomar).
- Open items, each with a runnable file: 6/7-product neighbourhood cubes of Smirnov; the rank-22 F_3 symmetric instances; dyadic flip walks.
- Verification: verify_s5.py (729 identities + 200 random products) so that any contributed scheme can be checked in seconds.
Points: 0.
