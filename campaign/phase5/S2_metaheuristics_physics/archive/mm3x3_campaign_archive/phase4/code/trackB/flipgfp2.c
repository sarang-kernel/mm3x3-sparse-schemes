// flipgfp2.c -- phase-4 Track B: flip-graph RANK-reduction walker over GF(p) (p prime, runtime).
// Extends flipgfp.c (Kauers-Moosbauer flips; reduction when two products share two factors up to
// scalars; plus-transition to rank home+1 when stuck) with per-start bookkeeping:
//   * reduction attempted after every move; min rank reached
//   * near-reductions: pair (i,j) with one slot proportional and another slot at Hamming distance 1
//     (after optimal rescaling) -- "one coordinate away from a reduction"
//   * distinct schemes visited: multiset hash of per-product-normalised rank-one terms
//   * excursions: plus allowed only at home rank (-> home+1); if no return to <= home within EXC
//     moves the state is reverted to the last home-rank snapshot (failed excursion)
//   * every start's end state is written to the JSONL record (for independent verification);
//     internal 729-identity check every CHECK_EVERY moves and at the end of every start
//   * any state with rank <= target: internal check, save file, record, exit code 42
// Usage: flipgfp2 P startlist outdir out.jsonl S plateau exc target seed_lo seed_hi
//   startlist: repeated blocks "name\n n\n n rows of 27 ints"   (u[9] v[9] w[9]; u idx 3*row+col of A,
//   v idx 3*row+col of B, w idx 3*col+row of C -- hill / flipgf3 convention)
//   env SCRAMBLE=N : gate (b) mode -- one plus move then N flips without reduction before the walk
//   env CHECK=1    : verify the 729 identities after EVERY move (slow; gate (c))
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MAXT 40
typedef struct { int n; int8_t f[MAXT][3][9]; } S;
static int P; static int INV[32]; static int8_t MUL[32][32]; static int8_t ADD[32][32]; static int8_t SUB[32][32];
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); }
static inline int mp(int a){ a%=P; return a<0?a+P:a; }
static int8_t TG[729];
static long NFLIP=0, NRED=0, NPLUS=0;
static int violations(const S*s){ int bad=0;
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ long sum=0;
    for(int t=0;t<s->n;t++) sum+=s->f[t][0][i]*s->f[t][1][j]*s->f[t][2][k];
    if(mp((int)(sum%P))!=TG[81*i+9*j+k]) bad++; }
  return bad; }
static inline int prop(const int8_t*a,const int8_t*b){ int c=0;
  for(int e=0;e<9;e++){ if(!b[e]){ if(a[e]) return 0; continue; } if(!a[e]) return 0;
    int cc=MUL[(int)a[e]][INV[(int)b[e]]]; if(!c) c=cc; else if(cc!=c) return 0; }
  return c; }
// 1 if exists c in 1..P-1 with hamming(a, c*b) == 1
static int ham1(const int8_t*a,const int8_t*b){
  for(int c=1;c<P;c++){ int d=0; for(int e=0;e<9;e++){ if(a[e]!=MUL[c][(int)b[e]]){ if(++d>1) break; } } if(d==1) return 1; }
  return 0; }
static int8_t DIRTY[MAXT];
static void del(S*s,int t){ s->n--; if(t!=s->n){ memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); DIRTY[t]=DIRTY[s->n]; } DIRTY[s->n]=0; }
static int iszero(const int8_t*v){ for(int e=0;e<9;e++) if(v[e]) return 0; return 1; }
// reduce: only pairs containing a DIRTY product can be reducible (invariant: no reducible pair after reduce)
static int reduce(S*s){ int removed=0, again=1;
  while(again){ again=0;
    for(int i=0;i<s->n && !again;i++){ if(!DIRTY[i]) continue;
      for(int j=0;j<s->n && !again;j++){ if(j==i) continue; for(int k=0;k<3;k++){
        int k1=(k+1)%3,k2=(k+2)%3; int c1=prop(s->f[i][k1],s->f[j][k1]); if(!c1) continue;
        int c2=prop(s->f[i][k2],s->f[j][k2]); if(!c2) continue;
        int c12=MUL[c1][c2];
        for(int e=0;e<9;e++) s->f[j][k][e]=ADD[(int)s->f[j][k][e]][MUL[c12][(int)s->f[i][k][e]]];
        int jz=iszero(s->f[j][k]); DIRTY[j]=1;
        del(s,i); removed++; NRED++;
        if(jz){ int jj=(j==s->n)?i:j; del(s,jj); removed++; }
        again=1; break; } }
      if(!again) DIRTY[i]=0; } }
  return removed; }
static int reduce_full(S*s){ for(int t=0;t<s->n;t++) DIRTY[t]=1; return reduce(s); }
static long NEAR_LAST=0;   // near-reduction pairs in the state examined by the last flip() call
// flip on a uniformly chosen ordered pair (i,j,k) with f[i][k] = c f[j][k]; also counts near-reductions
static uint32_t KEY[MAXT][3]; static int FV[MAXT][3];
static inline void keys(const S*s){
  for(int t=0;t<s->n;t++) for(int k=0;k<3;k++){ const int8_t*v=s->f[t][k]; int c=0,fv=0; uint32_t code=0;
    for(int e=0;e<9;e++){ if(!c && v[e]){ fv=v[e]; c=INV[fv]; } code=code*(uint32_t)P+(uint32_t)MUL[c][(int)v[e]]; }
    KEY[t][k]=code; FV[t][k]=fv; } }
static int flip(S*s){
  static int ci[MAXT*MAXT*3], cj[MAXT*MAXT*3], ck[MAXT*MAXT*3], cc[MAXT*MAXT*3]; int m=0; long near=0;
  keys(s);
  for(int i=0;i<s->n;i++) for(int j=i+1;j<s->n;j++) for(int k=0;k<3;k++){
    if(KEY[i][k]!=KEY[j][k]) continue;
    int c=MUL[FV[i][k]][INV[FV[j][k]]];
    { ci[m]=i; cj[m]=j; ck[m]=k; cc[m]=c; m++;
      ci[m]=j; cj[m]=i; ck[m]=k; cc[m]=INV[c]; m++;
      int k1=(k+1)%3,k2=(k+2)%3;
      if(ham1(s->f[i][k1],s->f[j][k1]) || ham1(s->f[i][k2],s->f[j][k2])) near++; } }
  NEAR_LAST=near;
  if(!m) return 0;
  int x=ri(m), i=ci[x], j=cj[x], k=ck[x], c=cc[x];
  int p=(k+1)%3,q=(k+2)%3; if(rnd()&1){ int t=p;p=q;q=t; }
  int L=1+ri(P-1);
  memcpy(s->f[i][k],s->f[j][k],9);
  int8_t yi[9]; memcpy(yi,s->f[i][q],9);
  for(int e=0;e<9;e++) s->f[i][p][e]=ADD[MUL[c][(int)s->f[i][p][e]]][MUL[L][(int)s->f[j][p][e]]];
  for(int e=0;e<9;e++) s->f[j][q][e]=SUB[(int)s->f[j][q][e]][MUL[L][(int)yi[e]]];
  DIRTY[i]=1; DIRTY[j]=1;
  int iz=iszero(s->f[i][p]), jz=iszero(s->f[j][q]);
  if(iz && jz){ int a=i>j?i:j, b=i>j?j:i; del(s,a); del(s,b); }
  else if(iz) del(s,i); else if(jz) del(s,j);
  NFLIP++; return 1; }
static int plus(S*s){ if(s->n>=MAXT) return 0; int i=ri(s->n), j=ri(s->n); if(i==j) return 0; NPLUS++;
  int8_t a[9],b[9],c[9],a2[9],b2[9],c2[9];
  memcpy(a,s->f[i][0],9); memcpy(b,s->f[i][1],9); memcpy(c,s->f[i][2],9);
  memcpy(a2,s->f[j][0],9); memcpy(b2,s->f[j][1],9); memcpy(c2,s->f[j][2],9);
  int n=s->n;
  for(int e=0;e<9;e++) s->f[i][0][e]=(int8_t)mp(a[e]-a2[e]);
  memcpy(s->f[j][0],a2,9); for(int e=0;e<9;e++) s->f[j][1][e]=(int8_t)mp(b[e]-b2[e]); memcpy(s->f[j][2],c,9);
  memcpy(s->f[n][0],a2,9); memcpy(s->f[n][1],b2,9); for(int e=0;e<9;e++) s->f[n][2][e]=(int8_t)mp(c[e]+c2[e]);
  s->n=n+1; DIRTY[i]=DIRTY[j]=DIRTY[n]=1;
  for(int t=s->n-1;t>=0;t--) if(iszero(s->f[t][0])||iszero(s->f[t][1])||iszero(s->f[t][2])) del(s,t);
  return 1; }
// ---- multiset hash of normalised products ----
static inline uint64_t mix64(uint64_t z){ z+=0x9E3779B97F4A7C15ULL; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31); }
static uint64_t shash(const S*s){ uint64_t H=0;
  for(int t=0;t<s->n;t++){ int c1=0,c2=0; const int8_t*u=s->f[t][0],*v=s->f[t][1],*w=s->f[t][2];
    for(int e=0;e<9;e++) if(u[e]){ c1=INV[u[e]]; break; }
    for(int e=0;e<9;e++) if(v[e]){ c2=INV[v[e]]; break; }
    int cw=MUL[INV[c1]][INV[c2]];
    uint64_t h=1469598103934665603ULL;
    for(int e=0;e<9;e++){ h^=(uint64_t)MUL[c1][(int)u[e]]; h*=1099511628211ULL; }
    for(int e=0;e<9;e++){ h^=(uint64_t)MUL[c2][(int)v[e]]; h*=1099511628211ULL; }
    for(int e=0;e<9;e++){ h^=(uint64_t)MUL[cw][(int)w[e]]; h*=1099511628211ULL; }
    H+=mix64(h); }
  return mix64(H^(uint64_t)s->n); }
static uint64_t *HT; static uint64_t HCAP, HMASK; static long HCOUNT;
static int hinsert(uint64_t h){ if(!h) h=1; uint64_t i=h&HMASK;
  while(HT[i]){ if(HT[i]==h) return 0; i=(i+1)&HMASK; }
  if((uint64_t)HCOUNT*2>HCAP) return 0; // table saturated: stop counting (recorded via HSAT)
  HT[i]=h; HCOUNT++; return 1; }
static void save(const S*s,const char*dir,const char*name,int seed,long step,char*fn,size_t fnsz){
  snprintf(fn,fnsz,"%s/HIT_gf%d_r%d_%s_seed%d_step%ld.txt",dir,P,s->n,name,seed,step); FILE*o=fopen(fn,"w");
  fprintf(o,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v=s->f[t][k][e]; fprintf(o," %d", v>P/2? v-P: v); } fprintf(o,"\n"); }
  fclose(o); }
static void sanitize(char*s){ for(;*s;s++) if(*s=='/'||*s=='\\'||*s==':') *s='_'; }
static void fwd(char*s){ for(;*s;s++) if(*s=='\\') *s='/'; }
int main(int argc,char**argv){
  if(argc<11){ fprintf(stderr,"usage: flipgfp2 P startlist outdir out.jsonl S plateau exc target seed_lo seed_hi\n"); return 1; }
  P=atoi(argv[1]); for(int a=1;a<P;a++) for(int b=1;b<P;b++) if(a*b%P==1) INV[a]=b;
  for(int a=0;a<P;a++) for(int b=0;b<P;b++){ MUL[a][b]=(int8_t)((a*b)%P); ADD[a][b]=(int8_t)((a+b)%P); SUB[a][b]=(int8_t)mp(a-b); }
  const char*out=argv[3]; const char*logfn=argv[4]; long SB=atol(argv[5]); long plateau=atol(argv[6]); long EXC=atol(argv[7]);
  int target=atoi(argv[8]); int s0=atoi(argv[9]), s1=atoi(argv[10]);
  long scr=getenv("SCRAMBLE")?atol(getenv("SCRAMBLE")):0; int chk=getenv("CHECK")?atoi(getenv("CHECK")):0;
  long CHECK_EVERY=100000;
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,cc=k/3,cr=k%3; TG[81*i+9*j+k]=(ac==br&&cr==ar&&cc==bc); }
  HCAP=1; while(HCAP<(uint64_t)(4*SB)) HCAP<<=1; if(HCAP<(1<<16)) HCAP=1<<16; if(HCAP>(1ULL<<25)) HCAP=1ULL<<25; HMASK=HCAP-1;
  HT=(uint64_t*)malloc(HCAP*sizeof(uint64_t)); if(!HT){ fprintf(stderr,"oom\n"); return 1; }
  FILE*f=fopen(argv[2],"r"); if(!f){ fprintf(stderr,"bad startlist\n"); return 1; }
  FILE*lg=fopen(logfn,"a"); if(!lg){ fprintf(stderr,"bad log\n"); return 1; }
  char name[256]; S st; int nstarts=0;
  while(fscanf(f,"%255s",name)==1){
    if(fscanf(f,"%d",&st.n)!=1 || st.n>MAXT){ fprintf(stderr,"bad block %s\n",name); return 1; }
    for(int t=0;t<st.n;t++) for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v; if(fscanf(f,"%d",&v)!=1){ fprintf(stderr,"bad block %s\n",name); return 1; } st.f[t][k][e]=(int8_t)mp(v); }
    sanitize(name); nstarts++;
    if(violations(&st)){ fprintf(lg,"{\"name\":\"%s\",\"p\":%d,\"status\":\"ERROR\",\"msg\":\"start invalid mod p\"}\n",name,P); fflush(lg); continue; }
    for(int seed=s0; seed<=s1; seed++){
      clock_t c0=clock();
      rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+7)+(uint64_t)nstarts*0xD1B54A32D192ED03ULL; for(int w=0;w<20;w++) rnd();
      S s=st; NFLIP=NRED=NPLUS=0;
      int scr_ok=1;
      if(scr){ if(!getenv("NOPLUS")){ int n0=s.n; while(s.n==n0) plus(&s); } for(long q=0;q<scr;q++) flip(&s); if(violations(&s)) scr_ok=0; }
      int start_rank=s.n;
      memset(DIRTY,0,sizeof DIRTY); reduce_full(&s);
      int home=s.n, best=s.n; S snap=s; long since=0, excs=0, nexc=0, nexc_ok=0, nexc_fail=0, nred_events=0, nstuck=0;
      long near_total=0, near_steps=0, near_states=0, near_max=0, steps_at_home=0, steps_above=0, hsat=0;
      memset(HT,0,HCAP*sizeof(uint64_t)); HCOUNT=0; long distinct_home=0, distinct_all=0;
      { uint64_t h=shash(&s); if(hinsert(h)){ distinct_all++; if(s.n==home) distinct_home++; } }
      int hit=0, bug=0; char hitfn[600]=""; long step=0; long hit_step=-1;
      if(s.n<=target){ hit=1; hit_step=0; if(violations(&s)) bug=1; else { save(&s,out,name,seed,0,hitfn,sizeof hitfn); fwd(hitfn); } }
      for(step=0; step<SB && !hit && !bug; step++){
        int moved;
        if(s.n==home){
          steps_at_home++;
          if(since>=plateau){ if(plus(&s)){ nexc++; excs=0; since=0; if(reduce(&s)) nred_events++; if(s.n<=home){ nexc_ok++; if(s.n<home){ home=s.n; if(home<best) best=home; } snap=s; } } else { since++; } continue; }
          moved=flip(&s);
          if(!moved){ nstuck++; if(plus(&s)){ nexc++; excs=0; since=0; if(reduce(&s)) nred_events++; if(s.n<=home){ nexc_ok++; if(s.n<home){ home=s.n; if(home<best) best=home; } snap=s; } } continue; }
          near_total+=NEAR_LAST; if(NEAR_LAST){ near_steps++; if(NEAR_LAST>near_max) near_max=NEAR_LAST; }
          int r=reduce(&s); if(r) nred_events++;
          if(s.n<home){ home=s.n; if(home<best) best=home; since=0; }
          else since++;
          if(s.n==home) snap=s;
        } else { // excursion at rank home+1
          steps_above++; excs++;
          moved=flip(&s);
          if(moved){ near_total+=NEAR_LAST; if(NEAR_LAST){ near_steps++; if(NEAR_LAST>near_max) near_max=NEAR_LAST; } int r=reduce(&s); if(r) nred_events++; }
          if(s.n<=home){ nexc_ok++; if(s.n<home){ home=s.n; if(home<best) best=home; } since=0; snap=s; }
          else if(!moved || excs>=EXC){ s=snap; memset(DIRTY,0,sizeof DIRTY); nexc_fail++; since=0; }
        }
        { uint64_t h=shash(&s); int nw=hinsert(h); if(nw){ distinct_all++; if(s.n==home) distinct_home++; if(NEAR_LAST && moved) near_states++; } else if((uint64_t)HCOUNT*2>HCAP) hsat=1; }
        if(chk || (step%CHECK_EVERY)==CHECK_EVERY-1){ if(violations(&s)){ bug=1; break; } }
        if(s.n<=target){ if(violations(&s)){ bug=1; break; } hit=1; hit_step=step+1; save(&s,out,name,seed,step+1,hitfn,sizeof hitfn); fwd(hitfn); break; }
      }
      int vend=violations(&s);
      double wall=(double)(clock()-c0)/CLOCKS_PER_SEC;
      fprintf(lg,"{\"name\":\"%s\",\"p\":%d,\"seed\":%d,\"S\":%ld,\"plateau\":%ld,\"exc\":%ld,\"status\":\"%s\",\"start_rank\":%d,\"min_rank\":%d,\"end_rank\":%d,"
        "\"steps\":%ld,\"flips\":%ld,\"red\":%ld,\"red_events\":%ld,\"plus\":%ld,\"nexc\":%ld,\"nexc_ok\":%ld,\"nexc_fail\":%ld,\"stuck\":%ld,"
        "\"steps_home\":%ld,\"steps_above\":%ld,\"near_total\":%ld,\"near_steps\":%ld,\"near_states\":%ld,\"near_max\":%ld,"
        "\"distinct_home\":%ld,\"distinct_all\":%ld,\"hsat\":%ld,\"scramble\":%ld,\"scr_ok\":%d,\"valid_end\":%d,\"hit_step\":%ld,\"hit_file\":\"%s\",\"wall\":%.3f,\"end\":\"",
        name,P,seed,SB,plateau,EXC, bug?"BUG":(hit?"HIT":"DONE"), start_rank,best,s.n, step,NFLIP,NRED,nred_events,NPLUS,nexc,nexc_ok,nexc_fail,nstuck,
        steps_at_home,steps_above,near_total,near_steps,near_states,near_max, distinct_home,distinct_all,hsat,scr,scr_ok,vend==0,hit_step,hitfn,wall);
      for(int t=0;t<s.n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++) fputc('0'+s.f[t][k][e],lg); if(t<s.n-1) fputc(';',lg); }
      fprintf(lg,"\"}\n"); fflush(lg);
      if(bug){ fprintf(stderr,"BUG: invalid state, %s seed %d\n",name,seed); fclose(lg); return 3; }
      if(hit){ fprintf(stderr,"HIT rank %d: %s\n",s.n,hitfn); if(!getenv("NOEXIT")){ fclose(lg); return 42; } }
    }
    { FILE*sp=fopen("STOP","r"); if(sp){ fclose(sp); fprintf(stderr,"STOP seen\n"); break; } }
  }
  fclose(lg); fclose(f); return 0; }
