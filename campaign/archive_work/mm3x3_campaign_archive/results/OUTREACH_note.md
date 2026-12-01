# Outreach note (draft for the user to send; adapt the greeting per recipient)

> **Citation erratum (23 Oct 2026, phase 7).** Superseded by `results/OUTREACH_computed_answers.md` (several questions are answered by public data) and `results/OUTREACH_emails.md` (drafts for the rest). Full list: `results/CITATION_AUDIT.md`. <!-- phase7-2026-10-23 -->

Subject: 3×3 matrix multiplication at rank 23 — data request and an open question about rank 22 over F_3 / Z[1/2]

Dear [Dr Smirnov / Prof. Kauers / Prof. Heule / Mr Tomar / Mr Perminov],

I am running an independent, fully documented search campaign on the 3×3 matrix-multiplication tensor (rank 23; support, i.e. number of nonzero coefficients, as the secondary objective).  The archive — code, pre-registrations, logs, exact certificates and DRAT proofs — is public [link], and I would like to ask for specific data or advice, with full attribution in anything that results.

What we have:
- An exact rank-23 scheme of support 138 with coefficients ±2^k (k ∈ [−3, 3]), one below Smirnov's 139; its attribution is unresolved and we would value any pointer to a prior source.
- Exact certificates (mod 3 and mod 5, with sampled drat-trim-checked proofs) that no support-137 scheme lies within 5 products of it, and that no support-138 scheme lies within 5 products of the published 139.
- After arXiv 2610.11823 (rank over F_2 is 23): exact exclusions of rank 22 over F_3 for Z3-cyclic (f = 19, 22) and all S3-symmetric schemes with 16 fixed products; and a proof that no rank-22 decomposition over C shares ≥ 20 of its 23 terms with any known rank-23 scheme (≥ 19 over F_3).
- 5.3 × 10^9 flip-graph moves mod 3/5/7 from all 17,376 published schemes with no rank reduction; and the observation that mod 3 Laderman's scheme is an isolated flip-graph vertex while Smirnov's family lies in a component with > 10^6 states.

Requests:
1. [Smirnov] Could you share the explicit border-rank-20 approximate algorithm for ⟨3,3,3⟩ (the ε-polynomial factor matrices)?  We want to test whether its error tensor has small exact rank at ε a power of 2 — a route to a rank-22 scheme over Z[1/2], which is the only ring left open by the F_2 result.
2. [Kauers] Do your flip-graph collections include runs over Z_3 (not Z_2) for 3×3, and were any rank-22 states ever observed before verification?  Also: is a list of the flip-component structure of the HKS schemes mod 2 available?
3. [Heule] Would the matrix-challenges benchmark accept a set of rank-22 mod-3 symmetric instances (cyclic f ∈ {1,…,16}, mirror classes) that timed out for us at 30 min?  They are small (≈ 30 k variables) and open.
4. [Tomar] From your enumeration statistics (nodes, leaves, time per leaf), could you estimate what a complete decision over F_3 would cost, and whether the capacity tables generalise?  Our crude scaling model gives ≥ 10^9 vCPU-h, which we suspect is too pessimistic.
5. [Perminov] Have your Z_3 runs on 3×3 recorded the minimum rank reached and the number of distinct schemes visited?  We would like to compare component statistics.

I am happy to share any of our data in return and to acknowledge any help explicitly.

With thanks and best regards,
[name, affiliation, link to archive]

## Addendum (22 Oct 2026) — items to add to the note after phase 6
What we have, continued:
- Four pairwise inequivalent exact (±1) rank-23 schemes of support 139 over F_3 under GL3(F3)^3 ⋊ S3 (Smirnov's, the HKS scheme 11a3b3d2j4n/i41w163c235e-000, and two that match nothing in the HKS collection under a pencil-rank invariant that separates 17,366 of its 17,376 schemes); all four are 4-product rigid at support 138 mod 3 (8,855/8,855 UNSAT each).  [Heule / Kauers] Are the two unmatched 139s known to you?  Files attached (`laneA_139.txt`, `new139_classD_flip_of_hks_10a4b4dj4n.txt`).
- A theorem over F_3: no decomposition of rank < 26 is invariant under simultaneous conjugation by a Singer cycle of order 13 (orbit-equation argument, 2-minute exact computation, controls included), closing an instance CaDiCaL could not decide in 4 h.  [Kauers / Moosbauer] Is this known, and does the orbit-equation reduction appear in your symmetric-scheme work?
- Exhaustive mod-3 flip-graph census of all 318 known schemes (floors ≥ 139 except the 138's own basin) and a barrier measurement: rank-24 excursions from Smirnov's basin return to it at every support cap up to 158 (319 M excursions).  [Perminov] This is the component statistic we would most like to compare with your Z_3 data.
- The exact Z[1/2] flip component of Smirnov's 139 under support cap 145 exceeds 1.5 M states on our machine; [anyone with a 64 GB machine] closing it (and the 138's) is a 10-GB, few-hour job with our `flipbfs_dy.c`.
