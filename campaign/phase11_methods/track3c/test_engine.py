
import sys, os, random, time, json
sys.path.insert(0, r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\phase11_methods\track3c")
import flipcore as fc
from fractions import Fraction as Fr
res = {}
for name, cfg in [("Z2", dict(ring="Z", cmax=2, tset=[1,-1])), ("Z4t2", dict(ring="Z", cmax=4, tset=[1,-1,2,-2])),
                  ("Q", dict(ring="Q", cmax=4, tset=[[1,1],[1,-1],[1,2],[1,-2],[2,1],[2,-1]])),
                  ("F3", dict(ring="F", p=3)), ("F5", dict(ring="F", p=5)),
                  ("Zplus", dict(ring="Z", cmax=3, tset=[1,-1], pplus=0.05, plus_k=80, plus_w=12)),
                  ("Qplus", dict(ring="Q", cmax=4, tset=[[1,1],[1,-1],[1,2],[1,-2],[2,1],[2,-1]], pplus=0.05, plus_k=80)),
                  ("F3plus", dict(ring="F", p=3, pplus=0.05, plus_k=80))]:
    fc.configure(dict(ring="Z", cmax=2, tset=[1,-1], p=3, pplus=0.0))
    fc.configure(cfg)
    for k in fc.STATS: fc.STATS[k] = 0
    rng = random.Random(1)
    st = fc.State(fc.load_start("smirnov139"))
    s0 = st.supp
    t0 = time.time(); n = 0; mn = st.supp; ok = True; nred = 0
    rec = fc.Recorder("t")
    while n < 3000:
        mv = st.random_move(rng)
        if mv is None: break
        ev = st.eval(mv)
        if ev is None: continue
        if st.supp + ev[0] > s0 + 10: continue
        st.apply(mv, ev); rec.see(st); n += 1
        mn = min(mn, st.supp)
        assert st.supp == sum(fc.nnz(tuple(f)) for p in st.P for f in p)
    dt = time.time() - t0
    ex = st.explicit()
    v = fc.valid_int(ex, mod=(fc.PP if fc.RING=="F" else None))
    # undo test
    st2 = st.copy(); c0 = st2.canon(); recs=[]
    for _ in range(50):
        mv = st2.random_move(rng); ev = st2.eval(mv)
        if ev is None: continue
        recs.append(st2.apply(mv, ev))
    for r in reversed(recs): st2.undo(r)
    und = st2.canon() == c0
    red_valid = all(fc.valid_int(r, mod=(fc.PP if fc.RING=="F" else None)) for r in rec.reduced.values())
    res[name] = dict(start=s0, end=st.supp, min=mn, valid=v, undo_ok=und, steps_per_s=round(n/dt), nred=len(rec.reduced), red_valid=red_valid, stats=dict(fc.STATS), maxent=max(abs(e) for p in st.P for f in p for e in f) if fc.RING!="F" else None,
                    lam=sorted(set(str(x) for x in getattr(st, "L", [])))[:8])
    if fc.RING == "F":
        q = fc.lift_sym(fc.State(fc.load_start("smirnov139")).explicit())
        res[name]["lift_start_valid"] = fc.valid_int(q)
print(json.dumps(res, indent=0))
