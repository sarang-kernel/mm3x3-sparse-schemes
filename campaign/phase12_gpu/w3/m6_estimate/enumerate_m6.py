"""Applies the m5mod3 instance construction to k = 4, 5, 6 and draws the timing sample for k = 6.

Construction (as in campaign/m5_138, PREREG_m5_138.md and check_kruskal_orbits.py):
  1. all k-subsets I of the 23 products of the 138 mod 3;
  2. Kruskal filter: certified (UNSAT at budget 137 without a solver call) iff k_U + k_V + k_W >= 2k + 2, with the
     Kruskal ranks of the freed products' factor families over F_3;
  3. the uncertified subsets are closed under the mirror involution pi (pi.txt) and one subset per pi-orbit is sent
     to the solver (representative = lexicographically smaller of I and pi(I)).
Validation against the stored numbers: k = 5 must give 27,538 certified, 6,111 uncertified, 3,066 orbit reps;
k = 4 must give 7,974 certified (OPTIMIZATION.md) and 4,465 pi-orbits of all 8,855 subsets.  The fast Kruskal ranks are
checked against the verbatim krank() of check_kruskal_orbits.py on random subsets.
For k = 6 the span-restricted slots (flattening of the residual of rank 6, spans_for of m5worker) are tabulated over all
uncertified representatives, and a random sample is drawn with a fixed seed.
Usage: python enumerate_m6.py SEED NSAMPLE  -> m6_enumeration.json, m6_reps_unsettled.json, m6_sample.json
"""
import json, random, sys, time
from collections import Counter
from itertools import combinations
import gf3lns_span as G
from m6common import SCHEME, PI, FastKrank, kranks, img, orbit_reps, spans_for

SEED, NS = int(sys.argv[1]), int(sys.argv[2])
t0 = time.time()
S = G.load3(SCHEME)
assert len(S) == 23 and G.valid3(S) and G.sup(S) == 138
assert all(PI[PI[i]] == i for i in range(23))
FK = FastKrank(S, 3, 6)
out = dict(seed=SEED, n_sample=NS, t_precompute_s=round(time.time() - t0, 1), by_k={})
rng_chk = random.Random(SEED + 1)
per_k = {}
for k in (4, 5, 6):
    subs = list(combinations(range(23), k))
    K = {I: FK.kranks(I) for I in subs}
    chk = rng_chk.sample(subs, min(2000, len(subs)))
    agree = all(K[I] == kranks(S, I, 3) for I in chk)
    cert = [I for I in subs if sum(K[I]) >= 2 * k + 2]
    rest = [I for I in subs if sum(K[I]) < 2 * k + 2]
    reps_all = orbit_reps(subs)
    reps_rest = orbit_reps(rest)
    fixed_pts = sum(1 for I in rest if img(I) == I)
    prof = Counter(tuple(sorted(K[I])) for I in reps_rest)
    per_k[k] = (K, reps_rest)
    out["by_k"][k] = dict(subsets=len(subs), kruskal_certified=len(cert), uncertified=len(rest),
                          uncertified_pi_fixed=fixed_pts, orbit_reps_uncertified=len(reps_rest),
                          orbit_reps_all_subsets=len(reps_all), fast_krank_agrees_verbatim_on=len(chk) if agree else -1,
                          krank_profiles_of_uncertified_reps={",".join(map(str, p)): n for p, n in sorted(prof.items())})
    print(k, out["by_k"][k]["kruskal_certified"], len(rest), len(reps_rest), round(time.time() - t0, 1), flush=True)

v5, v4 = out["by_k"][5], out["by_k"][4]
out["validation"] = dict(k5_certified_27538=v5["kruskal_certified"] == 27538, k5_uncertified_6111=v5["uncertified"] == 6111,
                         k5_reps_3066=v5["orbit_reps_uncertified"] == 3066, k4_certified_7974=v4["kruskal_certified"] == 7974,
                         k4_all_reps_4465=v4["orbit_reps_all_subsets"] == 4465)
K6, reps6 = per_k[6]
slots = {}
for I in reps6:
    sp = spans_for([S[i] for i in I])
    slots[I] = [s for s in range(3) if sp[s] is not None]
out["by_k"][6]["restricted_slot_counts_over_reps"] = dict(sorted(Counter(len(v) for v in slots.values()).items()))
rng = random.Random(SEED)
pick = rng.sample(range(len(reps6)), NS)
sample = [dict(order=n, rep_index=j, freed=list(reps6[j]), kranks=K6[reps6[j]], restricted_slots=slots[reps6[j]])
          for n, j in enumerate(pick)]
out["sample_restricted_slot_counts"] = dict(sorted(Counter(len(x["restricted_slots"]) for x in sample).items()))
out["control"] = dict(freed=sample[0]["freed"], budget=138, note="first sampled representative, at budget 138")
out["seconds"] = round(time.time() - t0, 1)
json.dump([list(I) for I in reps6], open("m6_reps_unsettled.json", "w"))
json.dump(dict(seed=SEED, rng="random.Random(seed).sample(range(n_reps), n)", reps_file="m6_reps_unsettled.json",
               sample=sample, control=out["control"]), open("m6_sample.json", "w"), indent=1)
json.dump(out, open("m6_enumeration.json", "w"), indent=1)
print(json.dumps(dict(validation=out["validation"], k6=out["by_k"][6], sample_slots=out["sample_restricted_slot_counts"],
                      seconds=out["seconds"])))
