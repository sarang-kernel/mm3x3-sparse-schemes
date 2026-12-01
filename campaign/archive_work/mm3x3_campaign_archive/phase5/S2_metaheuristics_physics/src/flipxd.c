// flipxd.c -- EXACT flip-graph search over Z[1/N] (N = DEN env, default 8: dyadic; 24: Z[1/6]; 27: Z[1/3]; 25: Z[1/5]) for
// sparse rank-23 3x3 matmul schemes.  Phase 5 slice S2 variants of flipdy.c (lead's M5).  Every state is an exact scheme over Q;
// coefficients are n/DEN with |n| <= CAPN.  Flip / reduce / plus as in flipdy.c; flip candidates are ENUMERATED (all proportional
// pairs) instead of 40 random tries.  EMODE env: SUP (support energy) | DEN (support + LAM * total p-adic pole depth) |
// TABU (support, last 4096 accepted state hashes forbidden) | PARETO (archive of nondominated (support, depth, shape) states).
// Usage: flipxd start.txt outdir s0 s1 target stepsA stepsB T0 T1 pplus L save_thresh   (start rows: 27 ints or fractions p/q)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define MAXT 40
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
/* Pareto archive */
#define NARCH 96
static S AR[NARCH]; static int AO[NARCH][3]; static int NAR=0;
static int dom(const int*a,const int*b){ return a[0]<=b[0]&&a[1]<=b[1]&&a[2]<=b[2]&&(a[0]<b[0]||a[1]<b[1]||a[2]<b[2]); }
static int arch_insert(const S*s){ int o[3]={support(s),depth(s),shape(s)};
  for(int i=0;i<NAR;i++){ if(dom(AO[i],o)||(AO[i][0]==o[0]&&AO[i][1]==o[1]&&AO[i][2]==o[2])) return 0; }
  int w=0; for(int i=0;i<NAR;i++){ if(!dom(o,AO[i])){ if(w!=i){ AR[w]=AR[i]; memcpy(AO[w],AO[i],sizeof AO[w]); } w++; } } NAR=w;
  if(NAR<NARCH){ AR[NAR]=*s; memcpy(AO[NAR],o,sizeof o); NAR++; return 1; }
  int r=ri(NAR); AR[r]=*s; memcpy(AO[r],o,sizeof o); return 1; }
int main(int argc,char**argv){ if(argc<13){ fprintf(stderr,"usage: flipxd start outdir s0 s1 target stepsA stepsB T0 T1 pplus L save_thresh\n"); return 1; }
  for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++) TG[i*81+j*9+k]=((i%3)==(j/3) && (j%3)==(k/3) && (k%3)==(i/3));
  if(getenv("DEN")) DEN=atoi(getenv("DEN")); if(getenv("CAPN")) CAPN=atoi(getenv("CAPN"));
  { int x=DEN; for(int p=2;p<=x;p++) if(x%p==0){ PR[NPR++]=p; while(x%p==0) x/=p; } } init_L();
  const char*em=getenv("EMODE"); if(!em) em="SUP"; int EM = !strcmp(em,"DEN")?1 : !strcmp(em,"TABU")?2 : !strcmp(em,"PARETO")?3 : !strcmp(em,"BH")?4 : 0;
  int CAP=getenv("CAP")?atoi(getenv("CAP")):152; long KHOT=getenv("KHOT")?atol(getenv("KHOT")):400, KCOLD=getenv("KCOLD")?atol(getenv("KCOLD")):4000;
  double LAM=getenv("LAM")?atof(getenv("LAM")):0.5; long WALL=getenv("WALL")?atol(getenv("WALL")):0; time_t T00=time(NULL);
  S start; if(!load(argv[1],&start)){ fprintf(stderr,"bad start (not in Z[1/%d]?)\n",DEN); return 1; } if(violations(&start)){ fprintf(stderr,"start invalid (%d)\n",violations(&start)); return 1; }
  const char*out=argv[2]; int s0=atoi(argv[3]),s1=atoi(argv[4]),target=atoi(argv[5]); long stepsA=atol(argv[6]),stepsB=atol(argv[7]); double T0=atof(argv[8]),T1=atof(argv[9]),pplus=atof(argv[10]); int L=atoi(argv[11]),thresh=atoi(argv[12]);
  printf("DEN %d primes %d EMODE %s LAM %.2f start support %d depth %d shape %d\n",DEN,NPR,em,LAM,support(&start),depth(&start),shape(&start)); fflush(stdout);
  time_t t0=time(NULL); int hist[700]={0};
  for(int seed=s0;seed<=s1;seed++){ if(WALL && difftime(time(NULL),T00)>WALL){ printf("wall reached before seed %d\n",seed); break; }
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+11); for(int w=0;w<10;w++) rnd(); S s=start; long it=0;
    while(s.n>target && it<stepsA){ int d; if(!flip(&s,&d) && s.n<target+8) plus(&s); reduce(&s); it++; }
    if(s.n<target) savehit(out,"RANK",seed,&s,t0);
    if(s.n!=target){ printf("seed %d: phase A ended at rank %d\n",seed,s.n); fflush(stdout); continue; }
    int sup=support(&s),best=sup; S bestS=s,saved; int away=0; double E = EM==1 ? sup+LAM*depth(&s) : sup;
    if(EM==3){ NAR=0; arch_insert(&s); }
    for(long b=0;b<stepsB;b++){ double T=T0*pow(T1/T0,(double)b/stepsB);
      if(WALL && (b&4095)==0 && difftime(time(NULL),T00)>WALL+120) break;
      if(EM==4){ S home=s; int homesup=sup;
        for(long h=0;h<KHOT;h++){ S pv=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=pv; continue; } int ns=r?support(&s):sup+d; if(ns<=CAP) sup=ns; else s=pv; }
        for(long h=0;h<KCOLD;h++){ S pv=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=pv; continue; } int ns=r?support(&s):sup+d; if(ns<=sup) sup=ns; else s=pv; }
        if(sup<best){ best=sup; bestS=s; } if(sup>homesup+(int)T && ru()<0.5){ s=home; sup=homesup; } b+=KHOT+KCOLD; continue; }
      if(EM==3){ /* Pareto archive search: mutate a random archive member */
        S c=AR[ri(NAR)]; int d; if(!flip(&c,&d)) continue; reduce(&c); if(c.n<target){ savehit(out,"RANK",seed,&c,t0); continue; } if(c.n>target) continue;
        int sc=support(&c); if(sc<best){ best=sc; bestS=c; } arch_insert(&c); continue; }
      if(away){ int d; flip(&s,&d); reduce(&s); away++; if(s.n<=target){ away=0; sup=support(&s); E = EM==1 ? sup+LAM*depth(&s) : sup; if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=saved; sup=support(&s);} } else if(away>L){ s=saved; sup=support(&s); E = EM==1 ? sup+LAM*depth(&s) : sup; away=0; } continue; }
      if(pplus>0 && ru()<pplus){ saved=s; plus(&s); reduce(&s); if(s.n>target){ away=1; continue; } sup=support(&s); E = EM==1 ? sup+LAM*depth(&s) : sup; continue; }
      S prev=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s);
      if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=prev; continue; }
      int ns=r?support(&s):sup+d; int acc;
      if(EM==1){ double nE=ns+LAM*depth(&s); acc=(nE<=E||ru()<exp(-(nE-E)/T)); if(acc) E=nE; }
      else if(EM==2){ uint64_t hh=shash(&s); acc = !in_tabu(hh) && (ns<=sup||ru()<exp(-(ns-sup)/T)); if(acc){ TB[TBP]=hh; TBP=(TBP+1)&4095; } }
      else acc=(ns<=sup||ru()<exp(-(ns-sup)/T));
      if(acc){ NACC++; sup=ns; if(sup<best){ best=sup; bestS=s; } } else { NREJ++; s=prev; } }
    if(getenv("SAVEFINAL")){ char fn[512]; snprintf(fn,sizeof fn,"%s/final_seed%d_s%d.txt",out,seed,support(&s)); save(fn,&s); }
    int v=violations(&bestS); if(v){ printf("BUG seed %d: best state has %d violations\n",seed,v); return 2; }
    if(best<700) hist[best]++;
    if(best<=thresh){ char fn[512]; snprintf(fn,sizeof fn,"%s/xd_%s_r%d_s%d_seed%d.txt",out,em,bestS.n,best,seed); save(fn,&bestS); printf("[%lds] seed %d: rank %d best support %d (valid over Q) depth %d -> %s\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,depth(&bestS),fn); }
    else printf("[%lds] seed %d: rank %d best support %d depth %d | flips %ld fail %ld grid-rejects %ld reduce %ld plus %ld archive %d\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,depth(&bestS),NFLIP,NFAIL,NGRID,NRED,NPLUS,NAR);
    fflush(stdout); NFLIP=NFAIL=NGRID=NRED=NPLUS=0; }
  printf("done; histogram:"); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n"); return 0; }
