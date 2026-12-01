# Result: no support-137 scheme within 4 products of the 138 (mod 3) — exhaustive

Pre-registration: `PREREG_m4_sweep.md` (saved before launch). All stop rules held; the sweep ended on
"completed". Log: `m4_log.jsonl` (one JSON line per instance).

## Statement

**Proven mod 3:** there is no scheme of rank 23, valid mod 3, with support <= 137, that shares at least 19 of
its 23 rank-one terms with the 138 (mod 3). No mirror symmetry is imposed on the rebuilt products.

Consequence over Q: no rational rank-23 scheme with support <= 137 whose coefficients are all 3-adic units
(no factor 3 in any numerator or denominator -- this includes every +/-2^k scheme) and which agrees with the 138
on 19 rank-one terms modulo 3.

## Evidence

| item | value |
| --- | --- |
| four-sets of products | all C(23,4) = 8,855 |
| instances solved | 4,465 mirror-orbit representatives (mirror verified to be a tensor symmetry fixing the 138 mod 3) |
| independent coverage check | 8,855 / 8,855 four-sets covered by a logged instance or its mirror image; 0 missing |
| result | 4,465 / 4,465 UNSAT at budget 137; 0 SAT, 0 timeout, 0 limit, 0 error |
| solve time per instance | min 8.4 s, median 18.3 s, max 46.4 s (limit 300 s) |
| compute | 23.7 CPU-hours, ~3.5 h wall on 7 workers |
| calibration gate (run at each launch) | 5/5 random four-sets SAT at budget 138, support 138 |
| solver calibration | 6/6 SAT at 138 and 16/16 UNSAT at 137 before the sweep |

Phase 1 (the 780 representatives containing slot 2, the near-miss slot) completed first: 780/780 UNSAT.

## Scope and what this does not exclude

* **Mod 3 only.** A 137 with a coefficient involving 1/3 does not reduce mod 3 and is not covered.
* **Neighbourhood in the 138's own basis.** "Shares 19 rank-one terms" is not up to basis change; a 137 lying
  near a gauge-transformed copy of the 138 is not excluded.
* **Solver trust.** UNSAT comes from CaDiCaL 1.5.3 via pysat using `gf3lns.py`'s encoding unchanged. Proof
  certificates (DRAT) were not exported, the same standard as the existing mod-3 claims in the corpus.

## Where it sits

The analogous statement for the previous record already existed: all 8,855 four-product (and 33,649
five-product) rebuilds of Smirnov's 139 were certified impossible at 138, mod 2. This is the same statement for
the current record at the next support level, mod 3, which is the prime that can see its +/-2^k coefficients.
Together with the earlier symmetric exclusions, both the symmetric and the non-symmetric small neighbourhoods
of the 138 are now closed mod 3.

## Incident

The driver crashed once at 2,446 instances: on Windows `os.replace` raises PermissionError when another
process holds the target file open, and the monitor was reading the status file at that moment. The append-only
log was intact (2,446 parseable lines, no duplicates) and no workers were orphaned; status writes now retry, and
the run resumed from the log within the pre-registered time budget.

## Next, in order of cost

1. **m = 5, mod 3** (33,649 five-sets, ~16.9k orbits): the direct extension. Instances will be slower; expect on
   the order of 100+ CPU-hours, which calls for remote compute.
2. **m = 4, mod 5** (the thirds world, with the general-p encoding): roughly 8x the clauses per product, so
   order 10x this sweep's cost.
3. A gauge-aware neighbourhood (rebuild after a basis change), which neither this sweep nor any earlier one covers.
