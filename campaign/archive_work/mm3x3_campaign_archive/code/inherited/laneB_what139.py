import numpy as np, itertools, t3, audit as Au
ref=Au.load("ours138_mod3.txt"); refc=Au.canon(ref)
pi=list(map(int,open("pi.txt").read().split())); mp=list(map(int,open("mirror_map.txt").read().split()))
def slot_norm(X,t): return Au.normprod(X[t,0].copy(),X[t,1].copy(),X[t,2].copy())
def mirror_scheme(X):
    Y=np.zeros_like(X); flat=X.reshape(23,27)
    out=np.zeros_like(flat)
    for p in range(621): out[mp[p]//27, mp[p]%27]=flat[p//27, p%27]
    return out.reshape(23,3,9)
a=Au.load("A/w4_p3_cap139_m23_seed300026_nz139.txt"); b=Au.load("A/w4_p3_cap139_m23_seed300030_nz139.txt")
refset={slot_norm(ref,t):t for t in range(23)}
for name,X in (("139a",a),("139b",b)):
    new=[t for t in range(23) if slot_norm(X,t) not in refset]
    kept={refset[slot_norm(X,t)] for t in range(23) if slot_norm(X,t) in refset}
    gone=sorted(set(range(23))-kept)
    print(f"{name}: 138 slots replaced = {gone} (mirror partners {[pi[t] for t in gone]}); new products:")
    for t in new: print("   u",X[t,0],"v",X[t,1],"w",X[t,2], "shape",[int(np.count_nonzero(X[t,s])) for s in range(3)])
    for t in gone: print("   old slot",t,"u",ref[t,0],"v",ref[t,1],"w",ref[t,2])
    print(f"   {name} mirror-symmetric itself: {Au.canon(mirror_scheme(X))==Au.canon(X)}")
print("mirror(139a) == 139b literally:", Au.canon(mirror_scheme(a))==Au.canon(b))
print("139b in symmetry orbit of 139a:", Au.canon(b) in Au.orbit(a))
print("mirror(138)==138:", Au.canon(mirror_scheme(ref))==refc)
