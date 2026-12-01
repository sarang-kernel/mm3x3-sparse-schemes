import numpy as np, findsym as F
def term_map(role, p, q, r):
    """27x27 GF(2) matrix M with vec(g(term)) = M @ vec(term)"""
    M = np.zeros((27, 27), dtype=int)
    for b in range(27):
        e = [0]*27; e[b] = 1
        t = (tuple(e[0:9]), tuple(e[9:18]), tuple(e[18:27]))
        img = F.act([t], role, p, q, r)[0]
        M[:, b] = np.array(img[0] + img[1] + img[2])
    return M
if __name__ == "__main__":
    import sys
    M = term_map(5, 32, 0, 32)
    print("M^2 == I:", ((M @ M) % 2 == np.eye(27, dtype=int)).all())
    S = F.load("ours139.txt")
    vec = lambda t: np.array(t[0] + t[1] + t[2])
    imgs = [tuple((M @ vec(t)) % 2) for t in S]
    Sset = {tuple(vec(t)) for t in S}
    print("scheme closed under M:", all(i in Sset for i in imgs))
    fixed = [t for t, i in zip(S, imgs) if tuple(vec(t)) == i]
    print("fixed terms:", len(fixed), " pairs:", (23 - len(fixed)) // 2)
    sup = lambda t: sum(t[0]) + sum(t[1]) + sum(t[2])
    print("support: fixed", sum(sup(t) for t in fixed), " paired", 139 - sum(sup(t) for t in fixed))
    print("permutation-type map (support-preserving)?", all(M[:, b].sum() == 1 for b in range(27)))
