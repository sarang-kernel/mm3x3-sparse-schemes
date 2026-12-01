
// flipdy.c -- EXACT flip-graph search over Z[1/2] (dyadic rationals) for sparse rank-23 3x3 matmul schemes.  Phase 5, M5.
// Coefficients are n/8 with integer n, |n| <= CAPN (default 64, i.e. |value| <= 8).  Every state is an exact scheme over Q:
// the 729 Brent identities are maintained by construction (flip / reduce / plus are identities over any ring) and checked
// exactly at save time.  Flip: a(x)b(x)c + a'(x)b'(x)c' with a' = mu a (mu dyadic) -> a(x)(b + L mu b')(x)c + a'(x)b'(x)(c' - L c)
// with L in {+-1,+-2,+-1/2,+-4,+-1/4}; a move is rejected if any entry leaves the dyadic grid (denominator 8) or exceeds CAPN.
// Reduction: two products with two factors proportional merge (rank-1).  Plus: Arai-type transition to rank+1, must return within L steps.
// Usage: flipdy start.txt outdir s0 s1 target stepsA stepsB T0 T1 pplus L save_thresh   (start: header + rows of 27 ints or fractions p/q)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define MAXT 40
#define DEN 8
static int CAPN=64;
typedef struct { int n; int32_t f[MAXT][3][9]; } S;   /* numerators over common denominator DEN */
static uint64_t rs; static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); } static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int TG[729];
static long NFLIP=0,NFAIL=0,NRED=0,NPLUS=0,NACC=0,NREJ=0,NGRID=0;
static int nzv(const int32_t*v){ int c=0; for(int e=0;e<9;e++) c+=(v[e]!=0); return c; }
static int support(const S*s){ int c=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) c+=nzv(s->f[t][k]); return c; }
/* exact validity: sum over products of (a_i/8)(b_j/8)(c_k/8) == T  <=>  sum a_i b_j c_k == 512 T */
static int violations(const S*s){ int v=0; for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++){ long long acc=0;
  for(int t=0;t<s->n;t++) acc+=(long long)s->f[t][0][i]*s->f[t][1][j]*s->f[t][2][k]; if(acc!=512LL*TG[i*81+j*9+k]) v++; } return v; }
/* proportionality over Q: a == mu*b with mu = p/q dyadic?  We return mu as a rational (pn/pd) with pd | 64 or 0 if not proportional */
static int prop(const int32_t*a,const int32_t*b,long*pn,long*pd){ int e0=-1; for(int e=0;e<9;e++){ if((a[e]==0)!=(b[e]==0)) return 0; if(b[e]&&e0<0) e0=e; }
  if(e0<0) return 0; long n=a[e0], d=b[e0]; if(d<0){ n=-n; d=-d; }  /* mu = n/d */
  for(int e=0;e<9;e++){ if(!b[e]) continue; if((long)a[e]*d!=(long)b[e]*n) return 0; }
  /* reduce */ long g=labs(n), h=d; while(h){ long t=g%h; g=h; h=t; } if(g>1){ n/=g; d/=g; }
  if(d&(d-1)) return 0; if(d>64) return 0; *pn=n; *pd=d; return 1; }
/* v <- v + (L*mu) * w  where L*mu = ln/ld (dyadic). Entries must stay integers (numerators over DEN) and within CAPN. Returns 0 on grid violation. */
static int axpy(int32_t*v,const int32_t*w,long ln,long ld,int32_t*out){ for(int e=0;e<9;e++){ long num=(long)v[e]*ld+ln*(long)w[e]; if(num%ld) return 0; long r=num/ld; if(r>CAPN||r<-CAPN) return 0; out[e]=(int32_t)r; } return 1; }
static int reduce(S*s){ int did=0; again:
  for(int t=0;t<s->n;t++) for(int u=t+1;u<s->n;u++){ long n1,d1,n2,d2;
    for(int k=0;k<3;k++){ int k1=(k+1)%3,k2=(k+2)%3;
      if(prop(s->f[u][k1],s->f[t][k1],&n1,&d1) && prop(s->f[u][k2],s->f[t][k2],&n2,&d2)){
        /* u = (n1/d1 a)(x)(n2/d2 b)(x)c'  ->  t gets c + (n1 n2)/(d1 d2) c' */
        long ln=n1*n2, ld=d1*d2; int32_t nc[9]; if(!axpy(s->f[t][k],s->f[u][k],ln,ld,nc)){ NGRID++; continue; }
        memcpy(s->f[t][k],nc,sizeof nc); s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],sizeof s->f[u]); NRED++; did=1;
        if(!nzv(s->f[t][k])){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); } goto again; } } }
  return did; }
static const long LN[10]={1,-1,2,-2,1,-1,4,-4,1,-1}, LD[10]={1,1,1,1,2,2,1,1,4,4};
static int flip(S*s,int*delta){ int n=s->n; if(n<2) return 0;
  for(int tries=0;tries<40;tries++){ int t=ri(n), u=ri(n); if(t==u) continue; int k=ri(3); long mn,md;
    if(!prop(s->f[u][k],s->f[t][k],&mn,&md)) continue;      /* a' = mu a */
    int k1=(k+1)%3,k2=(k+2)%3; int li=ri(10); long ln=LN[li]*mn, ld=LD[li]*md;   /* L*mu */
    int32_t nb[9],nc[9]; if(!axpy(s->f[t][k1],s->f[u][k1],ln,ld,nb)){ NGRID++; continue; }
    if(!axpy(s->f[u][k2],s->f[t][k2],-LN[li],LD[li],nc)){ NGRID++; continue; }   /* c' - L c */
    int before=nzv(s->f[t][k1])+nzv(s->f[u][k2]); memcpy(s->f[t][k1],nb,sizeof nb); memcpy(s->f[u][k2],nc,sizeof nc);
    if(!nzv(nb)){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); }
    else if(!nzv(nc)){ s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],sizeof s->f[u]); }
    *delta=nzv(nb)+nzv(nc)-before; NFLIP++; return 1; }
  NFAIL++; return 0; }
static void plus(S*s){ int n=s->n; if(n+1>=MAXT) return; int t=ri(n),u=ri(n); if(t==u) u=(u+1)%n;
  /* a b c + a' b' c' -> (a-a') b c + a' (b-b') c + a' b' (c+c') */
  int32_t A[9],B[9],C[9]; for(int e=0;e<9;e++){ A[e]=s->f[t][0][e]-s->f[u][0][e]; B[e]=s->f[t][1][e]-s->f[u][1][e]; C[e]=s->f[t][2][e]+s->f[u][2][e];
    if(abs(A[e])>CAPN||abs(B[e])>CAPN||abs(C[e])>CAPN){ NGRID++; return; } }
  if(!nzv(A)||!nzv(B)||!nzv(C)) return;
  int32_t a1[9],b1[9],c1[9]; memcpy(a1,s->f[u][0],sizeof a1); memcpy(b1,s->f[t][1],sizeof b1); memcpy(c1,s->f[t][2],sizeof c1);
  int32_t b2[9],c2[9]; memcpy(b2,s->f[u][1],sizeof b2); memcpy(c2,s->f[u][2],sizeof c2);
  memcpy(s->f[t][0],A,sizeof A);                                  /* (a-a') b c */
  memcpy(s->f[u][0],a1,sizeof a1); memcpy(s->f[u][1],B,sizeof B); memcpy(s->f[u][2],c1,sizeof c1);   /* a' (b-b') c */
  memcpy(s->f[n][0],a1,sizeof a1); memcpy(s->f[n][1],b2,sizeof b2); memcpy(s->f[n][2],C,sizeof C); s->n=n+1; NPLUS++; }
static int load(const char*fn,S*s){ FILE*f=fopen(fn,"r"); if(!f) return 0; char line[4096]; s->n=0;
  while(fgets(line,sizeof line,f)){ long num[27],den[27]; int c=0; char*p=line;
    while(*p && c<27){ while(*p==' '||*p=='\t') p++; if(!*p||*p=='\n') break; char*q; long a=strtol(p,&q,10); if(q==p) break; long b=1; if(*q=='/'){ b=strtol(q+1,&q,10); } num[c]=a; den[c]=b; c++; p=q; }
    if(c==27){ for(int e=0;e<27;e++){ long v=num[e]*DEN; if(v%den[e]){ fclose(f); return 0; } s->f[s->n][e/9][e%9]=(int32_t)(v/den[e]); } s->n++; } }
  fclose(f); return s->n>0; }
static void save(const char*fn,const S*s){ FILE*f=fopen(fn,"w"); fprintf(f,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int32_t v=s->f[t][k][e]; long g=labs(v),h=DEN; while(h){ long x=g%h; g=h; h=x; } if(!g) g=1; if(DEN/g==1) fprintf(f,"%ld ",(long)v/g); else fprintf(f,"%ld/%ld ",(long)v/g,(long)DEN/g); } fprintf(f,"\n"); } fclose(f); }
int main(int argc,char**argv){ if(argc<13){ fprintf(stderr,"usage\n"); return 1; }
  for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++) TG[i*81+j*9+k]=((i%3)==(j/3) && (j%3)==(k/3) && (k%3)==(i/3));
  if(getenv("CAPN")) CAPN=atoi(getenv("CAPN"));
  S start; if(!load(argv[1],&start)){ fprintf(stderr,"bad start\n"); return 1; } if(violations(&start)){ fprintf(stderr,"start invalid (%d)\n",violations(&start)); return 1; }
  const char*out=argv[2]; int s0=atoi(argv[3]),s1=atoi(argv[4]),target=atoi(argv[5]); long stepsA=atol(argv[6]),stepsB=atol(argv[7]); double T0=atof(argv[8]),T1=atof(argv[9]),pplus=atof(argv[10]); int L=atoi(argv[11]),thresh=atoi(argv[12]);
  time_t t0=time(NULL); int hist[700]={0};
  for(int seed=s0;seed<=s1;seed++){ rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+11); for(int w=0;w<10;w++) rnd(); S s=start; long it=0;
    while(s.n>target && it<stepsA){ int d; if(!flip(&s,&d) && s.n<target+8) plus(&s); reduce(&s); it++; }
    if(s.n<target){ char fn[512]; snprintf(fn,sizeof fn,"%s/RANK%d_seed%d.txt",out,s.n,seed); save(fn,&s); printf("!!! seed %d: RANK %d (violations %d) -> %s\n",seed,s.n,violations(&s),fn); fflush(stdout); }
    if(s.n!=target){ printf("seed %d: phase A ended at rank %d\n",seed,s.n); fflush(stdout); continue; }
    int sup=support(&s),best=sup; S bestS=s,saved; int away=0;
    for(long b=0;b<stepsB;b++){ double T=T0*pow(T1/T0,(double)b/stepsB);
      if(away){ int d; flip(&s,&d); reduce(&s); away++; if(s.n<=target){ away=0; sup=support(&s); if(s.n<target){ char fn[512]; snprintf(fn,sizeof fn,"%s/RANK%d_seed%d.txt",out,s.n,seed); save(fn,&s); printf("!!! seed %d: RANK %d (violations %d) -> %s\n",seed,s.n,violations(&s),fn); fflush(stdout); s=saved; sup=support(&s);} } else if(away>L){ s=saved; sup=support(&s); away=0; } continue; }
      if(ru()<pplus){ saved=s; plus(&s); reduce(&s); if(s.n>target){ away=1; continue; } sup=support(&s); continue; }
      S prev=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s);
      if(s.n<target){ char fn[512]; snprintf(fn,sizeof fn,"%s/RANK%d_seed%d.txt",out,s.n,seed); save(fn,&s); printf("!!! seed %d: RANK %d (violations %d) -> %s\n",seed,s.n,violations(&s),fn); fflush(stdout); s=prev; continue; }
      int ns=r?support(&s):sup+d; if(ns<=sup||ru()<exp(-(ns-sup)/T)){ NACC++; sup=ns; if(sup<best){ best=sup; bestS=s; } } else { NREJ++; s=prev; } }
    if(getenv("SAVEFINAL")){ char fn[512]; snprintf(fn,sizeof fn,"%s/final_seed%d_s%d.txt",out,seed,support(&s)); save(fn,&s); }
    int v=violations(&bestS); if(v){ printf("BUG seed %d: best state has %d violations\n",seed,v); return 2; }
    if(best<700) hist[best]++;
    if(best<=thresh){ char fn[512]; snprintf(fn,sizeof fn,"%s/dy_r%d_s%d_seed%d.txt",out,bestS.n,best,seed); save(fn,&bestS); printf("[%lds] seed %d: rank %d best support %d (valid over Q) -> %s\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,fn); }
    else printf("[%lds] seed %d: rank %d best support %d | flips %ld fail %ld grid-rejects %ld reduce %ld plus %ld\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,NFLIP,NFAIL,NGRID,NRED,NPLUS);
    fflush(stdout); NFLIP=NFAIL=NGRID=NRED=NPLUS=0; }
  printf("done; histogram:"); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n"); return 0; }
