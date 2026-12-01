import json, itertools, random
d = json.load(open("mm3x3-submission/solution.json"))
from fractions import Fraction
fr = lambda x: Fraction(x[0], x[1]) if isinstance(x, list) else Fraction(x)
for k in "uvw": d[k] = [[fr(x) for x in r] for r in d[k]]
U, V, W = d["u"], d["v"], d["w"]; n = len(U)
def brent_fail(U, V, W, wmap):
    bad = 0
    for i, j, k in itertools.product(range(9), repeat=3):
        s = sum(U[t][i]*V[t][j]*W[t][k] for t in range(len(U)))
        ar, ac = divmod(i, 3); br, bc = divmod(j, 3); r, c = wmap(k)
        bad += s != int(ac == br and r == ar and c == bc)
    return bad
colmaj = lambda k: (k % 3, k // 3); rowmaj = lambda k: (k // 3, k % 3)
print("column-major (hill convention) failures:", brent_fail(U, V, W, colmaj))
print("row-major (wrong convention) failures:  ", brent_fail(U, V, W, rowmaj), "(should be >0)")
random.seed(5); caught = 0
for _ in range(200):
    M = random.choice(["u", "v", "w"]); t = random.randrange(n); i = random.randrange(9)
    X = {k: [r[:] for r in d[k]] for k in "uvw"}
    X[M][t][i] += random.choice([-1, 1, Fraction(1, 2)])
    caught += brent_fail(X["u"], X["v"], X["w"], colmaj) > 0
print(f"single-coefficient corruptions detected: {caught}/200")
# drop each product in turn -> must fail (confirms no redundant product, i.e. rank 23 is used fully)
print("schemes still valid after deleting one product:",
      sum(brent_fail(U[:t]+U[t+1:], V[:t]+V[t+1:], W[:t]+W[t+1:], colmaj) == 0 for t in range(n)))
