// walk6: support-capped local search over GF(p) with planted core and an ARBITRARY orbit map (generalises walk5).
//   walk6 P core.txt ones|given MAP.txt cap seed_from seed_to n1 n2 T outdir
// MAP.txt: 621 ints, a permutation of positions p=27t+9s+e; orbits of the permutation are kept equal (same value).
// Moves are evaluated exactly by applying the whole orbit and reverting.  Output format: mod-p values in -p/2..p/2.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define NT 23
static int P, maxshape=0; static int8_t x[NT][3][9], fixd[NT][3][9]; static int mp[621]; static int8_t Tv[729], tgt[729];
static int viol, nz, cap; static int vlist[729], vpos[729];
static int orb[621][16], orbn[621]; static int bestv[729], bestvn;
static uint64_t rs; static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); } static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static inline int ID(int i,int j,int k){ return 81*i+9*j+k; }
static inline int md(int a){ a%=P; return a<0?a+P:a; }
static void vadd(int id){ vpos[id]=viol; vlist[viol++]=id; }
static void vdel(int id){ int p=vpos[id], last=vlist[--viol]; vlist[p]=last; vpos[last]=p; vpos[id]=-1; }
static void touch(int t,int s,int e,int d){
  int a=(s+1)%3, b=(s+2)%3;
  for(int p=0;p<9;p++){ int xa=x[t][a][p]; if(!xa) continue;
    for(int q=0;q<9;q++){ int xb=x[t][b][q]; if(!xb) continue;
      int idx[3]; idx[s]=e; idx[a]=p; idx[b]=q; int id=ID(idx[0],idx[1],idx[2]);
      int nv=md(Tv[id]+d*xa*xb); int before=Tv[id]!=tgt[id], after=nv!=tgt[id];
      Tv[id]=nv; if(before&&!after) vdel(id); else if(!before&&after) vadd(id); } } }
static void setv(int t,int s,int e,int v){ int d=md(v-x[t][s][e]); if(!d) return;
  if(x[t][s][e]==0) nz++; if(v==0) nz--; touch(t,s,e,d); x[t][s][e]=v; }
static int fcnt(int t,int s){ int c=0; for(int e=0;e<9;e++) if(x[t][s][e]) c++; return c; }
static void orbit_set(int p,int v){ for(int i=0;i<orbn[p];i++){ int q=orb[p][i]; setv(q/27,(q%27)/9,q%9,v); } }
static int orbit_nz_after(int p,int v){ int cur=x[p/27][(p%27)/9][p%9]; int d=(cur==0&&v)?1:((cur&&v==0)?-1:0); return nz+orbn[p]*d; }
typedef struct { int p; int8_t v; int brk,mk; } Mv;
int main(int argc,char**argv){
  if(argc<12){ fprintf(stderr,"usage: walk6 P core ones|given MAP cap s0 s1 n1 n2 T outdir\n"); return 1; }
  P=atoi(argv[1]); { const char*ms=getenv("MAXSHAPE"); if(ms) maxshape=atoi(ms); } int plant[200][4], np=0; { FILE*f=fopen(argv[2],"r"); while(np<200 && fscanf(f,"%d %d %d %d",&plant[np][0],&plant[np][1],&plant[np][2],&plant[np][3])==4) np++; fclose(f); }
  int ones=!strcmp(argv[3],"ones"); { FILE*mf=fopen(argv[4],"r"); for(int i=0;i<621;i++) if(fscanf(mf,"%d",&mp[i])!=1) return 1; fclose(mf); }
  cap=atoi(argv[5]); int s0=atoi(argv[6]), s1=atoi(argv[7]); long n1=atol(argv[8]), n2=atol(argv[9]); double T=atof(argv[10]); const char*out=argv[11];
  for(int p=0;p<621;p++){ int n=0,q=p; do{ orb[p][n++]=q; q=mp[q]; } while(q!=p && n<16); orbn[p]=n; }
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ai=i/3,ak=i%3,bi=j/3,bj=j%3,cc=k/3,cr=k%3; tgt[ID(i,j,k)]=(ak==bi&&cr==ai&&cc==bj); }
  int hits=0; time_t t0=time(NULL); static Mv mv[NT*3*8*3];
  for(int seed=s0; seed<=s1; seed++){
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+1)+P; for(int w=0;w<10;w++) rnd();
    memset(x,0,sizeof x); memset(fixd,0,sizeof fixd); memset(Tv,0,sizeof Tv); viol=0; nz=0;
    for(int id=0;id<729;id++){ vpos[id]=-1; if(Tv[id]!=tgt[id]) vadd(id); }
    for(int i=0;i<np;i++){ int t=plant[i][0],s=plant[i][1],e=plant[i][2],v=ones?1:md(plant[i][3]); int p=27*t+9*s+e; orbit_set(p,v); for(int k=0;k<orbn[p];k++){ int q=orb[p][k]; fixd[q/27][(q%27)/9][q%9]=1; } }
    int best=viol; bestvn=viol; memcpy(bestv,vlist,viol*sizeof(int)); long it; int solved=0;
    for(it=0; it<n1+n2; it++){
      if(viol==0){ solved=1; break; }
      int id=vlist[ri(viol)]; int i=id/81, j=(id/9)%9, k=id%9; int m=0;
      for(int t=0;t<NT;t++){ int ent[3]={i,j,k};
        for(int s=0;s<3;s++){ int e=ent[s]; if(fixd[t][s][e]) continue; int cur=x[t][s][e]; int p=27*t+9*s+e;
          for(int v=0;v<P;v++){ if(v==cur) continue; if(orbit_nz_after(p,v)>cap) continue;
            int before=viol; orbit_set(p,v); int after=viol; int bad=0; if(maxshape && cur==0) for(int q2=0;q2<orbn[p];q2++){ int q=orb[p][q2]; if(fcnt(q/27,(q%27)/9)>maxshape) bad=1; } orbit_set(p,cur); if(bad) continue;
            int b=after>before?after-before:0, mk=before>after?before-after:0; mv[m++]=(Mv){p,(int8_t)v,b,mk}; } } }
      if(!m) continue;
      int pick=0;
      if(it<n1){ if(ru()<0.2) pick=ri(m);
        else { int bs=-(1<<30),cnt=0; for(int a=0;a<m;a++){ int sc=mv[a].mk-mv[a].brk; if(sc>bs){ bs=sc; cnt=1; pick=a; } else if(sc==bs && ri(++cnt)==0) pick=a; } } }
      else { double w[NT*3*8*3], tot=0; for(int a=0;a<m;a++){ w[a]=exp(-(mv[a].brk-mv[a].mk)/T); tot+=w[a]; }
        double r=ru()*tot; for(pick=0;pick<m-1;pick++){ r-=w[pick]; if(r<=0) break; } }
      orbit_set(mv[pick].p,mv[pick].v);
      if(viol<best){ best=viol; bestvn=viol; memcpy(bestv,vlist,viol*sizeof(int)); }
    }
    if(solved){ hits++; char fn[512]; snprintf(fn,sizeof fn,"%s/walk6_p%d_cap%d_seed%d_nz%d.txt",out,P,cap,seed,nz); FILE*o=fopen(fn,"w");
      int rank=0; for(int t=0;t<NT;t++){ int ok=1; for(int s=0;s<3;s++){ int z=1; for(int e=0;e<9;e++) if(x[t][s][e]) z=0; if(z) ok=0; } rank+=ok; }
      fprintf(o,"%d\n",NT); for(int t=0;t<NT;t++){ for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v=x[t][s][e]; fprintf(o,"%d ",v>P/2?v-P:v);} fprintf(o,"\n"); } fclose(o);
      printf("[%lds] seed %d: SOLVED at iteration %ld, nonzeros %d, nonempty terms %d -> %s\n",(long)difftime(time(NULL),t0),seed,it,nz,rank,fn); fflush(stdout); }
    else if((seed-s0)%20==0){ printf("[%lds] seed %d: best residual %d violated identities\n",(long)difftime(time(NULL),t0),seed,best); if(getenv("DUMP")){ printf("best residual cells %d:",bestvn); for(int a=0;a<bestvn;a++){ int id=bestv[a]; printf(" (%d,%d,%d)",id/81,(id/9)%9,id%9);} printf("\n"); char dn[512]; snprintf(dn,sizeof dn,"%s/dump_seed%d.txt",out,seed); FILE*o=fopen(dn,"w"); fprintf(o,"%d\n",NT); for(int t=0;t<NT;t++){ for(int s=0;s<3;s++)for(int e=0;e<9;e++){ int v=x[t][s][e]; fprintf(o,"%d ",v>P/2?v-P:v);} fprintf(o,"\n"); } fclose(o); } fflush(stdout); }
  }
  printf("done: p=%d seeds %d..%d, hits %d\n",P,s0,s1,hits); return 0; }
