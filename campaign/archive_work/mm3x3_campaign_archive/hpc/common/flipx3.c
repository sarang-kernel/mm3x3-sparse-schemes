// flipx3.c = flipgf3 core (verbatim from flipgf3_tabu.c) + S2 mode-parametrised main (flipx3_main.inc)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define MAXT 40
typedef struct { int n; int8_t f[MAXT][3][9]; } S;
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int ri(int n){ return (int)(rnd()%(uint64_t)n); }
static inline double ru(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static inline int m3(int a){ a%=3; return a<0?a+3:a; }
static int8_t TG[729];
static long NFLIP=0, NFAIL=0, NRED=0, NPLUS=0, NACC=0, NREJ=0;

static uint64_t HT[1<<16]; static long HTN=0;
static uint64_t shash(const S*s){ uint64_t h=1469598103934665603ULL; uint64_t ph[MAXT]; int n=s->n;
  for(int t=0;t<n;t++){ uint64_t x=1469598103934665603ULL; for(int k=0;k<3;k++) for(int e=0;e<9;e++){ x^=(uint64_t)(s->f[t][k][e]+1); x*=1099511628211ULL; } ph[t]=x; }
  /* order-independent combination: sort */
  for(int i=1;i<n;i++){ uint64_t v=ph[i]; int j=i-1; while(j>=0 && ph[j]>v){ ph[j+1]=ph[j]; j--; } ph[j+1]=v; }
  for(int t=0;t<n;t++){ h^=ph[t]; h*=1099511628211ULL; h^=h>>29; } return h|1; }
static int seen_insert(uint64_t h){ uint64_t m=(1<<16)-1; uint64_t i=(h>>8)&m; while(HT[i]){ if(HT[i]==h) return 1; i=(i+1)&m; } if(1){ HT[i]=h; HTN++; } return 0; }

static int nzv(const int8_t*v){ int c=0; for(int e=0;e<9;e++) c+=(v[e]!=0); return c; }
static int support(const S*s){ int c=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) c+=nzv(s->f[t][k]); return c; }
// returns c in {1,2} with a == c*b (both nonzero vectors), else 0
static int prop(const int8_t*a,const int8_t*b){ int c=0;
  for(int e=0;e<9;e++){ if(!b[e]){ if(a[e]) return 0; continue; } if(!a[e]) return 0;
    int cc=m3(a[e]*b[e]);              /* b in {1,2}, b^-1 == b mod 3 */
    if(!c) c=cc; else if(cc!=c) return 0; }
  return c; }
static int violations(const S*s){ int bad=0;
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int sum=0;
    for(int t=0;t<s->n;t++) sum+=s->f[t][0][i]*s->f[t][1][j]*s->f[t][2][k];
    if(m3(sum)!=TG[81*i+9*j+k]) bad++; }
  return bad; }
static void del(S*s,int t){ s->n--; if(t!=s->n) memcpy(s->f[t],s->f[s->n],sizeof s->f[t]); }
static void scale(int8_t*v,int c){ for(int e=0;e<9;e++) v[e]=(int8_t)m3(v[e]*c); }
static int iszero(const int8_t*v){ for(int e=0;e<9;e++) if(v[e]) return 0; return 1; }
// merge any pair sharing two factors; returns number of terms removed
static int reduce(S*s){ int removed=0, again=1;
  while(again){ again=0;
    for(int i=0;i<s->n && !again;i++) for(int j=i+1;j<s->n && !again;j++) for(int k=0;k<3;k++){
      int k1=(k+1)%3,k2=(k+2)%3; int c1=prop(s->f[i][k1],s->f[j][k1]); if(!c1) continue;
      int c2=prop(s->f[i][k2],s->f[j][k2]); if(!c2) continue;
      // term i = (c1 b1)(c2 b2) x_i  -> fold scalars into its k-factor, then add into j
      int8_t x[9]; for(int e=0;e<9;e++) x[e]=(int8_t)m3(s->f[i][k][e]*c1*c2);
      for(int e=0;e<9;e++) s->f[j][k][e]=(int8_t)m3(s->f[j][k][e]+x[e]);
      int jz=iszero(s->f[j][k]);
      del(s,i); removed++; NRED++;
      if(jz){ int jj=(j==s->n)?i:j; del(s,jj); removed++; }   /* j may have been moved into slot i */
      again=1; break; } }
  return removed; }
// one flip chosen uniformly among ALL valid (i,j,k) candidates; returns 0 only if the state has none.
static int flip(S*s,int*dsup){
  static int ci[MAXT*MAXT*3], cj[MAXT*MAXT*3], ck[MAXT*MAXT*3], cc[MAXT*MAXT*3]; int m=0;
  for(int i=0;i<s->n;i++) for(int j=0;j<s->n;j++) if(i!=j) for(int k=0;k<3;k++){
    int c=prop(s->f[i][k],s->f[j][k]); if(c){ ci[m]=i; cj[m]=j; ck[m]=k; cc[m]=c; m++; } }
  if(!m){ NFAIL++; return 0; }
  int x=ri(m), i=ci[x], j=cj[x], k=ck[x], c=cc[x];
  int p=(k+1)%3,q=(k+2)%3; if(rnd()&1){ int t=p;p=q;q=t; }
  int L=1+ri(2);
  int before=nzv(s->f[i][p])+nzv(s->f[j][q]);
  memcpy(s->f[i][k],s->f[j][k],9); scale(s->f[i][p],c);
  int8_t yi[9]; memcpy(yi,s->f[i][q],9);
  for(int e=0;e<9;e++) s->f[i][p][e]=(int8_t)m3(s->f[i][p][e]+L*s->f[j][p][e]);
  for(int e=0;e<9;e++) s->f[j][q][e]=(int8_t)m3(s->f[j][q][e]-L*yi[e]);
  int after=nzv(s->f[i][p])+nzv(s->f[j][q]);
  *dsup=after-before;
  int iz=iszero(s->f[i][p]), jz=iszero(s->f[j][q]);
  if(iz||jz){
    if(iz && jz){ int a=i>j?i:j, b=i>j?j:i; *dsup-=nzv(s->f[a][0])+nzv(s->f[a][1])+nzv(s->f[a][2]);
      del(s,a); *dsup-=nzv(s->f[b][0])+nzv(s->f[b][1])+nzv(s->f[b][2]); del(s,b); }
    else { int t=iz?i:j; *dsup-=nzv(s->f[t][0])+nzv(s->f[t][1])+nzv(s->f[t][2]); del(s,t); } }
  NFLIP++; return 1; }
static void plus(S*s){ if(s->n>=MAXT) return; NPLUS++; int i=ri(s->n), j=ri(s->n); if(i==j) return;
  int8_t a[9],b[9],c[9],a2[9],b2[9],c2[9];
  memcpy(a,s->f[i][0],9); memcpy(b,s->f[i][1],9); memcpy(c,s->f[i][2],9);
  memcpy(a2,s->f[j][0],9); memcpy(b2,s->f[j][1],9); memcpy(c2,s->f[j][2],9);
  int n=s->n;
  for(int e=0;e<9;e++){ s->f[i][0][e]=(int8_t)m3(a[e]-a2[e]); }                    /* (a-a') b c      */
  memcpy(s->f[j][0],a2,9); for(int e=0;e<9;e++) s->f[j][1][e]=(int8_t)m3(b[e]-b2[e]); memcpy(s->f[j][2],c,9);  /* a'(b-b')c */
  memcpy(s->f[n][0],a2,9); memcpy(s->f[n][1],b2,9); for(int e=0;e<9;e++) s->f[n][2][e]=(int8_t)m3(c[e]+c2[e]); /* a' b'(c+c') */
  s->n=n+1;
  for(int t=s->n-1;t>=0;t--) if(iszero(s->f[t][0])||iszero(s->f[t][1])||iszero(s->f[t][2])) del(s,t); }

// ---------------- basis change (gauge) over GL3(F3) ----------------
// Substituting A -> X A Y^-1, B -> Y B Z^-1 sends AB -> X AB Z^-1. Solving for the new scheme:
//   u'[3r+c] = sum_{r',c'} u[3r'+c'] X[r'][r] Yinv[c][c']        (A index 3*row+col)
//   v'[3r+c] = sum_{r',c'} v[3r'+c'] Y[r'][r] Zinv[c][c']
//   w'[3col+row] = sum_{a,b} Xinv[row][a] Z[b][col] w[3b+a]     (C index 3*col+row)
// Single-sided moves: side 0 = X (touches u,w), side 1 = Y (u,v), side 2 = Z (v,w).
static int NG=0; static int8_t GM[11232][9], GI[11232][9];
static void mat3mul(const int8_t*a,const int8_t*b,int8_t*o){ for(int i=0;i<3;i++)for(int j=0;j<3;j++){ int s=0; for(int k=0;k<3;k++) s+=a[3*i+k]*b[3*k+j]; o[3*i+j]=(int8_t)m3(s);} }
static void init_gl3(void){ int8_t m[9], inv[9], pr[9];
  for(int code=0;code<19683;code++){ int x=code; for(int e=0;e<9;e++){ m[e]=(int8_t)(x%3); x/=3; }
    int det=m3(m[0]*(m[4]*m[8]-m[5]*m[7]) - m[1]*(m[3]*m[8]-m[5]*m[6]) + m[2]*(m[3]*m[7]-m[4]*m[6])); if(!det) continue;
    int di=det; /* det^-1 == det mod 3 */
    inv[0]=m3(di*(m[4]*m[8]-m[5]*m[7])); inv[1]=m3(-di*(m[1]*m[8]-m[2]*m[7])); inv[2]=m3(di*(m[1]*m[5]-m[2]*m[4]));
    inv[3]=m3(-di*(m[3]*m[8]-m[5]*m[6])); inv[4]=m3(di*(m[0]*m[8]-m[2]*m[6])); inv[5]=m3(-di*(m[0]*m[5]-m[2]*m[3]));
    inv[6]=m3(di*(m[3]*m[7]-m[4]*m[6])); inv[7]=m3(-di*(m[0]*m[7]-m[1]*m[6])); inv[8]=m3(di*(m[0]*m[4]-m[1]*m[3]));
    mat3mul(m,inv,pr); for(int e=0;e<9;e++) if(pr[e]!=(e%4==0)){ fprintf(stderr,"inverse bug\n"); exit(3); }
    memcpy(GM[NG],m,9); memcpy(GI[NG],inv,9); NG++; }
  if(NG!=11232){ fprintf(stderr,"GL3(F3) count %d\n",NG); exit(3); } }
static const int8_t ID3[9]={1,0,0,0,1,0,0,0,1};
// apply (X,Y,Z) to one 9-vector of role k
static void tvec(int k,const int8_t*v,int8_t*o,const int8_t*X,const int8_t*Xi,const int8_t*Y,const int8_t*Yi,const int8_t*Z,const int8_t*Zi){
  if(k==0||k==1){ const int8_t*L=(k==0)?X:Y; const int8_t*Ri=(k==0)?Yi:Zi;
    for(int r=0;r<3;r++)for(int c=0;c<3;c++){ int s=0; for(int r2=0;r2<3;r2++)for(int c2=0;c2<3;c2++) s+=v[3*r2+c2]*L[3*r2+r]*Ri[3*c+c2]; o[3*r+c]=(int8_t)m3(s);} }
  else { for(int row=0;row<3;row++)for(int col=0;col<3;col++){ int s=0; for(int a=0;a<3;a++)for(int b=0;b<3;b++) s+=Xi[3*row+a]*Z[3*b+col]*v[3*b+a]; o[3*col+row]=(int8_t)m3(s);} } }
static void apply_side(S*s,int side,int g){
  const int8_t *X=ID3,*Xi=ID3,*Y=ID3,*Yi=ID3,*Z=ID3,*Zi=ID3;
  if(side==0){ X=GM[g]; Xi=GI[g]; } else if(side==1){ Y=GM[g]; Yi=GI[g]; } else { Z=GM[g]; Zi=GI[g]; }
  for(int t=0;t<s->n;t++) for(int k=0;k<3;k++){ int8_t o[9]; tvec(k,s->f[t][k],o,X,Xi,Y,Yi,Z,Zi); memcpy(s->f[t][k],o,9); } }
// best single-sided move for 'side' (support only of the two touched roles); returns new support or -1
static int best_side(const S*s,int side,int cur,int*gbest){
  int r1 = (side==0)?0:(side==1)?0:1, r2 = (side==0)?2:(side==1)?1:2;
  int fixed=0; for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) if(k!=r1&&k!=r2) fixed+=nzv(s->f[t][k]);
  int best=cur; *gbest=-1;
  for(int g=0;g<NG;g++){
    const int8_t *X=ID3,*Xi=ID3,*Y=ID3,*Yi=ID3,*Z=ID3,*Zi=ID3;
    if(side==0){ X=GM[g]; Xi=GI[g]; } else if(side==1){ Y=GM[g]; Yi=GI[g]; } else { Z=GM[g]; Zi=GI[g]; }
    int sup=fixed;
    for(int t=0;t<s->n && sup<best;t++){ int8_t o[9];
      tvec(r1,s->f[t][r1],o,X,Xi,Y,Yi,Z,Zi); sup+=nzv(o);
      tvec(r2,s->f[t][r2],o,X,Xi,Y,Yi,Z,Zi); sup+=nzv(o); }
    if(sup<best){ best=sup; *gbest=g; } }
  return *gbest>=0 ? best : -1; }
// cyclic single-sided descent to a local minimum; returns final support
static int gauge_descent(S*s,int verbose){
  int cur=support(s); if(verbose) printf("  gauge: %d",cur);
  for(int round=0;round<50;round++){ int imp=0;
    for(int side=0;side<3;side++){ int g; int ns=best_side(s,side,cur,&g);
      if(ns>=0){ apply_side(s,side,g); cur=ns; imp=1; if(verbose) printf(" -> %d",cur); } }
    if(!imp) break; }
  if(verbose) printf("\n");
  return cur; }
static int load(const char*fn,S*s){ FILE*f=fopen(fn,"r"); if(!f) return 0; if(fscanf(f,"%d",&s->n)!=1) return 0;
  for(int t=0;t<s->n;t++) for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v; if(fscanf(f,"%d",&v)!=1) return 0; s->f[t][k][e]=(int8_t)m3(v); }
  fclose(f); return 1; }
static void save(const char*fn,const S*s){ FILE*f=fopen(fn,"w"); fprintf(f,"%d\n",s->n);
  for(int t=0;t<s->n;t++){ for(int k=0;k<3;k++) for(int e=0;e<9;e++){ int v=s->f[t][k][e]; fprintf(f,"%d ",v==2?-1:v); } fprintf(f,"\n"); }
  fclose(f); }

/* ===================== flipx3.c : phase-5 slice S2 mode-parametrised mod-3 walker =====================
   MODE env: SA (baseline Metropolis) | TA (threshold accepting) | GD (great deluge) | ILS (descent + plus-kicks)
             NOV (product-novelty reward) | HH (UCB bandit over operators) | PR (path relinking to TARGET) | NMCS (rollout search)
   WALL env: seconds; no new seed is started after WALL.  Other knobs via env, see code.                                    */
static long WALL=0; static time_t T00;
static int MODE=0; enum {M_SA,M_TA,M_GD,M_ILS,M_NOV,M_HH,M_PR,M_NMCS,M_BH};
/* ---- product novelty set (bitset 2^27 bits = 16 MB) ---- */
static uint8_t *PBITS=NULL; static long PNEW=0;
static uint64_t phash(const int8_t*u,const int8_t*v,const int8_t*w){ /* normalise first nonzero of u and v to 1, fold scalars into w */
  int cu=0,cv=0; for(int e=0;e<9;e++) if(u[e]){ cu=u[e]; break; } for(int e=0;e<9;e++) if(v[e]){ cv=v[e]; break; }
  uint64_t x=1469598103934665603ULL; for(int e=0;e<9;e++){ x^=(uint64_t)m3(u[e]*cu)+1; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ x^=(uint64_t)m3(v[e]*cv)+1; x*=1099511628211ULL; } for(int e=0;e<9;e++){ x^=(uint64_t)m3(w[e]*cu*cv)+1; x*=1099511628211ULL; }
  x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; return x; }
static int novelty(const S*s){ int c=0; for(int t=0;t<s->n;t++){ uint64_t h=phash(s->f[t][0],s->f[t][1],s->f[t][2])&((1u<<27)-1); if(!(PBITS[h>>3]&(1<<(h&7)))) c++; } return c; }
static void mark(const S*s){ for(int t=0;t<s->n;t++){ uint64_t h=phash(s->f[t][0],s->f[t][1],s->f[t][2])&((1u<<27)-1); if(!(PBITS[h>>3]&(1<<(h&7)))){ PBITS[h>>3]|=(1<<(h&7)); PNEW++; } } }
/* ---- path relinking target ---- */
static uint64_t TH[MAXT]; static int NTH=0;
static int shared(const S*s){ int c=0; for(int t=0;t<s->n;t++){ uint64_t h=phash(s->f[t][0],s->f[t][1],s->f[t][2]); for(int q=0;q<NTH;q++) if(TH[q]==h){ c++; break; } } return c; }
/* ---- plus-kick: plus then flips until reduction brings rank back; returns 1 on success (s modified), 0 and s restored on failure ---- */
static int kick(S*s,int target,int L){ S saved=*s; for(int tries=0;tries<10;tries++){ *s=saved; plus(s); reduce(s); if(s->n<=target && s->n>0) return 1;
    for(int a=0;a<L;a++){ int d; flip(s,&d); reduce(s); if(s->n<=target) return 1; } } *s=saved; return 0; }
/* ---- greedy rollout: R random flips accepting non-worsening; returns best support seen, bestS filled ---- */
static int rollout(S*s,int R,int target,S*bestS){ int sup=support(s), best=sup; *bestS=*s;
  for(int a=0;a<R;a++){ S prev=*s; int d; if(!flip(s,&d)) break; int r=reduce(s); if(s->n<target){ *bestS=*s; return -1; } int ns=r?support(s):sup+d; if(ns<=sup){ sup=ns; if(sup<best){ best=sup; *bestS=*s; } } else *s=prev; } return best; }
static void savehit(const char*out,const char*tag,int seed,S*s,time_t t0){ char fn[512]; snprintf(fn,sizeof fn,"%s/%s_r%d_s%d_seed%d.txt",out,tag,s->n,support(s),seed); save(fn,s);
  printf("[%lds] %s seed %d: rank %d support %d violations %d -> %s\n",(long)difftime(time(NULL),t0),tag,seed,s->n,support(s),violations(s),fn); fflush(stdout); }
int main(int argc,char**argv){
  if(argc<13){ fprintf(stderr,"usage: flipx3 start outdir s0 s1 target stepsA stepsB T0 T1 pplus L save_thresh\n"); return 1; }
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,wc=k/3,wr=k%3; TG[81*i+9*j+k]=(ac==br && bc==wc && wr==ar); }
  S start; if(!load(argv[1],&start)){ fprintf(stderr,"bad start\n"); return 1; }
  init_gl3();
  if(violations(&start)){ fprintf(stderr,"start scheme invalid mod 3 (%d)\n",violations(&start)); return 1; }
  const char*out=argv[2]; int s0=atoi(argv[3]), s1=atoi(argv[4]), target=atoi(argv[5]);
  long stepsA=atol(argv[6]), stepsB=atol(argv[7]); double T0=atof(argv[8]), T1=atof(argv[9]), pplus=atof(argv[10]);
  int L=atoi(argv[11]), thresh=atoi(argv[12]);
  const char*md=getenv("MODE"); if(!md) md="SA";
  if(!strcmp(md,"TA")) MODE=M_TA; else if(!strcmp(md,"GD")) MODE=M_GD; else if(!strcmp(md,"ILS")) MODE=M_ILS; else if(!strcmp(md,"NOV")) MODE=M_NOV;
  else if(!strcmp(md,"HH")) MODE=M_HH; else if(!strcmp(md,"PR")) MODE=M_PR; else if(!strcmp(md,"NMCS")) MODE=M_NMCS; else if(!strcmp(md,"BH")) MODE=M_BH; else MODE=M_SA;
  if(getenv("WALL")) WALL=atol(getenv("WALL")); T00=time(NULL);
  long STUCK=getenv("STUCK")?atol(getenv("STUCK")):20000; double NOVW=getenv("NOVW")?atof(getenv("NOVW")):0.5; double PRA=getenv("PRA")?atof(getenv("PRA")):3.0;
  int KC=getenv("KC")?atoi(getenv("KC")):6; int RR=getenv("RR")?atoi(getenv("RR")):300; int KBEST=getenv("KBEST")?atoi(getenv("KBEST")):8; long GE=getenv("GAUGE_EVERY")?atol(getenv("GAUGE_EVERY")):0;
  if(MODE==M_NOV){ PBITS=calloc(1u<<24,1); }
  int CAP=getenv("CAP")?atoi(getenv("CAP")):152; long KHOT=getenv("KHOT")?atol(getenv("KHOT")):400, KCOLD=getenv("KCOLD")?atol(getenv("KCOLD")):4000;
  if(MODE==M_PR){ S tg; if(!getenv("TARGET")||!load(getenv("TARGET"),&tg)){ fprintf(stderr,"PR needs TARGET\n"); return 1; } for(int t=0;t<tg.n;t++) TH[NTH++]=phash(tg.f[t][0],tg.f[t][1],tg.f[t][2]); printf("target loaded: %d products, start shares %d\n",NTH,shared(&start)); }
  int hist[700]={0}; time_t t0=time(NULL); int maxshared=0;
  double arm_n[4]={0,0,0,0}, arm_r[4]={0,0,0,0}; long arm_pulls=0;
  for(int seed=s0; seed<=s1; seed++){
    if(WALL && difftime(time(NULL),T00)>WALL){ printf("wall reached before seed %d\n",seed); break; }
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+11); for(int w=0;w<10;w++) rnd();
    S s=start; long it=0;
    while(s.n>target && it<stepsA){ int d; if(!flip(&s,&d) && s.n<target+8) plus(&s); reduce(&s); it++; }
    if(s.n<target){ savehit(out,"RANK",seed,&s,t0); }
    if(s.n!=target){ printf("seed %d: phase A ended at rank %d after %ld steps\n",seed,s.n,it); fflush(stdout); continue; }
    int sup=support(&s), best=sup; S bestS=s; S saved; int away=0; long lastimp=0; int sup0=sup;
    double level=sup0+T0;                 /* great deluge water level */
    S lo=s; int losup=sup;                /* ILS: last local optimum */
    double E=sup;                         /* generic energy for NOV/PR */
    if(MODE==M_NOV){ mark(&s); E=sup-NOVW*novelty(&s); } if(MODE==M_PR){ E=sup-PRA*shared(&s); }
    for(long b=0;b<stepsB;b++){
      if(WALL && (b&4095)==0 && difftime(time(NULL),T00)>WALL+120) break;   /* hard stop within a seed if 2 min over */
      double x=(double)b/stepsB; double T=T0*pow(T1/T0,x);
      if(GE && !away && b>0 && b%GE==0){ sup=gauge_descent(&s,0); if(sup<best){ best=sup; bestS=s; } }
      if(away){ int d; flip(&s,&d); reduce(&s); away++;
        if(s.n<=target){ away=0; sup=support(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=saved; sup=support(&s); } }
        else if(away>L){ s=saved; sup=support(&s); away=0; } continue; }
      if(pplus>0 && ru()<pplus){ saved=s; plus(&s); reduce(&s); if(s.n>target){ away=1; continue; } sup=support(&s); continue; }
      /* ---------------- mode-specific step ---------------- */
      if(MODE==M_BH){ /* basin hopping: KHOT capped random flips (any support <= CAP accepted), then KCOLD greedy flips */
        S home=s; int homesup=sup;
        for(long h=0;h<KHOT;h++){ S pv=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=pv; continue; } int ns=r?support(&s):sup+d; if(ns<=CAP) sup=ns; else s=pv; }
        for(long h=0;h<KCOLD;h++){ S pv=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=pv; continue; } int ns=r?support(&s):sup+d; if(ns<=sup) sup=ns; else s=pv; }
        if(sup<best){ best=sup; bestS=s; lastimp=b; }
        if(sup>homesup+(int)T && ru()<0.5){ s=home; sup=homesup; }   /* T acts as the acceptance margin for the new basin */
        b+=KHOT+KCOLD; continue; }
      if(MODE==M_NMCS){ S cand, cbest, bestc; int bestsc=1<<30; int have=0;
        for(int c=0;c<KC;c++){ cand=s; int d; if(!flip(&cand,&d)) continue; reduce(&cand); if(cand.n<target){ savehit(out,"RANK",seed,&cand,t0); continue; }
          int sc=rollout(&cand,RR,target,&cbest); if(sc<0){ savehit(out,"RANK",seed,&cbest,t0); continue; } if(sc<bestsc || (sc==bestsc && (rnd()&1))){ bestsc=sc; bestc=cbest; have=1; } }
        if(!have) continue; int ns=bestsc; if(ns<=sup || ru()<exp(-(ns-sup)/T)){ s=bestc; sup=support(&s); if(sup<best){ best=sup; bestS=s; lastimp=b; } }
        b+=KC*RR; continue; }
      if(MODE==M_HH){ /* UCB1 over operators: 0 SA flip, 1 best-of-K flip, 2 plus-kick, 3 gauge descent (throttled) */
        int arm=-1; for(int a=0;a<4;a++) if(arm_n[a]<1){ arm=a; break; }
        if(arm<0){ double bu=-1; for(int a=0;a<4;a++){ double u=arm_r[a]/arm_n[a]+sqrt(2*log((double)arm_pulls+1)/arm_n[a]); if(a==3) u-=0.05; if(u>bu){ bu=u; arm=a; } } }
        int before=sup; S prev=s; int ok=1;
        if(arm==0){ int d; if(!flip(&s,&d)) ok=0; else { int r=reduce(&s); if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=prev; ok=0; } else { int ns=r?support(&s):sup+d; if(ns<=sup||ru()<exp(-(ns-sup)/T)) sup=ns; else s=prev; } } }
        else if(arm==1){ S bc=s; int bns=1<<30; for(int c=0;c<KBEST;c++){ S cand=s; int d; if(!flip(&cand,&d)) continue; int r=reduce(&cand); if(cand.n<target){ savehit(out,"RANK",seed,&cand,t0); continue; } int ns=r?support(&cand):sup+d; if(ns<bns){ bns=ns; bc=cand; } }
          if(bns<(1<<30) && (bns<=sup||ru()<exp(-(bns-sup)/T))){ s=bc; sup=bns; } b+=KBEST-1; }
        else if(arm==2){ if(kick(&s,target,L)){ sup=support(&s); if(sup>before+6 && ru()>0.3){ s=prev; sup=before; } } else ok=0; b+=L; }
        else { if(arm_n[3]>0 && arm_n[3]*2000>b+1){ ok=0; } else { sup=gauge_descent(&s,0); b+=2000; } }
        arm_pulls++; arm_n[arm]+=1; double rew=0; if(ok){ rew = sup<before ? 1.0 : (sup==before?0.1:0.0); if(sup<best) rew=2.0; } arm_r[arm]+=rew;
        if(sup<best){ best=sup; bestS=s; lastimp=b; } continue; }
      /* generic single flip */
      S prev=s; int d; if(!flip(&s,&d)) continue; int r=reduce(&s);
      if(s.n<target){ savehit(out,"RANK",seed,&s,t0); s=prev; continue; }
      int ns = r ? support(&s) : sup+d; int acc=0;
      if(MODE==M_SA){ acc = (ns<=sup || ru()<exp(-(ns-sup)/T)); }
      else if(MODE==M_TA){ acc = (ns-sup <= T); }
      else if(MODE==M_GD){ level -= (sup0+T0-T1)/stepsB; acc = (ns<=sup || ns<=level); if(level<sup-1 && b-lastimp>STUCK){ level=sup+2; lastimp=b; } }
      else if(MODE==M_ILS){ acc = (ns<=sup);
        if(acc){ sup=ns; if(sup<best){ best=sup; bestS=s; lastimp=b; } } else s=prev;
        if(b-lastimp>STUCK){ /* at a local optimum: ILS acceptance vs previous LO, then kick */
          if(sup>losup+2 && ru()<0.7){ s=lo; sup=losup; } else { lo=s; losup=sup; }
          if(kick(&s,target,L)){ sup=support(&s); } lastimp=b; }
        continue; }
      else if(MODE==M_NOV){ double nE=ns-NOVW*novelty(&s); acc = (nE<=E || ru()<exp(-(nE-E)/T)); if(acc){ E=nE; mark(&s); } }
      else if(MODE==M_PR){ int sh=shared(&s); double nE=ns-PRA*sh; acc = (nE<=E || ru()<exp(-(nE-E)/T)); if(acc){ E=nE; if(sh>maxshared) maxshared=sh; } }
      if(acc){ sup=ns; if(sup<best){ best=sup; bestS=s; lastimp=b; } } else s=prev;
    }
    if(getenv("SAVEFINAL")){ char fn[512]; snprintf(fn,sizeof fn,"%s/final_seed%d_s%d.txt",out,seed,support(&s)); save(fn,&s); }
    int v=violations(&bestS); if(v){ printf("BUG seed %d: best state has %d violations\n",seed,v); fflush(stdout); return 2; }
    if(best<700) hist[best]++;
    if(best<=thresh){ char fn[512]; snprintf(fn,sizeof fn,"%s/x3_%s_r%d_s%d_seed%d.txt",out,md,bestS.n,best,seed); save(fn,&bestS); printf("[%lds] seed %d: rank %d best support %d (valid) -> %s\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,fn); }
    else printf("[%lds] seed %d: rank %d best support %d final %d\n",(long)difftime(time(NULL),t0),seed,bestS.n,best,support(&s));
    if(MODE==M_PR) printf("  max shared with target %d\n",maxshared);
    if(MODE==M_NOV) printf("  distinct products seen %ld\n",PNEW);
    if(MODE==M_HH) printf("  arms n: %.0f %.0f %.0f %.0f  mean reward: %.3f %.3f %.3f %.3f\n",arm_n[0],arm_n[1],arm_n[2],arm_n[3],arm_r[0]/(arm_n[0]+1e-9),arm_r[1]/(arm_n[1]+1e-9),arm_r[2]/(arm_n[2]+1e-9),arm_r[3]/(arm_n[3]+1e-9));
    fflush(stdout);
  }
  printf("done %s seeds %d..%d; best-support histogram:",md,s0,s1); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n"); return 0; }
