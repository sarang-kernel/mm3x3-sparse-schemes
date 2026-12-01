# J9 — equivalence classes of the 17,376 HKS schemes under GL3(F3)^3 ⋊ S3
`common/gl3equiv.py` (sig2 pencil-rank invariant: 17,366 distinct values on the collection; exhaustive linearised basis-change search for the
collisions, ≈ 40–200 s per pair/role) and `common/classify139b.py` (the driver used for the 15 support-139 states).  Running it over the whole
collection groups the 10 sig2 collisions into true classes and gives, for every class, whether it matches a known 139 class; cheap (≈ 10 core-h).
Extend with the HKS `.exp` parser in the archive (phase1 census.py) to load all 17,376 schemes.
