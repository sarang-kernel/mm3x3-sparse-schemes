// flipgfp.c -- flip-graph RANK search over GF(p), p prime (runtime). Every state is a valid scheme mod p.
// Moves (Kauers-Moosbauer):
//   flip   a(x)b(x)c + (l a)(x)b'(x)c'  ->  a(x)(b + m l b')(x)c + a(x)b'(x)... (rank unchanged; see code)
//   reduce two terms sharing two factors up to scalars merge (rank -1 or -2)
//   plus   a(x)b(x)c + a'(x)b'(x)c' -> (a-a')(x)b(x)c + a'(x)(b-b')(x)c + a'(x)b'(x)(c+c')   (rank +1), used on plateaus
// Usage: flipgfp P start.txt outdir seed_from seed_to target max_steps plateau
//   start.txt: n then n rows of 27 integers (any integers; reduced mod P).  Saves every scheme reaching rank <= target.
// Convention matches the hill / flipgf3: u index 3*row+col of A, v of B, w index 3*col+row of C.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MAXT 40
typedef struct { int n; int8_t f[MAXT][3][9]; } S;
static int P; static int INV[32];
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
// c in 1..P-1 with a == c*b (both nonzero), else 0
static int prop(const int8_t*a,const int8_t*b){ int c=0;
  for(int e=0;e<9;e++){ if(!b[e]){ if(a[e]) return 0; continue; } if(!a[e]) return 0;
    int cc=mp(a[e]*INV[b[e]]); if(!c) c=cc; else if(cc!=c) return 0; }
  return c; }
static void del(S*s,int t){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); }
static int iszero(const int8_t*v){ for(int e=0;e<9;e++) if(v[e]) return 0; return 1; }
static int reduce(S*s){ int removed=0, again=1;
  while(again){ again=0;
    for(int i=0;i<s->n && !again;i++) for(int j=i+1;j<s->n && !again;j++) for(int k=0;k<3;k++){
      int k1=(k+1)%3,k2=(k+2)%3; int c1=prop(s->f[i][k1],s->f[j][k1]); if(!c1) continue;
      int c2=prop(s->f[i][k2],s->f[j][k2]); if(!c2) continue;
      // term i = (c1 b1)(c2 b2) x_i = b1 b2 (c1 c2 x_i): add into j's k-factor
      for(int e=0;e<9;e++) s->f[j][k][e]=(int8_t)mp(s->f[j][k][e]+c1*c2*s->f[i][k][e]);
      int jz=iszero(s->f[j][k]);
      del(s,i); removed++; NRED++;
      if(jz){ int jj=(j==s->n)?i:j; del(s,jj); removed++; }
      again=1; break; } }
  return removed; }
// flip on a uniformly chosen pair (i,j,k) with f[i][k] = c f[j][k]:
//   term_i = (c a)(x) x_i(x) y_i  = a (x) (c x_i) (x) y_i ; term_j = a (x) x_j (x) y_j
//   -> a(x)(c x_i + L x_j)(x) y_i  +  a(x) x_j (x)(y_j - L y_i)      (sum unchanged)
static int flip(S*s){
  static int ci[MAXT*MAXT*3], cj[MAXT*MAXT*3], ck[MAXT*MAXT*3], cc[MAXT*MAXT*3]; int m=0;
  for(int i=0;i<s->n;i++) for(int j=0;j<s->n;j++) if(i!=j) for(int k=0;k<3;k++){
    int c=prop(s->f[i][k],s->f[j][k]); if(c){ ci[m]=i; cj[m]=j; ck[m]=k; cc[m]=c; m++; } }
  if(!m) return 0;
  int x=ri(m), i=ci[x], j=cj[x], k=ck[x], c=cc[x];
  int p=(k+1)%3,q=(k+2)%3; if(rnd()&1){ int t=p;p=q;q=t; }
  int L=1+ri(P-1);
  memcpy(s->f[i][k],s->f[j][k],9);
  int8_t yi[9]; memcpy(yi,s->f[i][q],9);
  for(int e=0;e<9;e++) s->f[i][p][e]=(int8_t)mp(c*s->f[i][p][e]+L*s->f[j][p][e]);
  for(int e=0;e<9;e++) s->f[j][q][e]=(int8_t)mp(s->f[j][q][e]-L*yi[e]);
  int iz=iszero(s->f[i][p]), jz=iszero(s->f[j][q]);
  if(iz && jz){ int a=i>j?i:j, b=i>j?j:i; del(s,a); del(s,b); }
  else if(iz) del(s,i); else if(jz) del(s,j);
  NFLIP++; return 1; }
static void plus(S*s){ if(s->n>=MAXT) return; int i=ri(s->n), j=ri(s->n); if(i==j) return; NPLUS++;
  int8_t a[9],b[9],c[9],a2[9],b2[9],c2[9];
  memcpy(a,s->f[i][0],9); memcpy(b,s->f[i][1],9); memcpy(c,s->f[i][2],9);
  memcpy(a2,s->f[j][0],9); memcpy(b2,s->f[j][1],9); memcpy(c2,s->f[j][2],9);
  int n=s->n;
  for(int e=0;e<9;e++) s->f[i][0][e]=(int8_t)mp(a[e]-a2[e]);
  memcpy(s->f[j][0],a2,9); for(int e=0;e<9;e++) s->f[j][1][e]=(int8_t)mp(b[e]-b2[e]); memcpy(s->f[j][2],c,9);
  memcpy(s->f[n][0],a2,9); memcpy(s->f[n][1],b2,9); for(int e=0;e<9;e++) s->f[n][2][e]=(int8_t)mp(c[e]+c2[e]);
  s->n=n+1;
  for(int t=s->n-1;t>=0;t--) if(iszero(s->f[t][0])||iszero(s->f[t][1])||iszero(s->f[t][2])) del(s,t); }
static void save(const S*s,const char*dir,int seed,long step){
  char fn[512]; snprintf(fn,sizeof fn,"%s/gf%d_r%d_seed%d_step%ld.txt",dir,P,s->n,seed,step); FILE*o=fopen(fn,"w");
  fprintf(o,"%d\n",s->n); for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v=s->f[t][k][e]; fprintf(o," %d", v>P/2? v-P: v); } fprintf(o,"\n"); }
  fclose(o); }
int main(int argc,char**argv){
  if(argc<9){ fprintf(stderr,"usage: flipgfp P start.txt outdir s0 s1 target max_steps plateau\n"); return 1; }
  P=atoi(argv[1]); for(int a=1;a<P;a++) for(int b=1;b<P;b++) if(a*b%P==1) INV[a]=b;
  const char*out=argv[3]; int s0=atoi(argv[4]), s1=atoi(argv[5]), target=atoi(argv[6]); long maxs=atol(argv[7]), plateau=atol(argv[8]);
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,cc=k/3,cr=k%3; TG[81*i+9*j+k]=(ac==br&&cr==ar&&cc==bc); }
  S st; FILE*f=fopen(argv[2],"r"); if(!f||fscanf(f,"%d",&st.n)!=1){ fprintf(stderr,"bad start\n"); return 1; }
  for(int t=0;t<st.n;t++) for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v; if(fscanf(f,"%d",&v)!=1){ fprintf(stderr,"bad start\n"); return 1; } st.f[t][k][e]=(int8_t)mp(v); }
  fclose(f);
  if(violations(&st)){ fprintf(stderr,"start scheme invalid mod %d\n",P); return 2; }
  time_t t0=time(NULL);
  for(int seed=s0; seed<=s1; seed++){
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+7); for(int w=0;w<20;w++) rnd();
    S s=st;
    { const char*sc=getenv("SCRAMBLE"); long ns=sc?atol(sc):0;   // calibration: one plus, then ns flips without reduction
      if(ns){ int n0=s.n; while(s.n==n0) plus(&s); for(long q=0;q<ns;q++) flip(&s);
        if(violations(&s)){ printf("seed %d: INVALID after scramble (bug)\n",seed); return 3; } } }
    reduce(&s); int best=s.n; long since=0, step; int hit=0;
    printf("seed %d: start rank %d\n",seed,s.n);
    for(step=0; step<maxs; step++){
      if(!flip(&s)) { plus(&s); since=0; continue; }
      reduce(&s);
      if(s.n<best){ best=s.n; since=0;
        if(violations(&s)){ printf("seed %d: INVALID state at step %ld (bug)\n",seed,step); return 3; }
        if(s.n<=target){ save(&s,out,seed,step); hit=1; break; } }
      else if(++since>plateau && s.n<=best+1){ plus(&s); since=0; }
      if(step%1000000==0 && violations(&s)){ printf("seed %d: INVALID state at step %ld (bug)\n",seed,step); return 3; }
    }
    printf("[%lds] seed %d: best rank %d %s after %ld steps | flips %ld red %ld plus %ld\n",(long)(time(NULL)-t0),seed,best,hit?"HIT":"no",step,NFLIP,NRED,NPLUS);
    fflush(stdout);
  }
  return 0; }
