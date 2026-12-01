/* bfsp.c - exhaustive BFS of the rank-r flip + reduction component of a <3,3,3> scheme over F_p (p prime <= 31),
   under a support cap.  Every enumerated flip (all ordered pairs sharing a factor up to scalar, both orientations,
   all lambda in F_p^*) is applied; reductions (two products sharing two factors up to scalar) are applied greedily;
   states whose rank drops are reported and saved, not enqueued.  States are hashed after per-product normalisation
   (first nonzero of u and v scaled to 1) and sorting, so rescaled / reordered copies are identified.
   Hill convention: u index 3*row+col of A, v of B, w index 3*col+row of C (T[3x+y,3y+z,3z+x]=1).
   Usage: bfsp p start.txt outdir CAP MAXS DUMPSUP
     start.txt : first line rank, then one product per line, 27 integers (any representatives; reduced mod p)
     DUMPSUP   : every state with support <= DUMPSUP is appended to outdir/dump.txt
   Env: HBITS (hash table bits, default 24).                                                                  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MAXT 24
typedef struct { int n; uint8_t f[MAXT][3][9]; } S;
static int P=3, INV[32];
static int TG[729];
static int nzv(const uint8_t*v){ int c=0; for(int e=0;e<9;e++) c+=(v[e]!=0); return c; }
static int support(const S*s){ int c=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) c+=nzv(s->f[t][k]); return c; }
static int violations(const S*s){ int v=0; for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++){ int acc=0;
  for(int t=0;t<s->n;t++) acc=(acc+s->f[t][0][i]*s->f[t][1][j]*s->f[t][2][k])%P; if(acc!=TG[i*81+j*9+k]) v++; } return v; }
static int load(const char*fn,S*s){ FILE*f=fopen(fn,"r"); if(!f) return 0; int r; if(fscanf(f,"%d",&r)!=1){ fclose(f); return 0; }
  s->n=r; for(int t=0;t<r;t++) for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int x; if(fscanf(f,"%d",&x)!=1){ fclose(f); return 0; } x%=P; if(x<0) x+=P; s->f[t][k][e]=(uint8_t)x; }
  fclose(f); return 1; }
static void save(FILE*f,const S*s){ fprintf(f,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int x=s->f[t][k][e]; if(x>P/2) x-=P; fprintf(f,"%d ",x);} fprintf(f,"\n"); } fflush(f); }
/* b == mu*a (both nonzero, same pattern)? returns mu or 0 */
static int ratio(const uint8_t*a,const uint8_t*b){ int mu=0; for(int e=0;e<9;e++){ if((a[e]==0)!=(b[e]==0)) return 0; if(a[e]){ int m=b[e]*INV[a[e]]%P; if(!mu) mu=m; else if(m!=mu) return 0; } } return mu; }
static void normprod(const uint8_t in[3][9], uint8_t out[3][9]){ int a=0,b=0; for(int e=0;e<9;e++) if(in[0][e]){ a=in[0][e]; break; } for(int e=0;e<9;e++) if(in[1][e]){ b=in[1][e]; break; }
  int ai=INV[a], bi=INV[b], ab=a*b%P; for(int e=0;e<9;e++){ out[0][e]=in[0][e]*ai%P; out[1][e]=in[1][e]*bi%P; out[2][e]=in[2][e]*ab%P; } }
static int cmp27(const void*x,const void*y){ return memcmp(x,y,27); }
static uint64_t shash(const S*s){ uint8_t N[MAXT][3][9]; for(int t=0;t<s->n;t++) normprod(s->f[t],N[t]); qsort(N,s->n,27,cmp27);
  uint64_t h=1469598103934665603ULL; const uint8_t*b=(const uint8_t*)N; for(int i=0;i<27*s->n;i++){ h^=b[i]; h*=1099511628211ULL; } h^=h>>31; h*=0x9E3779B97F4A7C15ULL; h^=h>>29; return h|1; }
static int reduce(S*s){ int did=0; again:
  for(int t=0;t<s->n;t++) for(int u=t+1;u<s->n;u++) for(int k=0;k<3;k++){ int k1=(k+1)%3,k2=(k+2)%3; int m1=ratio(s->f[t][k1],s->f[u][k1]), m2=ratio(s->f[t][k2],s->f[u][k2]);
    if(m1&&m2){ int m=m1*m2%P; for(int e=0;e<9;e++) s->f[t][k][e]=(s->f[t][k][e]+m*s->f[u][k][e])%P; s->n--; if(u!=s->n) memcpy(s->f[u],s->f[s->n],27); did=1;
      if(!nzv(s->f[t][k])){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],27); } goto again; } }
  return did; }
static int HB=24; static uint64_t*HK;
static int hseen(uint64_t h){ uint64_t m=(1ULL<<HB)-1, i=(h>>7)&m; while(HK[i]){ if(HK[i]==h) return 1; i=(i+1)&m; } HK[i]=h; return 0; }
int main(int argc,char**argv){ if(argc<7){ fprintf(stderr,"usage: bfsp p start outdir CAP MAXS DUMPSUP\n"); return 1; }
  P=atoi(argv[1]); for(int a=1;a<P;a++) for(int b=1;b<P;b++) if(a*b%P==1) INV[a]=b;
  for(int i=0;i<9;i++) for(int j=0;j<9;j++) for(int k=0;k<9;k++) TG[i*81+j*9+k]=((i%3)==(j/3) && (j%3)==(k/3) && (k%3)==(i/3));
  S start; if(!load(argv[2],&start)){ fprintf(stderr,"cannot read start\n"); return 1; } if(violations(&start)){ fprintf(stderr,"start invalid mod %d (%d violations)\n",P,violations(&start)); return 1; }
  const char*out=argv[3]; int CAP=atoi(argv[4]); long MAXS=atol(argv[5]); int DUMP=atoi(argv[6]); if(getenv("HBITS")) HB=atoi(getenv("HBITS"));
  char fn[600]; snprintf(fn,sizeof fn,"%s/dump.txt",out); FILE*df=fopen(fn,"w"); if(!df){ fprintf(stderr,"cannot open dump\n"); return 1; }
  HK=calloc(1ULL<<HB,8); S*Q=malloc(sizeof(S)*MAXS); if(!HK||!Q){ fprintf(stderr,"alloc failed\n"); return 1; }
  int target=start.n; long head=0,tail=0,edges=0,overcap=0,rankhits=0; long hist[800]={0}; int minsup=999; time_t t0=time(NULL);
  Q[tail++]=start; hseen(shash(&start)); { int s0=support(&start); hist[s0]++; minsup=s0; if(s0<=DUMP) save(df,&start); }
  while(head<tail){ S s=Q[head]; int n=s.n;
    for(int t=0;t<n;t++) for(int u=0;u<n;u++) if(t!=u) for(int k=0;k<3;k++){ int mu=ratio(s.f[t][k],s.f[u][k]); if(!mu) continue;   /* f[u][k] = mu f[t][k] */
      for(int sw=0;sw<2;sw++){ int k1=(k+1)%3,k2=(k+2)%3; if(sw){ int x=k1; k1=k2; k2=x; }
        for(int L=1;L<P;L++){ S c=s; int Lm=L*mu%P;
          for(int e=0;e<9;e++){ c.f[t][k1][e]=(c.f[t][k1][e]+Lm*s.f[u][k1][e])%P; c.f[u][k2][e]=(c.f[u][k2][e]+(P-L)*s.f[t][k2][e])%P; }
          if(!nzv(c.f[t][k1])){ c.n--; if(t!=c.n) memcpy(c.f[t],c.f[c.n],27); } else if(!nzv(c.f[u][k2])){ c.n--; if(u!=c.n) memcpy(c.f[u],c.f[c.n],27); }
          reduce(&c);
          if(c.n<target){ rankhits++; if(rankhits<=5){ char hf[600]; snprintf(hf,sizeof hf,"%s/RANK%d_%ld.txt",out,c.n,rankhits); FILE*rf=fopen(hf,"w"); if(rf){ save(rf,&c); fclose(rf);} printf("!!! RANK %d violations %d\n",c.n,violations(&c)); fflush(stdout);} continue; }
          int sup=support(&c); if(sup>CAP){ overcap++; continue; }
          edges++; if(hseen(shash(&c))) continue;
          if(tail>=MAXS){ continue; }
          Q[tail++]=c; hist[sup]++; if(sup<minsup) minsup=sup; if(sup<=DUMP) save(df,&c);
        } } }
    head++; if((head&16383)==0){ printf("  [%lds] visited %ld frontier %ld minsup %d\n",(long)difftime(time(NULL),t0),head,tail-head,minsup); fflush(stdout); } }
  printf("p %d cap %d: component %s size %ld edges %ld over-cap %ld rank-drops %ld min support %d time %lds\n",P,CAP,tail<MAXS?"CLOSED":"TRUNCATED",tail,edges,overcap,rankhits,minsup,(long)difftime(time(NULL),t0));
  printf("support histogram:"); for(int x=0;x<800;x++) if(hist[x]) printf(" %d:%ld",x,hist[x]); printf("\n"); fclose(df); return 0; }
