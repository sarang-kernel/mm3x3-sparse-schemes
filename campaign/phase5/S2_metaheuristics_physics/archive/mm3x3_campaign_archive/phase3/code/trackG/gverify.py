"""Independent verifier (no shared code with the encoder): builds the 3x3 matmul tensor by enumerating
T = sum_{x,y,z} A[x,y] B[y,z] C[x,z] with u idx 3x+y, v idx 3y+z, w idx 3z+x, and checks all 729 identities
of a scheme mod p (p=None: exactly over the integers).  Returns (ok, n_bad, support)."""
import sys, itertools

def tensor():
    T = {}
    for x in range(3):
        for y in range(3):
            for z in range(3):
                T[(3 * x + y, 3 * y + z, 3 * z + x)] = 1
    return T

def load(path):
    lines = [l for l in open(path).read().split("\n") if l.strip()]
    n = int(lines[0]); rows = [list(map(int, l.split())) for l in lines[1:1 + n]]
    assert len(rows) == n and all(len(r) == 27 for r in rows), "bad scheme file"
    return rows

def check(rows, p=None):
    T = tensor(); bad = 0
    for i, j, k in itertools.product(range(9), repeat=3):
        s = sum(r[i] * r[9 + j] * r[18 + k] for r in rows)
        want = T.get((i, j, k), 0)
        if p: ok = (s - want) % p == 0
        else: ok = s == want
        bad += (not ok)
    sup = sum(1 for r in rows for v in r if (v % p if p else v) != 0)
    return bad == 0, bad, sup

if __name__ == "__main__":
    path = sys.argv[1]; p = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "Q" else None
    rows = load(path); ok, bad, sup = check(rows, p)
    print({"file": path, "p": p or "Q", "rank": len(rows), "valid": ok, "bad_identities": bad, "support": sup})
