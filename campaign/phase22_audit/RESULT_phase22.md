# Phase 22 result: audit of the earlier phases' UNSAT answers in the six-product rebuild of R

Run on k999 from 2026-12-24T16:39Z to 2026-12-25 (POOL_DONE before 00:13Z), under the pin of ledger entry 645
(pinned22.sha256 = 62ba1f27…; PREREG_phase22.md draft 3 = 92aaf1eb…). The pinned files still matched their SHA-256s
after the run. Everything below comes from `summarize22.py` (RESULT_phase22.json, SHA-256 95382460…) and
`subset22.py` (subset22.jsonl, 4bed760a…); the pool's records are cert/xcert.jsonl (864 lines, 8d9b8149…).

## Outcome

| source | rows | checked | sat | rejected | subset failed | open | 95 % upper bound on the false-UNSAT rate |
|---|---|---|---|---|---|---|---|
| Q3 (credited from Phase 13) | 250 | 250 | 0 | 0 | 0 | 0 | 1.19 % |
| E16 (Phases 16 and 17) | 428 | 428 | 0 | 0 | 0 | 0 | 0.70 % |
| E20 (Phase 20) | 183 | 183 | 0 | 0 | 0 | 0 | 1.62 % |
| all | 861 | 861 | 0 | 0 | 0 | 0 | 0.35 % |

Every one of the 861 sampled UNSAT rows ended with an LRAT proof verified by lrat-check at the first attempt, and every
row passed the formula-identity check (audited clauses a sub-multiset of the original formula's, the DIMACS clause
digest and SHA-256 equal to the builder's, r14x.py = 0439f9ec…). No row was satisfiable, no proof was rejected, no row
needed the tail pass, and nothing was open. By group of strata: 27–36: 551 rows, 37–38: 271, 39–42: 39, all checked
(counts only; no bound is stated for a group).

Controls: the three Phase 21 audit rows reproduced their DIMACS and proof SHA-256s byte for byte before any sample row
started.

Resources: 226.1 CPU-h in all (cap 600). Per row: median 536 s, 90th percentile 2,249 s, maximum 9,058 s of CPU.
Proofs: median 0.94 GB, maximum 10.4 GB. 27 proofs kept as zstd copies in /ephemeral/sarang/p22proofs/kept.

## What this licenses

Of the 861 sampled UNSAT rows of Phases 13, 16 and 20, all 861 were confirmed by an independently checked proof of the
encoded formula that the original solver answered; these rows move to tier (i′). Treating the salted hash as a random
selection of orbit representatives, the rate of false UNSAT answers among the 43,406 rows is at most 0.35 % (one-sided
95 % Clopper–Pearson, binomial), and at most 1.19 %, 0.70 % and 1.62 % within the three sources, each separately at 95 %.
The audit bounds an error rate; it does not make the unsampled answers proofs, it checks the CNF formulas and not their
encoding, and it does not cover the 2,100 ALL_REFUTED representatives outside tier (iii).

Disclosure (from the pre-registration): draft 2's rehearsals started five sample rows before the pin; the pinned run
solved all 861 again from an empty folder, and the result above is the pinned run's alone.

Correction (28 Dec 2026). "Solved five" above was imprecise. Five eventual sample rows were started during the draft-2
rehearsals; two completed with verified proofs (keys 1,2,6,7,14,18 and 0,1,6,10,14,15) and three were stopped before
completion, as ledger entry 645 and REHEARSAL_phase22.md record. Rehearsal results were excluded from the tally; the final
run processed all 861 sampled rows afresh after the three controls passed. Timing: the launcher logged 16:39:35 UTC on
24 December, ledger entry 645 is stamped 16:40:03 (host clock, no zone), the last control finished at 16:52:29 UTC and
the first sample row at 16:53:57 UTC. The ledger is a local hash chain, not an external timestamp.
The audit's 861 rows and Phase 21's 69 audited rows are disjoint and are two separate audits (930 rows in all); neither
is a quality score for the 1,233 checked core-closed formulas, which are a different layer of evidence.
See ADDENDUM_phase22.md for the keyed sample-selection export, the flag register and the independent core check.
