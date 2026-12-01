// walk6.c -- support-capped local search over GF(p) with a planted core AND mirror symmetry.
// Merge of walk4.c (general p, optional init scheme, mfree random free terms) and walk5.c (every move
// mirrored through mirror_map.txt). The slot involution is derived from mirror_map.txt itself, so no pi.txt
// is needed and the free-term set is always mirror-closed.
// RNG seeding is taken verbatim from walk5.c, so with p=3 / init=none this program must reproduce walk5
// bit-for-bit (same hits, same iteration counts). That is the calibration -- run it before trusting any p!=3.
// Usage: walk6 p core.txt|none plant(ones|given) init.txt|none mfree cap seed_from seed_to n1 n2 T outdir
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define NT 23
#define MAXP 16
static int P;
static int8_t x[NT][3][9], fixd[NT][3][9], x0[NT][3][9];
static int mp[621];
static int lamv[621];           /* scaled mirror: x[mirror(p)] == lamv[p] * x[p]  (mod P) */
static int8_t Tv[729], tgt[729];
static int viol, nz, cap; static int vlist[729], vpos[729];
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); }
static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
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
      if(apply){ Tv[id]=(int8_t)nv; if(before&&!after) vdel(id); else if(!before&&after) vadd(id); }
      else { *brk+=(!before&&after); *mk+=(before&&!after); } } } }
static void setv(int t,int s,int e,int v){ int d=md(v-x[t][s][e]); if(!d) return; int bb=0,mm=0;
  if(x[t][s][e]==0) nz++; if(v==0) nz--; touch(t,s,e,d,1,&bb,&mm); x[t][s][e]=(int8_t)v; }
typedef struct { int8_t t,s,e,v; int brk,mk; } Mv;
static void orbit_set(int t,int s,int e,int v){ int p=27*t+9*s+e,q=mp[p]; setv(t,s,e,v);
  if(q!=p) setv(q/27,(q%27)/9,q%9,md(lamv[p]*v)); }
static int nz_after(int t,int s,int e,int v){ int p=27*t+9*s+e,q=mp[p]; int cur=x[t][s][e];
  int d=(cur==0&&v)?1:((cur&&v==0)?-1:0); return nz+(q!=p?2*d:d); }
int main(int argc,char**argv){
  if(argc<13){ fprintf(stderr,"usage: walk7 p core|none plant(ones|given) init|none mfree cap s0 s1 n1 n2 T outdir [lambdafile]\n"); return 1; }
  P=atoi(argv[1]); if(P<2||P>MAXP){ fprintf(stderr,"p out of range 2..%d\n",MAXP); return 1; }
  int plant[81][4], np=0;
  if(strcmp(argv[2],"none")){ FILE*f=fopen(argv[2],"r"); if(!f){ perror("core"); return 1; }
    while(np<81 && fscanf(f,"%d %d %d %d",&plant[np][0],&plant[np][1],&plant[np][2],&plant[np][3])==4) np++; fclose(f); }
  int ones=!strcmp(argv[3],"ones"); int have_init=strcmp(argv[4],"none")!=0;
  if(have_init){ FILE*f=fopen(argv[4],"r"); if(!f){ perror("init"); return 1; } int n;
    if(fscanf(f,"%d",&n)!=1||n!=NT){ fprintf(stderr,"bad init\n"); return 1; }
    for(int t=0;t<NT;t++)for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v; if(fscanf(f,"%d",&v)!=1) return 1; x0[t][s][e]=(int8_t)md(v); } fclose(f); }
  int mfree=atoi(argv[5]); cap=atoi(argv[6]); int s0=atoi(argv[7]), s1=atoi(argv[8]);
  long n1=atol(argv[9]), n2=atol(argv[10]); double T=atof(argv[11]); const char*out=argv[12];
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ai=i/3,ak=i%3,bi=j/3,bj=j%3,cc=k/3,cr=k%3;
    tgt[ID(i,j,k)]=(ak==bi&&cr==ai&&cc==bj); }
  { FILE*mf=fopen("mirror_map.txt","r"); if(!mf){ perror("mirror_map.txt"); return 1; }
    for(int i=0;i<621;i++) if(fscanf(mf,"%d",&mp[i])!=1){ fprintf(stderr,"short mirror_map\n"); return 1; } fclose(mf); }
  for(int i=0;i<621;i++) if(mp[i]<0||mp[i]>=621||mp[mp[i]]!=i){ fprintf(stderr,"mirror_map is not an involution at %d\n",i); return 1; }
  { const char*lf = (argc>13)? argv[13] : "mirror_lambda.txt";
    FILE*lfp=fopen(lf,"r"); if(!lfp){ perror(lf); return 1; }
    for(int i=0;i<621;i++){ if(fscanf(lfp,"%d",&lamv[i])!=1){ fprintf(stderr,"short lambda file\n"); return 1; } lamv[i]=md(lamv[i]); } fclose(lfp);
    for(int i=0;i<621;i++){ if(lamv[i]==0){ fprintf(stderr,"lambda zero at %d\n",i); return 1; }
      if(md(lamv[i]*lamv[mp[i]])!=1){ fprintf(stderr,"lambda(p)*lambda(mirror(p)) != 1 at %d (mod %d)\n",i,P); return 1; } }
    fprintf(stderr,"lambda ok (%s): trivial at %d/621 positions\n",lf,({int c=0; for(int i=0;i<621;i++) c+=(lamv[i]==1); c;})); }
  int sp[NT]; for(int t=0;t<NT;t++) sp[t]=mp[27*t]/27;
  /* a mirror-fixed position can only be nonzero when its multiplier is 1 */
  int forced0[621]; for(int i=0;i<621;i++) forced0[i] = (mp[i]==i && lamv[i]!=1);
  int hits=0; time_t t0=time(NULL); static Mv mv[NT*3*MAXP*3]; static double w[NT*3*MAXP*3];
  for(int seed=s0; seed<=s1; seed++){
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+1); for(int i=0;i<10;i++) rnd();
    memset(x,0,sizeof x); memset(fixd,0,sizeof fixd); memset(Tv,0,sizeof Tv); viol=0; nz=0;
    for(int id=0;id<729;id++){ vpos[id]=-1; if(Tv[id]!=tgt[id]) vadd(id); }
    for(int i=0;i<621;i++) if(forced0[i]) fixd[i/27][(i%27)/9][i%9]=1;
    int isfree[NT]; for(int t=0;t<NT;t++) isfree[t]=1;
    if(have_init && mfree<NT){ for(int t=0;t<NT;t++) isfree[t]=0; int c=0;
      for(int t=0;t<NT && c<mfree;t++) if(sp[t]==t){ isfree[t]=1; c++; }       /* self-mirror slots are free first */
      while(c<mfree){ int t=ri(NT); if(!isfree[t]){ isfree[t]=1; c++; if(!isfree[sp[t]]){ isfree[sp[t]]=1; c++; } } } }
    if(have_init) for(int t=0;t<NT;t++) if(!isfree[t]) for(int s=0;s<3;s++)for(int e=0;e<9;e++){ setv(t,s,e,x0[t][s][e]); fixd[t][s][e]=1; }
    for(int p=0;p<np;p++){ int t=plant[p][0],s=plant[p][1],e=plant[p][2]; int v=ones?1:md(plant[p][3]);
      if(!fixd[t][s][e]) orbit_set(t,s,e,v);
      fixd[t][s][e]=1; { int q=mp[27*t+9*s+e]; fixd[q/27][(q%27)/9][q%9]=1; } }
    if(have_init && mfree==NT) for(int t=0;t<NT;t++)for(int s=0;s<3;s++)for(int e=0;e<9;e++) if(!fixd[t][s][e]) setv(t,s,e,x0[t][s][e]);
    while(nz>cap){ int t=ri(NT),s=ri(3),e=ri(9); if(!fixd[t][s][e] && x[t][s][e]) orbit_set(t,s,e,0); }
    int best=viol; long it; int solved=0;
    for(it=0; it<n1+n2; it++){
      if(viol==0){ solved=1; break; }
      int id=vlist[ri(viol)]; int ent[3]={id/81,(id/9)%9,id%9}; int m=0;
      for(int t=0;t<NT;t++) for(int s=0;s<3;s++){ int e=ent[s]; if(fixd[t][s][e]) continue; int cur=x[t][s][e];
        for(int v=0;v<P;v++){ if(v==cur) continue; if(nz_after(t,s,e,v)>cap) continue;
          int before=viol; int p=27*t+9*s+e, q=mp[p];
          setv(t,s,e,v); int b2=0,m2=0;
          if(q!=p){ int qt=q/27,qs=(q%27)/9,qe=q%9; int vq=md(lamv[p]*v); int cq=x[qt][qs][qe];
                    if(cq!=vq) touch(qt,qs,qe,md(vq-cq),0,&b2,&m2); }
          int after=viol+b2-m2; setv(t,s,e,cur);
          int b=after>before?after-before:0, mk=before>after?before-after:0;
          mv[m++]=(Mv){(int8_t)t,(int8_t)s,(int8_t)e,(int8_t)v,b,mk}; } }
      if(!m) continue;
      int pick=0;
      if(it<n1){ if(ru()<0.2) pick=ri(m);
        else { int bs=-(1<<30),cnt=0; for(int a=0;a<m;a++){ int sc=mv[a].mk-mv[a].brk;
          if(sc>bs){ bs=sc; cnt=1; pick=a; } else if(sc==bs && ri(++cnt)==0) pick=a; } } }
      else { double tot=0; for(int a=0;a<m;a++){ w[a]=exp(-(mv[a].brk-mv[a].mk)/T); tot+=w[a]; }
        double r=ru()*tot; for(pick=0;pick<m-1;pick++){ r-=w[pick]; if(r<=0) break; } }
      orbit_set(mv[pick].t,mv[pick].s,mv[pick].e,mv[pick].v);
      if(viol<best) best=viol;
    }
    if(solved){ hits++; char fn[512];
      snprintf(fn,sizeof fn,"%s/w7_p%d_cap%d_seed%d_nz%d.txt",out,P,cap,seed,nz);
      FILE*o=fopen(fn,"w"); fprintf(o,"%d\n",NT);
      for(int t=0;t<NT;t++){ for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v=x[t][s][e]; fprintf(o,"%d ",v>P/2?v-P:v);} fprintf(o,"\n"); }
      fclose(o);
      printf("[%lds] seed %d: SOLVED at iteration %ld, nonzeros %d -> %s\n",(long)difftime(time(NULL),t0),seed,it,nz,fn); fflush(stdout); }
    else if((seed-s0)%20==0){ printf("[%lds] seed %d: best residual %d\n",(long)difftime(time(NULL),t0),seed,best); fflush(stdout); }
  }
  printf("done: p=%d cap=%d mfree=%d seeds %d..%d, hits %d\n",P,cap,mfree,s0,s1,hits); return 0; }
