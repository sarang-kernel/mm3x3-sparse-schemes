"""verify_scheme.py scheme.txt [p] -- independent check of all 729 Brent identities, exactly over Q (entries may be a/b) or mod p.
Scheme file: first line = number of products r, then r lines of 27 entries (u[9] v[9] w[9]; u index 3*row+col of A, v of B, w index 3*col+row of C)."""
import sys
from fractions import Fraction
L = open(sys.argv[1]).read().split('\n'); r = int(L[0]); p = int(sys.argv[2]) if len(sys.argv) > 2 else None
rows = [[Fraction(x) for x in L[1 + i].split()] for i in range(r)]
bad = 0
for i in range(9):
    for j in range(9):
        for k in range(9):
            s = sum(q[i] * q[9 + j] * q[18 + k] for q in rows); t = int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)
            if p is None:
                if s != t: bad += 1
            else:
                assert all(q.denominator % p for q in (s,)), 'denominator divisible by p'
                if (s.numerator * pow(s.denominator, -1, p) - t) % p: bad += 1
print('rank', r, 'support', sum(1 for q in rows for x in q if x), 'violations', bad, '(exact over Q)' if p is None else f'(mod {p})')
