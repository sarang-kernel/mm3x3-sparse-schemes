// Symmetry-aware flip-graph search over GF(2) for sparse rank-23 3x3 matmul schemes.
// Energy of a scheme = min over (P,Q,R) in GL(3,2)^3 of the support of the transformed scheme:
//   U' = P^-T U Q^T,  V' = Q^-T V R^T,  W' = R^-T W P^T     (same convention as symscan.py)
// Move = short random walk in the flip graph (flips at rank 23, occasional plus-move to 24 and back).
// Usage: flip3 seedlist.txt outdir seed seconds T L pplus save_thresh
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

#define MAXT 40
typedef struct { int n; uint16_t f[MAXT][3]; } Scheme;

static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rint_(int n){ return (int)(rnd()%(uint64_t)n); }
static inline double runif(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }

/* ---------- 3x3 GF(2) matrices as 9-bit masks, bit 3*r+c ---------- */
static int mmul(int a,int b){ int c=0;
  for(int r=0;r<3;r++)for(int k=0;k<3;k++) if((a>>(3*r+k))&1) c^=((b>>(3*k))&7)<<(3*r);
  return c; }
static int mtr(int a){ int c=0; for(int r=0;r<3;r++)for(int k=0;k<3;k++) if((a>>(3*r+k))&1) c|=1<<(3*k+r); return c; }
static int G[168], GinvT[168], GT[168]; static int ng=0;
static uint16_t lmul[168][512], rmul[168][512];
static void init_group(void){
  for(int m=0;m<512;m++){ int inv=-1; for(int x=0;x<512;x++) if(mmul(m,x)==0x111){inv=x;break;}
    if(inv>=0){ G[ng]=m; GinvT[ng]=mtr(inv); GT[ng]=mtr(m); ng++; } }
  if(ng!=168){ fprintf(stderr,"group size %d\n",ng); exit(1); }
  for(int a=0;a<168;a++)for(int m=0;m<512;m++){ lmul[a][m]=mmul(GinvT[a],m); rmul[a][m]=mmul(m,GT[a]); }
}
static int tabU[168][168], tabV[168][168], tabW[168][168];
static void side(const Scheme*S,int k,int tab[168][168]){
  for(int a=0;a<168;a++){ int*row=tab[a]; memset(row,0,sizeof(int)*168);
    for(int t=0;t<S->n;t++){ int x=lmul[a][S->f[t][k]]; const uint16_t*rx=NULL; (void)rx;
      for(int b=0;b<168;b++) row[b]+=__builtin_popcount(rmul[b][x]); } }
}
// returns min support; writes argmin p,q,r
static int symmin(const Scheme*S,int*P,int*Q,int*R){
  side(S,0,tabU); side(S,1,tabV); side(S,2,tabW);
  int best=1<<30,bp=0,bq=0,br=0;
  for(int q=0;q<168;q++)for(int r=0;r<168;r++){ int base=tabV[q][r]; if(base>=best) continue;
    const int*w=tabW[r];
    for(int p=0;p<168;p++){ int s=base+tabU[p][q]+w[p]; if(s<best){best=s;bp=p;bq=q;br=r;} } }
  *P=bp;*Q=bq;*R=br; return best;
}
static void apply_sym(Scheme*S,int p,int q,int r){
  for(int t=0;t<S->n;t++){ S->f[t][0]=rmul[q][lmul[p][S->f[t][0]]]; S->f[t][1]=rmul[r][lmul[q][S->f[t][1]]]; S->f[t][2]=rmul[p][lmul[r][S->f[t][2]]]; }
}

static int rk2[512];
static void init_rank(void){ for(int m=0;m<512;m++){ int r[3]={m&7,(m>>3)&7,(m>>6)&7}, rank=0;
    for(int bit=0;bit<3;bit++){ int p=-1; for(int i=rank;i<3;i++) if((r[i]>>bit)&1){p=i;break;}
      if(p<0) continue; int t=r[rank]; r[rank]=r[p]; r[p]=t;
      for(int i=0;i<3;i++) if(i!=rank && ((r[i]>>bit)&1)) r[i]^=r[rank]; rank++; }
    rk2[m]=rank; } }
typedef struct { int n; uint16_t f[40][3]; } SchemeP;
/* signature: counts of sorted (rank u, rank v, rank w) triples, packed */
static void profile(const void*Sv,int sig[27]){ const SchemeP*S=(const SchemeP*)Sv; memset(sig,0,27*sizeof(int));
  for(int t=0;t<S->n;t++){ int a=rk2[S->f[t][0]],b=rk2[S->f[t][1]],c=rk2[S->f[t][2]],x;
    if(a>b){x=a;a=b;b=x;} if(b>c){x=b;b=c;c=x;} if(a>b){x=a;a=b;b=x;}
    sig[(a-1)*9+(b-1)*3+(c-1)]++; } }
static int ntabu=0; static int tabu[64][27];
static int is_tabu(const void*S){ int sig[27]; profile(S,sig); for(int i=0;i<ntabu;i++) if(!memcmp(sig,tabu[i],sizeof sig)) return 1; return 0; }

/* ---------- scheme ops (as in flip2.c) ---------- */
static int support(const Scheme*S){ int c=0; for(int t=0;t<S->n;t++)for(int k=0;k<3;k++) c+=__builtin_popcount(S->f[t][k]); return c; }
static void delterm(Scheme*S,int t){ S->n--; if(t!=S->n){ S->f[t][0]=S->f[S->n][0]; S->f[t][1]=S->f[S->n][1]; S->f[t][2]=S->f[S->n][2]; } }
static void reduce(Scheme*S){
  int changed=1;
  while(changed){ changed=0;
    for(int t=0;t<S->n;t++) if(!S->f[t][0]||!S->f[t][1]||!S->f[t][2]){ delterm(S,t); t--; changed=1; }
    for(int a=0;a<S->n && !changed;a++) for(int b=a+1;b<S->n && !changed;b++)
      for(int k=0;k<3;k++){ int o1=(k+1)%3,o2=(k+2)%3;
        if(S->f[a][o1]==S->f[b][o1] && S->f[a][o2]==S->f[b][o2]){ S->f[a][k]^=S->f[b][k]; delterm(S,b); changed=1; break; } }
  }
}
static int check(const Scheme*S){
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){
    int s=0; for(int t=0;t<S->n;t++) s^=((S->f[t][0]>>i)&(S->f[t][1]>>j)&(S->f[t][2]>>k))&1;
    int ai=i/3,ak=i%3,bi=j/3,bj=j%3,cc=k/3,cr=k%3;
    if(s!=(ak==bi&&cr==ai&&cc==bj)) return 0; }
  return 1;
}
typedef struct { int8_t k,s,t; } Cand;
static Cand cands[3*MAXT*MAXT];
static int find_cands(const Scheme*S){ int m=0;
  for(int k=0;k<3;k++) for(int s=0;s<S->n;s++) for(int t=s+1;t<S->n;t++)
    if(S->f[s][k]==S->f[t][k]){ cands[m++]=(Cand){k,s,t}; cands[m++]=(Cand){k,t,s}; }
  return m; }
static void flip(Scheme*S,Cand c){ int p=(c.k+1)%3,q=(c.k+2)%3; if(rint_(2)){int x=p;p=q;q=x;}
  S->f[c.s][p]^=S->f[c.t][p]; S->f[c.t][q]^=S->f[c.s][q]; }
static int plus(Scheme*S){ if(S->n+1>MAXT) return 0;
  int s=rint_(S->n),t=rint_(S->n); if(s==t) return 0;
  int r=rint_(3),x=r,y=(r+1)%3,z=(r+2)%3; int n=S->n;
  S->f[n][x]=S->f[t][x]; S->f[n][y]=S->f[s][y]^S->f[t][y]; S->f[n][z]=S->f[s][z];
  uint16_t a=S->f[s][x]^S->f[t][x], c=S->f[s][z]^S->f[t][z];
  S->f[t][z]=c; S->f[s][x]=a; S->n++; return 1; }
static int load(const char*p,Scheme*S){ FILE*f=fopen(p,"r"); if(!f) return 0; if(fscanf(f,"%d",&S->n)!=1){fclose(f);return 0;}
  for(int t=0;t<S->n;t++)for(int k=0;k<3;k++){ S->f[t][k]=0; for(int i=0;i<9;i++){int x; if(fscanf(f,"%d",&x)!=1){fclose(f);return 0;} if(x&1) S->f[t][k]|=1<<i;} }
  fclose(f); return 1; }
static void save(const char*p,const Scheme*S){ FILE*f=fopen(p,"w"); fprintf(f,"%d\n",S->n);
  for(int t=0;t<S->n;t++){ for(int k=0;k<3;k++)for(int i=0;i<9;i++) fprintf(f,"%d ",(S->f[t][k]>>i)&1); fprintf(f,"\n"); } fclose(f); }

/* walk: >= L moves, end at rank 23 */
static int walk(const Scheme*from,Scheme*out,int L,double pplus,int target){
  *out=*from;
  for(int step=0;step<4000;step++){
    int m=find_cands(out);
    if((m==0||runif()<pplus) && out->n<target+1) plus(out);
    else if(m) flip(out,cands[rint_(m)]);
    else plus(out);
    reduce(out);
    if(out->n<target) return 2;               // rank drop!
    if(step>=L && out->n==target) return 1;
  }
  return 0;
}

int main(int argc,char**argv){
  if(argc<9){ fprintf(stderr,"usage: flip3 seedlist outdir seed seconds T L pplus save_thresh\n"); return 1; }
  init_group(); init_rank();
  // seed list: one path per line
  static char paths[20000][256]; int np=0; FILE*sl=fopen(argv[1],"r");
  while(np<20000 && fscanf(sl,"%255s",paths[np])==1) np++; fclose(sl);
  const char*outdir=argv[2]; rs=0x9E3779B97F4A7C15ULL*(atol(argv[3])+7);
  long restart_n=argc>9?atol(argv[9]):3000;
  int penalty=argc>10?atoi(argv[10]):0;
  for(int ai=11;ai<argc && ntabu<64;ai++){ Scheme ts; if(load(argv[ai],&ts)){ profile(&ts,tabu[ntabu]); ntabu++; } }
  int best_free=999;
  double secs=atof(argv[4]), T=atof(argv[5]); int L=atoi(argv[6]); double pplus=atof(argv[7]); int thresh=atoi(argv[8]);
  time_t t0=time(NULL);
  Scheme cur,nxt,best; int P,Q,R;
  if(secs<0){ // scan mode: print min support of each seed
    for(int i=0;i<np;i++){ Scheme s; if(load(paths[i],&s)&&check(&s)) printf("%d %d %s\n",symmin(&s,&P,&Q,&R),s.n,paths[i]); }
    return 0; }
  if(!load(paths[rint_(np)],&cur)||!check(&cur)){ fprintf(stderr,"bad seed\n"); return 1; }
  int target=cur.n;
  int ce=symmin(&cur,&P,&Q,&R); best=cur; int be=ce, gbest=ce;
  long evals=0, since=0, restarts=0; long hist[400]={0};
  printf("start e=%d\n",ce); fflush(stdout);
  while(difftime(time(NULL),t0)<secs){
    int w=walk(&cur,&nxt,L,pplus,target);
    if(w==0) continue;
    if(w==2){ if(check(&nxt)){ char fn[512]; snprintf(fn,sizeof fn,"%s/RANKDROP_r%d_%ld.txt",outdir,nxt.n,evals); save(fn,&nxt);
        printf("*** RANK DROP to %d ***\n",nxt.n); fflush(stdout);} continue; }
    int e=symmin(&nxt,&P,&Q,&R); evals++; if(e<400) hist[e]++;
    int tb=ntabu? is_tabu(&nxt):0;
    if(!tb && e<best_free){ best_free=e; printf("[%lds] evals=%ld new best OUTSIDE tabu families: e=%d\n",(long)difftime(time(NULL),t0),evals,e); fflush(stdout);
      if(e<=141){ Scheme s=nxt; apply_sym(&s,P,Q,R); char fn[512]; snprintf(fn,sizeof fn,"%s/free%d_%lx.txt",outdir,e,(unsigned long)rnd()); if(check(&s)) save(fn,&s);} }
    int eraw=e; if(tb) e+=penalty;
    if(eraw<=thresh){ Scheme s=nxt; apply_sym(&s,P,Q,R);
      if(check(&s) && support(&s)==eraw){ char fn[512]; snprintf(fn,sizeof fn,"%s/s%d_%lx.txt",outdir,eraw,(unsigned long)rnd()); save(fn,&s); } }
    if(eraw<gbest){ gbest=eraw; printf("[%lds] evals=%ld NEW BEST e=%d%s\n",(long)difftime(time(NULL),t0),evals,eraw,tb?" (tabu family)":""); fflush(stdout); }
    if(e<=ce || runif()<exp((ce-e)/T)){ cur=nxt; ce=e; }
    if(ce<be){ be=ce; best=cur; since=0; } else since++;
    if(since>restart_n){ // restart: half from own best, half from a random seed
      restarts++; since=0;
      if(rint_(2)) { cur=best; ce=be; }
      else { Scheme s; if(load(paths[rint_(np)],&s)&&s.n==target&&check(&s)){ cur=s; ce=symmin(&cur,&P,&Q,&R); best=cur; be=ce; } }
    }
  }
  printf("best outside tabu families: %d\n",best_free);
  printf("done evals=%ld restarts=%ld global_best=%d\n",evals,restarts,gbest);
  for(int i=0;i<400;i++) if(hist[i] && i<=gbest+6) printf("  e=%d: %ld\n",i,hist[i]);
  return 0;
}
