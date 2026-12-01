// Generalized support-capped local search over GF(p).
//   walk4 p core.txt|none plant(ones|given) init.txt|none mfree cap seed_from seed_to n1 n2 T outdir
// - core: planted entries (t s e v), fixed during the walk (plant=ones sets them to 1).
// - init: a start scheme (integers; reduced mod p). If given, each seed frees `mfree` random terms (their
//   non-core entries are cleared) and freezes all other terms' entries; mfree=23 frees everything.
//   If init is none, the walk starts from the planted core only (as in walk3).
// Score = number of violated Brent identities mod p. Hard cap on nonzeros. Phase 1 greedy (make-break) with
// noise, phase 2 Boltzmann on (break-make) at temperature T.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define NT 23
static int P;
static int8_t x[NT][3][9], fixd[NT][3][9], x0[NT][3][9]; static int8_t Tv[729], tgt[729];
static int viol, nz, cap; static int vlist[729], vpos[729];
static uint64_t rs; static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); } static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static inline int ID(int i,int j,int k){ return 81*i+9*j+k; }
static inline int md(int a){ a%=P; return a<0?a+P:a; }
static void vadd(int id){ vpos[id]=viol; vlist[viol++]=id; }
static void vdel(int id){ int p=vpos[id], last=vlist[--viol]; vlist[p]=last; vpos[last]=p; vpos[id]=-1; }
static void touch(int t,int s,int e,int d,int apply,int*brk,int*mk){
  int a=(s+1)%3, b=(s+2)%3;
  for(int p=0;p<9;p++){ int xa=x[t][a][p]; if(!xa) continue;
    for(int q=0;q<9;q++){ int xb=x[t][b][q]; if(!xb) continue;
      int idx[3]; idx[s]=e; idx[a]=p; idx[b]=q; int id=ID(idx[0],idx[1],idx[2]);
      int nv=md(Tv[id]+d*xa*xb); int before=Tv[id]!=tgt[id], after=nv!=tgt[id];
      if(apply){ Tv[id]=nv; if(before&&!after) vdel(id); else if(!before&&after) vadd(id); }
      else { *brk+=(!before&&after); *mk+=(before&&!after); } } } }
static void setv(int t,int s,int e,int v){ int d=md(v-x[t][s][e]); if(!d) return; int bb=0,mm=0;
  if(x[t][s][e]==0) nz++; if(v==0) nz--; touch(t,s,e,d,1,&bb,&mm); x[t][s][e]=v; }
typedef struct { int8_t t,s,e,v; int brk,mk; } Mv;
int main(int argc,char**argv){
  if(argc<13){ fprintf(stderr,"usage\n"); return 1; }
  P=atoi(argv[1]); int plant[81][4], np=0;
  if(strcmp(argv[2],"none")){ FILE*f=fopen(argv[2],"r"); while(np<81&&fscanf(f,"%d %d %d %d",&plant[np][0],&plant[np][1],&plant[np][2],&plant[np][3])==4) np++; fclose(f); }
  int ones=!strcmp(argv[3],"ones"); int have_init=strcmp(argv[4],"none")!=0;
  if(have_init){ FILE*f=fopen(argv[4],"r"); int n; if(fscanf(f,"%d",&n)!=1||n!=NT){ fprintf(stderr,"bad init\n"); return 1; }
    for(int t=0;t<NT;t++)for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v; if(fscanf(f,"%d",&v)!=1) return 1; x0[t][s][e]=md(v); } fclose(f); }
  int mfree=atoi(argv[5]); cap=atoi(argv[6]); int s0=atoi(argv[7]), s1=atoi(argv[8]); long n1=atol(argv[9]), n2=atol(argv[10]); double T=atof(argv[11]); const char*out=argv[12];
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ai=i/3,ak=i%3,bi=j/3,bj=j%3,cc=k/3,cr=k%3; tgt[ID(i,j,k)]=(ak==bi&&cr==ai&&cc==bj); }
  int hits=0; time_t t0=time(NULL); static Mv mv[NT*3*8*3];
  for(int seed=s0; seed<=s1; seed++){
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+1)+P; for(int w=0;w<10;w++) rnd();
    memset(x,0,sizeof x); memset(fixd,0,sizeof fixd); memset(Tv,0,sizeof Tv); viol=0; nz=0;
    for(int id=0;id<729;id++){ vpos[id]=-1; if(Tv[id]!=tgt[id]) vadd(id); }
    int isfree[NT]; for(int t=0;t<NT;t++) isfree[t]=1;
    if(have_init && mfree<NT){ for(int t=0;t<NT;t++) isfree[t]=0; int c=0;
      if(getenv("TARGETED")){ static int pi_[NT]; static int loaded=0; if(!loaded){ FILE*pf=fopen("pi.txt","r"); for(int t=0;t<NT;t++) if(fscanf(pf,"%d",&pi_[t])!=1) return 1; fclose(pf); loaded=1; }
        for(int t=0;t<NT;t++) if(pi_[t]==t){ isfree[t]=1; c++; }          /* always free the self-mirror products */
        while(c<mfree){ int t=ri(NT); if(!isfree[t]){ isfree[t]=1; c++; if(!isfree[pi_[t]]){ isfree[pi_[t]]=1; c++; } } } }
      else while(c<mfree){ int t=ri(NT); if(!isfree[t]){ isfree[t]=1; c++; } } }
    if(have_init) for(int t=0;t<NT;t++) if(!isfree[t]) for(int s=0;s<3;s++)for(int e=0;e<9;e++){ setv(t,s,e,x0[t][s][e]); fixd[t][s][e]=1; }
    for(int p=0;p<np;p++){ int t=plant[p][0],s=plant[p][1],e=plant[p][2]; int v=ones?1:md(plant[p][3]);
      if(!fixd[t][s][e]) setv(t,s,e,v); fixd[t][s][e]=1; }
    if(have_init && mfree==NT) // full start from the scheme: load all, then walk (cap forces removals)
      for(int t=0;t<NT;t++)for(int s=0;s<3;s++)for(int e=0;e<9;e++) if(!fixd[t][s][e]) setv(t,s,e,x0[t][s][e]);
    while(nz>cap){ int t=ri(NT),s=ri(3),e=ri(9); if(!fixd[t][s][e] && x[t][s][e]) setv(t,s,e,0); }
    int best=viol; long it; int solved=0;
    for(it=0; it<n1+n2; it++){
      if(viol==0){ solved=1; break; }
      int id=vlist[ri(viol)]; int ent[3]={id/81,(id/9)%9,id%9}; int m=0;
      for(int t=0;t<NT;t++) for(int s=0;s<3;s++){ int e=ent[s]; if(fixd[t][s][e]) continue; int cur=x[t][s][e];
        for(int v=0;v<P;v++){ if(v==cur) continue; if(cur==0 && nz>=cap) continue;
          int b=0,mk=0; touch(t,s,e,md(v-cur),0,&b,&mk); mv[m++]=(Mv){t,s,e,v,b,mk}; } }
      if(!m) continue; int pick=0;
      if(it<n1){ if(ru()<0.2) pick=ri(m);
        else { int bs=-(1<<30),cnt=0; for(int a=0;a<m;a++){ int sc=mv[a].mk-mv[a].brk; if(sc>bs){ bs=sc; cnt=1; pick=a; } else if(sc==bs && ri(++cnt)==0) pick=a; } } }
      else { double w[NT*3*8*3], tot=0; for(int a=0;a<m;a++){ w[a]=exp(-(mv[a].brk-mv[a].mk)/T); tot+=w[a]; }
        double r=ru()*tot; for(pick=0;pick<m-1;pick++){ r-=w[pick]; if(r<=0) break; } }
      setv(mv[pick].t,mv[pick].s,mv[pick].e,mv[pick].v); if(viol<best) best=viol;
    }
    if(solved){ hits++; char fn[512]; snprintf(fn,sizeof fn,"%s/w4_p%d_cap%d_m%d_seed%d_nz%d.txt",out,P,cap,mfree,seed,nz); FILE*o=fopen(fn,"w");
      fprintf(o,"%d\n",NT); for(int t=0;t<NT;t++){ for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v=x[t][s][e]; fprintf(o,"%d ",v>P/2?v-P:v);} fprintf(o,"\n"); } fclose(o);
      printf("[%lds] seed %d: SOLVED at iteration %ld, nonzeros %d -> %s\n",(long)difftime(time(NULL),t0),seed,it,nz,fn); fflush(stdout); }
    else if((seed-s0)%50==0){ printf("[%lds] seed %d: best residual %d\n",(long)difftime(time(NULL),t0),seed,best); fflush(stdout); }
  }
  printf("done: p=%d cap=%d mfree=%d seeds %d..%d, hits %d\n",P,cap,mfree,s0,s1,hits); return 0; }
