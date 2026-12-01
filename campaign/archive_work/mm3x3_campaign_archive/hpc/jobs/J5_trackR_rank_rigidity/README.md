# J5 — rank-rigidity certificates around the 15 known schemes (track R), the parts beyond one desktop
Status: m ≤ 4 complete over C (exact pencil certificates) and mod 3/5; m = 5 complete mod 3 for all 15 schemes (RESULT_phase6 §5f); 3 m=4 mod-7
instances open; m = 5 mod 5 and mod 7, m = 6 and m = 7 (mod 3 first) not solved.  Survivor counts: m=5 ≈ 1,600 total; m=6 ≈ 1.5–3.5 k per scheme;
m=7 15–36 k per scheme (`filter_m6.json`, `filter_m7.json`).  Measured: a mod-3 instance decides in seconds to minutes with a 3·10⁷ conflict budget;
mod 5 is ≈4× slower, mod 7 ≈16×.  Estimates: m=5 mod 5+7 ≈ 300 core-h; m=6 mod 3 ≈ 3,000 core-h; m=7 mod 3 ≈ 70,000 core-h.
`python make_jobs.py runs/m6_p3 6 --p 3 --timeout 3600` then start N copies of `common/rworker900.py runs/m6_p3 <id>` (file-queue workers;
rename-claim, log.jsonl).  Reading: all UNSAT at m ⇒ no rank-22 scheme shares ≥ 23−m products with any known scheme; SAT ⇒ a rank-22 scheme
over F_p sharing 23−m products (100 points if it lifts; the residual tensor of rank m−1 is written to the log).
