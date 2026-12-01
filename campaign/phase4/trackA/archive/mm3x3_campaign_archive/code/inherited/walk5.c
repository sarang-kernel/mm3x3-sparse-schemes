// Support-capped local search over GF(3) with a planted core (reproduction of the method in the friend's report).
// State: 23x3x9 entries in {0,1,2}. Score = number of violated Brent identities mod 3. The planted core entries are
// fixed. Hard cap on the number of nonzeros. Phase 1: "break" steps (WalkSAT-like); phase 2: break-minus-make
// steps sampled at temperature T.
// Usage: walk3 core.txt plantmode(ones|given) cap seed_from seed_to n1 n2 T outdir
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define NT 23
static int8_t x[NT][3][9], fixd[NT][3][9]; static int mp[621]; static int8_t Tv[729], tgt[729];
static int viol, nz, cap; static int vlist[729], vpos[729];
static uint64_t rs; static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); } static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static inline int ID(int i,int j,int k){ return 81*i+9*j+k; }
static void vadd(int id){ vpos[id]=viol; vlist[viol++]=id; }
static void vdel(int id){ int p=vpos[id], last=vlist[--viol]; vlist[p]=last; vpos[last]=p; vpos[id]=-1; }
// enumerate identities touched by changing entry (t,s,e) by delta d; either evaluate (break,make) or apply
static void touch(int t,int s,int e,int d,int apply,int*brk,int*mk){
  int a=(s+1)%3, b=(s+2)%3; // the other two slots
  for(int p=0;p<9;p++){ int xa=x[t][a][p]; if(!xa) continue;
    for(int q=0;q<9;q++){ int xb=x[t][b][q]; if(!xb) continue;
      int i,j,k; int idx[3]; idx[s]=e; idx[a]=p; idx[b]=q; i=idx[0]; j=idx[1]; k=idx[2];
      int id=ID(i,j,k); int nv=(Tv[id]+d*xa*xb)%3;
      int before=Tv[id]!=tgt[id], after=nv!=tgt[id];
      if(apply){ Tv[id]=nv; if(before&&!after) vdel(id); else if(!before&&after) vadd(id); }
      else { *brk+=(!before&&after); *mk+=(before&&!after); } } } }
static void setv(int t,int s,int e,int v){ int d=(v-x[t][s][e]+3)%3; if(!d) return; int bb=0,mm=0;
  if(x[t][s][e]==0) nz++; if(v==0) nz--;
  touch(t,s,e,d,1,&bb,&mm); x[t][s][e]=v; }
typedef struct { int8_t t,s,e,v; int brk,mk; } Mv;
static void orbit_set(int t,int s,int e,int v){ int p=27*t+9*s+e, q=mp[p]; setv(t,s,e,v); if(q!=p) setv(q/27,(q%27)/9,q%9,v); }
static int nz_after(int t,int s,int e,int v){ int p=27*t+9*s+e,q=mp[p]; int cur=x[t][s][e]; int d=(cur==0&&v)?1:((cur&&v==0)?-1:0); return nz+(q!=p?2*d:d); }
int main(int argc,char**argv){
  if(argc<10){ fprintf(stderr,"usage\n"); return 1; }
  int plant[81][4], np=0; FILE*f=fopen(argv[1],"r"); while(np<81 && fscanf(f,"%d %d %d %d",&plant[np][0],&plant[np][1],&plant[np][2],&plant[np][3])==4) np++; fclose(f);
  int ones=!strcmp(argv[2],"ones"); cap=atoi(argv[3]); int s0=atoi(argv[4]), s1=atoi(argv[5]); long n1=atol(argv[6]), n2=atol(argv[7]); double T=atof(argv[8]); const char*out=argv[9];
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ai=i/3,ak=i%3,bi=j/3,bj=j%3,cc=k/3,cr=k%3; tgt[ID(i,j,k)]=(ak==bi&&cr==ai&&cc==bj); }
  { FILE*mf=fopen("mirror_map.txt","r"); for(int i=0;i<621;i++) if(fscanf(mf,"%d",&mp[i])!=1) return 1; fclose(mf); }
  int hits=0; time_t t0=time(NULL); static Mv mv[NT*3*2*3];
  for(int seed=s0; seed<=s1; seed++){
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+1); for(int w=0;w<10;w++) rnd();
    memset(x,0,sizeof x); memset(fixd,0,sizeof fixd); memset(Tv,0,sizeof Tv); viol=0; nz=0;
    for(int id=0;id<729;id++){ vpos[id]=-1; if(Tv[id]!=tgt[id]) vadd(id); }
    for(int p=0;p<np;p++){ int t=plant[p][0],s=plant[p][1],e=plant[p][2],v=ones?1:plant[p][3]; orbit_set(t,s,e,v); fixd[t][s][e]=1; { int q=mp[27*t+9*s+e]; fixd[q/27][(q%27)/9][q%9]=1; } }
    int best=viol; long it; int solved=0;
    for(it=0; it<n1+n2; it++){
      if(viol==0){ solved=1; break; }
      int id=vlist[ri(viol)]; int i=id/81, j=(id/9)%9, k=id%9; int m=0;
      for(int t=0;t<NT;t++){ int ent[3]={i,j,k};
        for(int s=0;s<3;s++){ int e=ent[s]; if(fixd[t][s][e]) continue; int cur=x[t][s][e];
          for(int v=0;v<3;v++){ if(v==cur) continue; if(nz_after(t,s,e,v)>cap) continue;
            int before=viol; int p=27*t+9*s+e, q=mp[p];
            setv(t,s,e,v); int b2=0,m2=0;
            if(q!=p){ int qt=q/27,qs=(q%27)/9,qe=q%9; int cq=x[qt][qs][qe]; if(cq!=v) touch(qt,qs,qe,(v-cq+3)%3,0,&b2,&m2); }
            int after=viol+b2-m2; setv(t,s,e,cur);
            int b=after>before?after-before:0, mk=before>after?before-after:0; mv[m++]=(Mv){t,s,e,v,b,mk}; } } }
      if(!m) continue;
      int pick=0;
      if(it<n1){ // greedy on make-break with noise
        if(ru()<0.2) pick=ri(m);
        else { int bs=-(1<<30),cnt=0; for(int a=0;a<m;a++){ int sc=mv[a].mk-mv[a].brk; if(sc>bs){ bs=sc; cnt=1; pick=a; } else if(sc==bs && ri(++cnt)==0) pick=a; } }
      } else { // break-minus-make at temperature T
        double w[NT*3*2*3], tot=0; for(int a=0;a<m;a++){ w[a]=exp(-(mv[a].brk-mv[a].mk)/T); tot+=w[a]; }
        double r=ru()*tot; for(pick=0;pick<m-1;pick++){ r-=w[pick]; if(r<=0) break; } }
      orbit_set(mv[pick].t,mv[pick].s,mv[pick].e,mv[pick].v);
      if(viol<best) best=viol;
    }
    if(solved){ hits++; char fn[512]; snprintf(fn,sizeof fn,"%s/walk5sym_cap%d_seed%d_nz%d.txt",out,cap,seed,nz); FILE*o=fopen(fn,"w");
      int rank=0; for(int t=0;t<NT;t++){ int ok=1; for(int s=0;s<3;s++){ int z=1; for(int e=0;e<9;e++) if(x[t][s][e]) z=0; if(z) ok=0; } rank+=ok; }
      fprintf(o,"%d\n",NT); for(int t=0;t<NT;t++){ for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v=x[t][s][e]; fprintf(o,"%d ",v==2?-1:v);} fprintf(o,"\n"); } fclose(o);
      printf("[%lds] seed %d: SOLVED at iteration %ld, nonzeros %d, nonempty terms %d -> %s\n",(long)difftime(time(NULL),t0),seed,it,nz,rank,fn); fflush(stdout); }
    else if((seed-s0)%20==0){ printf("[%lds] seed %d: best residual %d violated identities\n",(long)difftime(time(NULL),t0),seed,best); fflush(stdout); }
  }
  printf("done: seeds %d..%d, hits %d\n",s0,s1,hits); return 0; }
