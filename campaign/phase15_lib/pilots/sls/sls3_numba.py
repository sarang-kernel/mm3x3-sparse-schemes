"""sls3_numba.py -- planning pilot (not scored, 21 November 2026): focused stochastic local search on the Brent equations of
<3,3,3> modulo 3, plain (sls) and with cell weights (slsw); a port of sls3.c, which could not be compiled on the desktop.
Run: python -c "import sls3_numba as S; print(S.sls(23, 400, 2_000_000, 1, 0.2, 200000, 6))"
"""
import numba as nb
import numpy as np


@nb.njit
def xs(st):
    x = st[0]; x ^= (x << np.uint64(13)); x ^= (x >> np.uint64(7)); x ^= (x << np.uint64(17)); st[0] = x
    return x


@nb.njit
def rndi(st, n):
    return np.int64(xs(st) % np.uint64(n))


@nb.njit
def recompute(F, E, R):
    acc = np.zeros((9, 9, 9), np.int64)
    for r in range(R):
        for a in range(9):
            if F[r, 0, a] == 0: continue
            for b in range(9):
                if F[r, 1, b] == 0: continue
                for c in range(9):
                    if F[r, 2, c] != 0: acc[a, b, c] += F[r, 0, a] * F[r, 1, b] * F[r, 2, c]
    cost = 0
    for a in range(9):
        for b in range(9):
            for c in range(9):
                t = 0
                x = a // 3; y = a % 3
                if b // 3 == y and c // 3 == b % 3 and c % 3 == x: t = 1
                e = ((t - acc[a, b, c]) % 3 + 3) % 3; E[a, b, c] = e
                if e: cost += 1
    supp = 0
    for r in range(R):
        for f in range(3):
            for i in range(9):
                if F[r, f, i]: supp += 1
    return cost, supp


@nb.njit
def delta(F, E, r, f, i, nv, apply):
    d = ((nv - F[r, f, i]) % 3 + 3) % 3
    if d == 0: return 0
    g = (f + 1) % 3; h = (f + 2) % 3; dc = 0
    for j in range(9):
        x = F[r, g, j]
        if x == 0: continue
        for k in range(9):
            y = F[r, h, k]
            if y == 0: continue
            if f == 0:
                a = i; b = j; c = k
            elif f == 1:
                b = i; c = j; a = k
            else:
                c = i; a = j; b = k
            eo = E[a, b, c]; en = ((eo - d * x * y) % 3 + 3) % 3
            dc += (en != 0) - (eo != 0)
            if apply: E[a, b, c] = en
    return dc

@nb.njit
def wdelta(F,E,W,r,f,i,nv,apply):
    d=((nv-F[r,f,i])%3+3)%3
    if d==0: return 0
    g=(f+1)%3; h=(f+2)%3; dc=0
    for j in range(9):
        x=F[r,g,j]
        if x==0: continue
        for k in range(9):
            y=F[r,h,k]
            if y==0: continue
            if f==0:
                a=i;b=j;c=k
            elif f==1:
                b=i;c=j;a=k
            else:
                c=i;a=j;b=k
            eo=E[a,b,c]; en=((eo-d*x*y)%3+3)%3
            dc+=W[a,b,c]*((en!=0)-(eo!=0))
            if apply: E[a,b,c]=en
    return dc

@nb.njit
def slsw(R,S,nsteps,seed,noise,spp,winc,decay_every):
    st=np.array([np.uint64(0x9E3779B97F4A7C15)^np.uint64(seed)],np.uint64)
    for _ in range(20): xs(st)
    F=np.zeros((R,3,9),np.int64); E=np.zeros((9,9,9),np.int64); W=np.ones((9,9,9),np.int64)
    cost,supp=random_start(F,E,R,S,spp,st); gbest=cost
    cr=np.zeros(R*6,np.int64); cf=np.zeros(R*6,np.int64); ci=np.zeros(R*6,np.int64); cv=np.zeros(R*6,np.int64); cd=np.zeros(R*6,np.int64)
    sols=0; sol_supp=np.zeros(1000,np.int64); nthr=np.int64(noise*1e9); bumps=0
    for step in range(nsteps):
        if cost==0:
            if sols<1000: sol_supp[sols]=supp
            sols+=1
            cost,supp=random_start(F,E,R,S,spp,st); W[:]=1; continue
        a=np.int64(0); b=np.int64(0); c=np.int64(0)
        while True:
            a=rndi(st,9); b=rndi(st,9); c=rndi(st,9)
            if E[a,b,c]!=0: break
        n=0
        for r in range(R):
            for f in range(3):
                i=a if f==0 else (b if f==1 else c)
                old=F[r,f,i]
                for nv in range(3):
                    if nv==old: continue
                    ns=supp+(nv!=0)-(old!=0)
                    if ns>S: continue
                    cr[n]=r; cf[n]=f; ci[n]=i; cv[n]=nv; cd[n]=wdelta(F,E,W,r,f,i,nv,False); n+=1
        if n==0:
            cost,supp=random_start(F,E,R,S,spp,st); W[:]=1; continue
        m=1<<40; cnt=0; pick=np.int64(0)
        for q in range(n):
            if cd[q]<m:
                m=cd[q]; cnt=1; pick=np.int64(q)
            elif cd[q]==m:
                cnt+=1
                if rndi(st,cnt)==0: pick=np.int64(q)
        if m>=0:
            # local minimum w.r.t. the focused cell: bump weights of violated cells, then random-walk with prob noise
            bumps+=1
            for aa in range(9):
                for bb in range(9):
                    for cc in range(9):
                        if E[aa,bb,cc]!=0: W[aa,bb,cc]+=winc
            if bumps%decay_every==0:
                for aa in range(9):
                    for bb in range(9):
                        for cc in range(9):
                            if W[aa,bb,cc]>1: W[aa,bb,cc]-=1
            if rndi(st,1000000000)<nthr: pick=rndi(st,n)
            else: continue
        r=cr[pick]; f=cf[pick]; i=ci[pick]; nv=cv[pick]
        wdelta(F,E,W,r,f,i,nv,True)
        supp+=(nv!=0)-(F[r,f,i]!=0); F[r,f,i]=nv
        cost=0
        for aa in range(9):
            for bb in range(9):
                for cc in range(9):
                    if E[aa,bb,cc]!=0: cost+=1
        if cost<gbest: gbest=cost
    return sols, sol_supp[:min(sols,1000)], gbest, bumps


@nb.njit
def random_start(F, E, R, S, spp, st):
    F[:] = 0
    per = max(1, spp // 3)
    for r in range(R):
        for f in range(3):
            for k in range(per): F[r, f, rndi(st, 9)] = 1 + rndi(st, 2)
    cost, supp = recompute(F, E, R)
    while supp > S:
        r = rndi(st, R); f = rndi(st, 3); i = rndi(st, 9)
        if F[r, f, i] != 0:
            F[r, f, i] = 0; supp -= 1
    return recompute(F, E, R)

@nb.njit
def sls(R,S,nsteps,seed,noise,maxf,spp):
    st=np.array([np.uint64(0x9E3779B97F4A7C15)^np.uint64(seed)],np.uint64)
    for _ in range(20): xs(st)
    F=np.zeros((R,3,9),np.int64); E=np.zeros((9,9,9),np.int64)
    cost,supp=random_start(F,E,R,S,spp,st); best=cost; since=0; gbest=999
    cr=np.zeros(R*6,np.int64); cf=np.zeros(R*6,np.int64); ci=np.zeros(R*6,np.int64); cv=np.zeros(R*6,np.int64); cd=np.zeros(R*6,np.int64)
    hist=np.zeros(730,np.int64); sols=0; sol_supp=np.zeros(1000,np.int64); restarts=0
    nthr=np.int64(noise*1e9)
    for step in range(nsteps):
        if cost==0:
            if sols<1000: sol_supp[sols]=supp
            sols+=1
            cost,supp=random_start(F,E,R,S,spp,st); best=cost; since=0; restarts+=1; continue
        a=np.int64(0); b=np.int64(0); c=np.int64(0)
        while True:
            a=rndi(st,9); b=rndi(st,9); c=rndi(st,9)
            if E[a,b,c]!=0: break
        n=0
        for r in range(R):
            for f in range(3):
                i=a if f==0 else (b if f==1 else c)
                old=F[r,f,i]
                for nv in range(3):
                    if nv==old: continue
                    ns=supp+(nv!=0)-(old!=0)
                    if ns>S: continue
                    cr[n]=r; cf[n]=f; ci[n]=i; cv[n]=nv; cd[n]=delta(F,E,r,f,i,nv,False); n+=1
        if n==0:
            cost,supp=random_start(F,E,R,S,spp,st); best=cost; since=0; restarts+=1; continue
        if rndi(st,1000000000)<nthr: pick=rndi(st,n)
        else:
            m=1<<30; cnt=0; pick=np.int64(0)
            for q in range(n):
                if cd[q]<m:
                    m=cd[q]; cnt=1; pick=np.int64(q)
                elif cd[q]==m:
                    cnt+=1
                    if rndi(st,cnt)==0: pick=np.int64(q)
        r=cr[pick]; f=cf[pick]; i=ci[pick]; nv=cv[pick]
        dc=delta(F,E,r,f,i,nv,True)
        supp+=(nv!=0)-(F[r,f,i]!=0); F[r,f,i]=nv; cost+=dc
        if cost<best:
            best=cost; since=0
            if best<gbest: gbest=best
        else:
            since+=1
            if since>maxf:
                hist[best]+=1; cost,supp=random_start(F,E,R,S,spp,st); best=cost; since=0; restarts+=1
    return sols, sol_supp[:min(sols,1000)], gbest, hist, restarts
