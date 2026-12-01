"""Symmetry group of <3,3,3> as triples of index permutations (pu,pv,pw) on 0..8, closed from generators; centraliser
of the mirror; orbits of cell-sets."""
import itertools, numpy as np, t3
I3 = list(itertools.permutations(range(3)))
def gen():
    gs = []
    for a in I3:  # relabel i: affects u (row), w (col index i in 3k+i)
        gs.append((tuple(3*a[e//3]+e%3 for e in range(9)), tuple(range(9)), tuple(3*(e//3)+a[e%3] for e in range(9))))
    for a in I3:  # relabel j: u col, v row
        gs.append((tuple(3*(e//3)+a[e%3] for e in range(9)), tuple(3*a[e//3]+e%3 for e in range(9)), tuple(range(9))))
    for a in I3:  # relabel k: v col, w row (3k+i)
        gs.append((tuple(range(9)), tuple(3*(e//3)+a[e%3] for e in range(9)), tuple(3*a[e//3]+e%3 for e in range(9))))
    return gs
def check(g):
    pu, pv, pw = g
    for i, j, k in itertools.product(range(9), repeat=3):
        if t3.TGT[pu[i], pv[j], pw[k]] != t3.TGT[i, j, k]: return False
    return True
# cyclic: (U,V,W)->(V,W,U) is a block rotation, not an index permutation triple; handle block maps separately:
# represent an element as (block permutation b in S3, pu, pv, pw): T' [x0,x1,x2] with blocks permuted.
def compose(g, h):  # apply h then g; elements = (perm of blocks as tuple, (p0,p1,p2) index perms applied to new block positions)
    gb, gp = g; hb, hp = h
    b = tuple(gb[hb[s]] for s in range(3))
    # new block s comes from old block hb[s] via hp[s]; then g moves block s to gb[s] with gp[gb[s]]... keep simple: act on cells
    return None
def act(g, cell):
    b, p = g  # cell index s of result = p[s] applied to cell[b[s]]
    return tuple(p[s][cell[b[s]]] for s in range(3))
def close(gens):
    ident = ((0,1,2), (tuple(range(9)),)*3)
    cells = list(itertools.product(range(9), repeat=3))
    key = lambda g: tuple(act(g, c) for c in cells)
    G = {key(ident): ident}; frontier = [ident]
    while frontier:
        new = []
        for g in frontier:
            for h in gens:
                # composite: apply g then h
                comp_key = tuple(act(h, act(g, c)) for c in cells)
                if comp_key not in G:
                    # reconstruct an element with the same action: derive block perm and index perms from the key
                    k = comp_key; b = []; p = []
                    for s in range(3):
                        # find which old block feeds result block s: vary that block's index
                        base = k[0]
                        for bs in range(3):
                            c2 = [0,0,0]; c2[bs] = 1
                            if k[cells.index(tuple(c2))][s] != base[s]: b.append(bs); break
                    for s in range(3):
                        ps = []
                        for e in range(9):
                            c2 = [0,0,0]; c2[b[s]] = e; ps.append(k[cells.index(tuple(c2))][s])
                        p.append(tuple(ps))
                    el = (tuple(b), tuple(p)); G[comp_key] = el; new.append(el)
        frontier = new
    return list(G.values())
gens = [((0,1,2), g) for g in gen() if check(g)]
gens.append(((1,2,0), (tuple(range(9)),)*3))          # cyclic block rotation
# transpose-type: use the mirror itself as a generator (it is a tensor symmetry)
mp = list(map(int, open("mirror_map.txt").read().split()))
eU2V=[0]*9; eV2U=[0]*9; eW=[0]*9
for pp, q in enumerate(mp):
    s, e, s2, e2 = (pp%27)//9, pp%9, (q%27)//9, q%9
    if pp//27 == 0 and q//27 == mp[0]//27:
        if s == 0: eU2V[e] = e2
        elif s == 1: eV2U[e] = e2
        else: eW[e] = e2
MIR = ((1,0,2), (tuple(eV2U), tuple(eU2V), tuple(eW)))   # result u from old v via eV2U, v from old u via eU2V, w via eW
gens.append(MIR)
G = close(gens); print("group order", len(G))
cells = list(itertools.product(range(9), repeat=3))
assert all(all(t3.TGT[act(g,c)] == t3.TGT[c] for c in cells) for g in G[:50])
C = [g for g in G if all(act(g, act(MIR, c)) == act(MIR, act(g, c)) for c in cells)]
print("centraliser of mirror (on cells):", len(C))
import pickle; pickle.dump((G, C, MIR), open("symgroup.pkl", "wb"))
A = frozenset([(6,1,3),(7,4,7),(8,7,2)]); B = frozenset([(6,7,5),(3,0,3),(2,8,2)])
orbA = {frozenset(act(g, c) for c in A) for g in C}
print("orbit of backbone A under centraliser:", len(orbA), "| contains B:", B in orbA)
