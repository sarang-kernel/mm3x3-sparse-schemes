// bfsdy12.c -- Phase 12 copy of campaign/phase8/code/bfsdy.c (14 November 2026); identical except for the HBITS guard.
// flipbfs_dy.c = flipxd core + exact-ring BFS component enumerator
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define MAXT 24
static int DEN=8, CAPN=64; static int PR[3], NPR=0;      /* primes of DEN */
typedef struct { int n; int32_t f[MAXT][3][9]; } S;
static uint64_t rs; static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); } static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int TG[729];
static long NFLIP=0,NFAIL=0,NRED=0,NPLUS=0,NACC=0,NREJ=0,NGRID=0;
static int nzv(const int32_t*v){ int c=0; for(int e=0;e<9;e++) c+=(v[e]!=0); return c; }
static int support(const S*s){ int c=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) c+=nzv(s->f[t][k]); return c; }
/* p-adic depth of entry n/DEN: for each prime p of DEN, v_p(DEN) - v_p(n) if positive */
static int depth1(int32_t n){ if(!n) return 0; int d=0; long a=labs(n); for(int q=0;q<NPR;q++){ int p=PR[q]; int vd=0; long x=DEN; while(x%p==0){ x/=p; vd++; } int vn=0; while(a%p==0 && vn<vd){ a/=p; vn++; } if(vd>vn) d+=vd-vn; } return d; }
static int depth(const S*s){ int c=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) for(int e=0;e<9;e++) c+=depth1(s->f[t][k][e]); return c; }
static int shape(const S*s){ int m=0; for(int t=0;t<s->n;t++){ int c=nzv(s->f[t][0])+nzv(s->f[t][1])+nzv(s->f[t][2]); if(c>m) m=c; } return m; }
static int violations(const S*s){ int v=0; long long D3=(long long)DEN*DEN*DEN; for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++){ long long acc=0;
  for(int t=0;t<s->n;t++) acc+=(long long)s->f[t][0][i]*s->f[t][1][j]*s->f[t][2][k]; if(acc!=D3*TG[i*81+j*9+k]) v++; } return v; }
static int ringden(long d){ for(int q=0;q<NPR;q++) while(d%PR[q]==0) d/=PR[q]; return d==1; }
/* a == mu*b with mu = pn/pd in the ring (pd's primes among DEN's)?  */
static int prop(const int32_t*a,const int32_t*b,long*pn,long*pd){ int e0=-1; for(int e=0;e<9;e++){ if((a[e]==0)!=(b[e]==0)) return 0; if(b[e]&&e0<0) e0=e; }
  if(e0<0) return 0; long n=a[e0], d=b[e0]; if(d<0){ n=-n; d=-d; }
  for(int e=0;e<9;e++){ if(!b[e]) continue; if((long)a[e]*d!=(long)b[e]*n) return 0; }
  long g=labs(n), h=d; while(h){ long t=g%h; g=h; h=t; } if(g>1){ n/=g; d/=g; }
  if(!ringden(d)) return 0; if(d>4096) return 0; *pn=n; *pd=d; return 1; }
static int axpy(int32_t*v,const int32_t*w,long ln,long ld,int32_t*out){ for(int e=0;e<9;e++){ long num=(long)v[e]*ld+ln*(long)w[e]; if(num%ld) return 0; long r=num/ld; if(r>CAPN||r<-CAPN) return 0; out[e]=(int32_t)r; } return 1; }
static int reduce(S*s){ int did=0; again:
  for(int t=0;t<s->n;t++) for(int u=t+1;u<s->n;u++){ long n1,d1,n2,d2;
    for(int k=0;k<3;k++){ int k1=(k+1)%3,k2=(k+2)%3;
      if(prop(s->f[u][k1],s->f[t][k1],&n1,&d1) && prop(s->f[u][k2],s->f[t][k2],&n2,&d2)){
        long ln=n1*n2, ld=d1*d2; int32_t nc[9]; if(!axpy(s->f[t][k],s->f[u][k],ln,ld,nc)){ NGRID++; continue; }
        memcpy(s->f[t][k],nc,sizeof nc); s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],sizeof s->f[u]); NRED++; did=1;
        if(!nzv(s->f[t][k])){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); } goto again; } } }
  return did; }
static long LN[40], LD[40]; static int NL=0;
static void init_L(void){ LN[NL]=1; LD[NL++]=1; LN[NL]=-1; LD[NL++]=1;
  for(int q=0;q<NPR;q++){ int p=PR[q]; LN[NL]=p; LD[NL++]=1; LN[NL]=-p; LD[NL++]=1; LN[NL]=1; LD[NL++]=p; LN[NL]=-1; LD[NL++]=p;
    if(p==2){ LN[NL]=4; LD[NL++]=1; LN[NL]=-4; LD[NL++]=1; LN[NL]=1; LD[NL++]=4; LN[NL]=-1; LD[NL++]=4; } } }
/* enumerated flip: pick uniformly among all proportional (t,u,k) candidates, then a random L; retry a few times on grid rejects */
static int flip(S*s,int*delta){ int n=s->n; if(n<2) return 0;
  static int ct[MAXT*MAXT*3],cu[MAXT*MAXT*3],ck[MAXT*MAXT*3]; static long cn[MAXT*MAXT*3],cd[MAXT*MAXT*3]; int m=0;
  for(int t=0;t<n;t++) for(int u=0;u<n;u++) if(t!=u) for(int k=0;k<3;k++){ long mn,md; if(prop(s->f[u][k],s->f[t][k],&mn,&md)){ ct[m]=t; cu[m]=u; ck[m]=k; cn[m]=mn; cd[m]=md; m++; } }
  if(!m){ NFAIL++; return 0; }
  for(int tries=0;tries<8;tries++){ int x=ri(m); int t=ct[x],u=cu[x],k=ck[x]; long mn=cn[x],md=cd[x];
    int k1=(k+1)%3,k2=(k+2)%3; if(rnd()&1){ int tmp=k1; k1=k2; k2=tmp; } int li=ri(NL); long ln=LN[li]*mn, ld=LD[li]*md;
    int32_t nb[9],nc[9]; if(!axpy(s->f[t][k1],s->f[u][k1],ln,ld,nb)){ NGRID++; continue; }
    if(!axpy(s->f[u][k2],s->f[t][k2],-LN[li],LD[li],nc)){ NGRID++; continue; }
    int before=nzv(s->f[t][k1])+nzv(s->f[u][k2]); memcpy(s->f[t][k1],nb,sizeof nb); memcpy(s->f[u][k2],nc,sizeof nc);
    *delta=nzv(nb)+nzv(nc)-before;
    if(!nzv(nb)){ *delta-=nzv(s->f[t][k])+nzv(s->f[t][k2]); s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); }
    else if(!nzv(nc)){ *delta-=nzv(s->f[u][k])+nzv(s->f[u][k1]); s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],sizeof s->f[u]); }
    NFLIP++; return 1; }
  NFAIL++; return 0; }
static void plus(S*s){ int n=s->n; if(n+1>=MAXT) return; int t=ri(n),u=ri(n); if(t==u) u=(u+1)%n;
  int32_t A[9],B[9],C[9]; for(int e=0;e<9;e++){ A[e]=s->f[t][0][e]-s->f[u][0][e]; B[e]=s->f[t][1][e]-s->f[u][1][e]; C[e]=s->f[t][2][e]+s->f[u][2][e];
    if(abs(A[e])>CAPN||abs(B[e])>CAPN||abs(C[e])>CAPN){ NGRID++; return; } }
  if(!nzv(A)||!nzv(B)||!nzv(C)) return;
  int32_t a1[9],b1[9],c1[9]; memcpy(a1,s->f[u][0],sizeof a1); memcpy(b1,s->f[t][1],sizeof b1); memcpy(c1,s->f[t][2],sizeof c1);
  int32_t b2[9],c2[9]; memcpy(b2,s->f[u][1],sizeof b2); memcpy(c2,s->f[u][2],sizeof c2);
  memcpy(s->f[t][0],A,sizeof A);
  memcpy(s->f[u][0],a1,sizeof a1); memcpy(s->f[u][1],B,sizeof B); memcpy(s->f[u][2],c1,sizeof c1);
  memcpy(s->f[n][0],a1,sizeof a1); memcpy(s->f[n][1],b2,sizeof b2); memcpy(s->f[n][2],C,sizeof C); s->n=n+1; NPLUS++; }
static int load(const char*fn,S*s){ FILE*f=fopen(fn,"r"); if(!f) return 0; char line[4096]; s->n=0;
  while(fgets(line,sizeof line,f)){ long num[27],den[27]; int c=0; char*p=line;
    while(*p && c<27){ while(*p==' '||*p=='\t') p++; if(!*p||*p=='\n') break; char*q; long a=strtol(p,&q,10); if(q==p) break; long b=1; if(*q=='/'){ b=strtol(q+1,&q,10); } num[c]=a; den[c]=b; c++; p=q; }
    if(c==27){ for(int e=0;e<27;e++){ long v=num[e]*DEN; if(v%den[e]){ fclose(f); return 0; } s->f[s->n][e/9][e%9]=(int32_t)(v/den[e]); } s->n++; } }
  fclose(f); return s->n>0; }
static void save(const char*fn,const S*s){ FILE*f=fopen(fn,"w"); fprintf(f,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int32_t v=s->f[t][k][e]; long g=labs(v),h=DEN; while(h){ long x=g%h; g=h; h=x; } if(!g) g=1; if(DEN/g==1) fprintf(f,"%ld ",(long)v/g); else fprintf(f,"%ld/%ld ",(long)v/g,(long)DEN/g); } fprintf(f,"\n"); } fclose(f); }
static uint64_t shash(const S*s){ uint64_t h=1469598103934665603ULL; uint64_t ph[MAXT]; int n=s->n;
  for(int t=0;t<n;t++){ uint64_t x=1469598103934665603ULL; for(int k=0;k<3;k++) for(int e=0;e<9;e++){ x^=(uint64_t)(uint32_t)(s->f[t][k][e]+1000); x*=1099511628211ULL; } ph[t]=x; }
  for(int i=1;i<n;i++){ uint64_t v=ph[i]; int j=i-1; while(j>=0 && ph[j]>v){ ph[j+1]=ph[j]; j--; } ph[j+1]=v; }
  for(int t=0;t<n;t++){ h^=ph[t]; h*=1099511628211ULL; h^=h>>29; } return h|1; }
static uint64_t TB[1<<12]; static int TBP=0; static int in_tabu(uint64_t h){ for(int q=0;q<(1<<12);q++) if(TB[q]==h) return 1; return 0; }
static void savehit(const char*out,const char*tag,int seed,S*s,time_t t0){ char fn[512]; snprintf(fn,sizeof fn,"%s/%s_r%d_s%d_seed%d.txt",out,tag,s->n,support(s),seed); save(fn,s);
  printf("[%lds] %s seed %d: rank %d support %d violations %d -> %s\n",(long)difftime(time(NULL),t0),tag,seed,s->n,support(s),violations(s),fn); fflush(stdout); }

/* ===== flipbfs_dy.c : exhaustive BFS of the EXACT Z[1/N] flip component (rank 23, flips with all L multipliers, reductions),
   support cap CAP, state limit MAXS; states hashed as raw numerator multisets (rescaled copies count separately).
   Reports whether a TARGET scheme (e.g. the 138, gate only) is reached.  Usage: flipbfs_dy start outdir CAP MAXS [target] */
static uint64_t shash_raw(const S*s){ uint64_t ph[MAXT]; int n=s->n; for(int t=0;t<n;t++){ uint64_t x=1469598103934665603ULL; for(int k=0;k<3;k++) for(int e=0;e<9;e++){ x^=(uint64_t)(uint32_t)(s->f[t][k][e]+100000); x*=1099511628211ULL; } ph[t]=x; }
  for(int i=1;i<n;i++){ uint64_t v=ph[i]; int j=i-1; while(j>=0&&ph[j]>v){ ph[j+1]=ph[j]; j--; } ph[j+1]=v; }
  uint64_t h=1469598103934665603ULL; for(int t=0;t<n;t++){ h^=ph[t]; h*=1099511628211ULL; h^=h>>29; } return h|1; }
#ifndef HBITS
#define HBITS 24  /* Phase 12 copy: the only change is that HBITS can be set with -DHBITS=... */
#endif
static uint64_t *HK; static uint32_t *HV;
static int hfind(uint64_t h,uint32_t*idx){ uint64_t m=(1ULL<<HBITS)-1, i=(h>>7)&m; while(HK[i]){ if(HK[i]==h){ *idx=HV[i]; return 1; } i=(i+1)&m; } return 0; }
static void hput(uint64_t h,uint32_t idx){ uint64_t m=(1ULL<<HBITS)-1, i=(h>>7)&m; while(HK[i]) i=(i+1)&m; HK[i]=h; HV[i]=idx; }
static int flip_det(S*s,int t,int u,int k,int k1,int k2,int li,long mn,long md){ long ln=LN[li]*mn, ld=LD[li]*md; int32_t nb[9],nc[9];
  if(!axpy(s->f[t][k1],s->f[u][k1],ln,ld,nb)) return 0; if(!axpy(s->f[u][k2],s->f[t][k2],-LN[li],LD[li],nc)) return 0;
  memcpy(s->f[t][k1],nb,sizeof nb); memcpy(s->f[u][k2],nc,sizeof nc);
  if(!nzv(nb)){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); } else if(!nzv(nc)){ s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],sizeof s->f[u]); } return 1; }
/* same scheme up to per-product rescaling?  compare normalised product multisets over Q (first nonzero of u,v -> 1) */
static uint64_t nph(const int32_t*u,const int32_t*v,const int32_t*w){ /* rational normalisation via cross-multiplication hash: use ratios u[e]/u[e0], v[e]/v[e0], w[e]*u[e0]*v[e0] */
  int e0=-1,f0=-1; for(int e=0;e<9;e++) if(u[e]){ e0=e; break; } for(int e=0;e<9;e++) if(v[e]){ f0=e; break; }
  uint64_t x=1469598103934665603ULL; long a=u[e0], b=v[f0];
  for(int e=0;e<9;e++){ long n=u[e], d=a; if(n){ long g=labs(n),h=labs(d); while(h){ long t=g%h; g=h; h=t; } n/=g; d/=g; if(d<0){ n=-n; d=-d; } } else d=1; x^=(uint64_t)(uint32_t)(n+100000); x*=1099511628211ULL; x^=(uint64_t)d; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ long n=v[e], d=b; if(n){ long g=labs(n),h=labs(d); while(h){ long t=g%h; g=h; h=t; } n/=g; d/=g; if(d<0){ n=-n; d=-d; } } else d=1; x^=(uint64_t)(uint32_t)(n+100000); x*=1099511628211ULL; x^=(uint64_t)d; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ long n=(long)w[e]*a*b, d=(long)DEN*DEN; if(n){ long g=labs(n),h=d; while(h){ long t=g%h; g=h; h=t; } n/=g; d/=g; } else d=1; x^=(uint64_t)(uint32_t)(n+100000); x*=1099511628211ULL; x^=(uint64_t)d; x*=1099511628211ULL; }
  x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; return x; }
static uint64_t nhash(const S*s){ uint64_t ph[MAXT]; int n=s->n; for(int t=0;t<n;t++) ph[t]=nph(s->f[t][0],s->f[t][1],s->f[t][2]);
  for(int i=1;i<n;i++){ uint64_t v=ph[i]; int j=i-1; while(j>=0&&ph[j]>v){ ph[j+1]=ph[j]; j--; } ph[j+1]=v; }
  uint64_t h=1469598103934665603ULL; for(int t=0;t<n;t++){ h^=ph[t]; h*=1099511628211ULL; h^=h>>29; } return h|1; }
static FILE*DUMPF=NULL; static int DUMPSUP=-1;
static void dumps(const S*s){ if(!DUMPF) return; fprintf(DUMPF,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++) fprintf(DUMPF,"%d ",s->f[t][k][e]); fprintf(DUMPF,"\n"); } fflush(DUMPF); }
int main(int argc,char**argv){ if(argc<5){ fprintf(stderr,"usage\n"); return 1; }
  for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++) TG[i*81+j*9+k]=((i%3)==(j/3) && (j%3)==(k/3) && (k%3)==(i/3));
  if(getenv("DEN")) DEN=atoi(getenv("DEN")); if(getenv("CAPN")) CAPN=atoi(getenv("CAPN"));
  { int x=DEN; for(int p=2;p<=x;p++) if(x%p==0){ PR[NPR++]=p; while(x%p==0) x/=p; } } init_L();
  S start; if(!load(argv[1],&start)||violations(&start)){ fprintf(stderr,"bad start\n"); return 1; }
  const char*out=argv[2]; int CAP=atoi(argv[3]); long MAXS=atol(argv[4]); int target=start.n; uint64_t th=0; if(argc>5){ S tg; if(load(argv[5],&tg)) th=nhash(&tg); }
  if(getenv("DUMP")){ DUMPSUP=atoi(getenv("DUMP")); char dfn[600]; snprintf(dfn,sizeof dfn,"%s/dump.txt",out); DUMPF=fopen(dfn,"w"); }
  HK=calloc(1ULL<<HBITS,8); HV=calloc(1ULL<<HBITS,4); S*Q=malloc(sizeof(S)*MAXS); if(!Q){ fprintf(stderr,"alloc\n"); return 1; }
  long head=0,tail=0,edges=0,rankhits=0,overcap=0,grid=0; int hist[700]={0}; int minsup=999, hitT=0; S minS=start; time_t t0=time(NULL);
  Q[tail]=start; hput(nhash(&start),(uint32_t)tail); tail++; hist[support(&start)]++; if(support(&start)<=DUMPSUP) dumps(&start);
  while(head<tail){ S s=Q[head]; int n=s.n;
    for(int t=0;t<n;t++) for(int u=0;u<n;u++) if(t!=u) for(int k=0;k<3;k++){ long mn,md; if(!prop(s.f[u][k],s.f[t][k],&mn,&md)) continue;
      for(int sw=0;sw<2;sw++) for(int li=0;li<NL;li++){ int k1=(k+1)%3,k2=(k+2)%3; if(sw){ int tmp=k1;k1=k2;k2=tmp; } S c=s; if(!flip_det(&c,t,u,k,k1,k2,li,mn,md)){ grid++; continue; } reduce(&c);
        if(c.n<target){ rankhits++; if(rankhits<=3){ char hf[512]; snprintf(hf,sizeof hf,"%s/RANK%d_%ld.txt",out,c.n,rankhits); save(hf,&c); printf("!!! RANK %d violations %d -> %s\n",c.n,violations(&c),hf); fflush(stdout);} continue; }
        int sup=support(&c); if(sup>CAP){ overcap++; continue; }
        uint64_t h=nhash(&c); uint32_t idx; if(hfind(h,&idx)){ if((long)idx>head) edges++; continue; }
        if(tail>=MAXS) continue; hput(h,(uint32_t)tail); Q[tail]=c; tail++; edges++; hist[sup]++; if(sup<=DUMPSUP) dumps(&c); if(th && h==th){ hitT=1; printf("TARGET reached at state %ld (support %d)\n",tail-1,sup); fflush(stdout); }
        if(sup<minsup){ minsup=sup; minS=c; } } }
    head++; if((head&4095)==0){ printf("  [%lds] visited %ld frontier %ld edges %ld minsup %d\n",(long)difftime(time(NULL),t0),head,tail-head,edges,minsup); fflush(stdout); } }
  printf("DEN %d cap %d: component %s size %ld edges %ld over-cap %ld grid-rejects %ld rank-drops %ld min support %d target-reached %d time %lds\n",DEN,CAP,tail<MAXS?"CLOSED":"TRUNCATED",tail,edges,overcap,grid,rankhits,minsup,hitT,(long)difftime(time(NULL),t0));
  printf("support histogram:"); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n");
  char fn[512]; snprintf(fn,sizeof fn,"%s/minsup_cap%d_s%d.txt",out,CAP,minsup); save(fn,&minS); return 0; }
