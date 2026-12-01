# Result: no support-137 scheme within 4 products of the 138, mod 5 — exhaustive

Pre-registration: `PREREG_m4_p5.md` (saved before launch). Log: `m4p5_log.jsonl`. Launch record: `LAUNCHES.md`.
Run folder on the user's disk: `Documents\mm3x3-sweeps\m4_p5\`.

## Statement

**Proven mod 5:** there is no scheme of rank 23, valid mod 5, with support <= 137, that shares at least 19 of
its 23 rank-one terms with the 138 (mod 5). No symmetry is imposed on the rebuilt products.

Consequence over Q: no rational rank-23 scheme with support <= 137 whose coefficients are all 5-adic units and
which agrees with the 138 on 19 rank-one terms modulo 5. Unlike the mod-3 result, this class **includes
coefficients 3 and 1/3** (and every +/-2^k).

## Evidence

| item | value |
| --- | --- |
| four-sets of products | all C(23,4) = 8,855 |
| instances solved | 4,465 orbit representatives under the scaled mirror (verified mod-5 tensor symmetry fixing the 138 mod 5) |
| independent coverage check | 8,855 / 8,855 covered by a logged instance or its mirror image; 0 missing |
| result | 4,465 / 4,465 UNSAT at budget 137; 0 SAT, 0 timeout, 0 error |
| solve time per instance | min 5.2 s, median 68.9 s, 99th percentile 325.6 s, max 659.3 s (limit 900 s) |
| compute | 112 CPU-hours (estimate was 79), local 8-core machine, 7 workers |
| calibration gate | 5/5 SAT at budget 138, support 138, independently valid, at **each** launch |

Solver: `gfplns.py` encoding plus loss-free symmetry breaking (`gfplns_sb.py`): the first nonzero entry of U and
of V in each freed product is 1, and freed products are sorted by first nonzero U position. Pre-validated against
the unmodified solver (7/7 identical results, 6x faster).

## Launches (stop rule 4 was exercised)

1. Launch 1 hit its pre-registered 16 h deadline with 4,431 / 4,465 resolved, all UNSAT.
2. Launch 2 was declared afterwards in `LAUNCHES.md` as a resumption of the 34 unresolved cases, with the same code,
   calibration gate and stop rules and a 1 h deadline. It passed its gate and resolved all 34 (UNSAT) in 631 s.

The deadline worked as a compute guard and did not change any result: no case was resolved differently, and none was
counted before it actually finished.

## Scope and what this does not exclude

* **Mod 5 only.** A 137 whose coefficients involve 5 or 1/5 is not covered by this run.
* **Neighbourhood in the 138's own basis.** Not up to basis change.
* **Solver trust.** CaDiCaL 1.5.3 via pysat, no DRAT certificates exported (same standard as all earlier exact
  results in the project). The symmetry-breaking clauses are a new component: they were checked against the
  unmodified encoding (same answers, and the 138 survives them at budget 138 on every calibration set) but
  not proved correct formally; the argument for loss-freeness is in the source comments.

## Combined with the mod-3 sweep

Together with `RESULT_m4_exhaustive.md` (mod 3, 8,855 / 8,855 UNSAT), there is no support-137 scheme within 4 rank-one
terms of the 138 among rational schemes whose coefficients avoid 3 in numerator or denominator (mod-3 result), and
none among those whose coefficients avoid 5 (mod-5 result). A 137 escaping both would need a coefficient divisible by
3 or with 3 in its denominator AND likewise for 5 -- for example a coefficient such as 1/15 or 15, or two coefficients
of the form 1/3 and 1/5. That is the narrow class left open within this neighbourhood.
