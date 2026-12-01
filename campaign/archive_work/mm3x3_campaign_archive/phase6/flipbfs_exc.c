// flipbfs.c = flipgf3 core + BFS component enumerator (flipbfs_main.inc)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#define MAXT 25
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


/* ===== flipbfs_exc.c (phase 6): exhaustive BFS over rank-23 (home) states reachable from the start by flips and by
   DEPTH-LIMITED rank-24 excursions (plus transition, then <= DEPTH flips at rank 24, then a reduction back to rank 23), mod 3,
   under support caps CAP (home) and CAP24 (excursion states).  Exact: the returned set is closed under these moves (if not truncated).
   Usage: flipbfs_exc start outdir CAP CAP24 DEPTH MAXS TARGETSUP [target]                                                            */
static uint64_t phash(const int8_t*u,const int8_t*v,const int8_t*w){ int cu=0,cv=0; for(int e=0;e<9;e++) if(u[e]){ cu=u[e]; break; } for(int e=0;e<9;e++) if(v[e]){ cv=v[e]; break; }
  uint64_t x=1469598103934665603ULL; for(int e=0;e<9;e++){ x^=(uint64_t)m3(u[e]*cu)+1; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ x^=(uint64_t)m3(v[e]*cv)+1; x*=1099511628211ULL; } for(int e=0;e<9;e++){ x^=(uint64_t)m3(w[e]*cu*cv)+1; x*=1099511628211ULL; }
  x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; return x; }
static uint64_t nhash(const S*s){ uint64_t ph[MAXT]; int n=s->n; for(int t=0;t<n;t++) ph[t]=phash(s->f[t][0],s->f[t][1],s->f[t][2]);
  for(int i=1;i<n;i++){ uint64_t v=ph[i]; int j=i-1; while(j>=0&&ph[j]>v){ ph[j+1]=ph[j]; j--; } ph[j+1]=v; }
  uint64_t h=1469598103934665603ULL; for(int t=0;t<n;t++){ h^=ph[t]; h*=1099511628211ULL; h^=h>>29; } return h|1; }
static uint64_t TH[MAXT]; static int NTH=0;
static int shared(const S*s){ int c=0; for(int t=0;t<s->n;t++){ uint64_t h=phash(s->f[t][0],s->f[t][1],s->f[t][2]); for(int q=0;q<NTH;q++) if(TH[q]==h){ c++; break; } } return c; }
#define HBITS 23
static uint64_t *HK; static uint32_t *HV;
static int hfind(uint64_t h,uint32_t*idx){ uint64_t m=(1ULL<<HBITS)-1, i=(h>>7)&m; while(HK[i]){ if(HK[i]==h){ *idx=HV[i]; return 1; } i=(i+1)&m; } return 0; }
static void hput(uint64_t h,uint32_t idx){ uint64_t m=(1ULL<<HBITS)-1, i=(h>>7)&m; while(HK[i]) i=(i+1)&m; HK[i]=h; HV[i]=idx; }
static int flip_at(S*s,int i,int j,int k,int p,int q,int L){ int c=prop(s->f[i][k],s->f[j][k]); if(!c) return 0;
  memcpy(s->f[i][k],s->f[j][k],9); scale(s->f[i][p],c); int8_t yi[9]; memcpy(yi,s->f[i][q],9);
  for(int e=0;e<9;e++) s->f[i][p][e]=(int8_t)m3(s->f[i][p][e]+L*s->f[j][p][e]);
  for(int e=0;e<9;e++) s->f[j][q][e]=(int8_t)m3(s->f[j][q][e]-L*yi[e]);
  for(int t=s->n-1;t>=0;t--) if(iszero(s->f[t][0])||iszero(s->f[t][1])||iszero(s->f[t][2])) del(s,t); return 1; }
static int plus_at(S*s,int i,int j,int r0,int r1,int r2,int l,int m){ if(s->n>=MAXT) return 0; int n=s->n;
  int8_t A[9],B[9],C[9],A2[9],B2[9],C2[9]; memcpy(A,s->f[i][r0],9); memcpy(B,s->f[i][r1],9); memcpy(C,s->f[i][r2],9);
  for(int e=0;e<9;e++){ A2[e]=(int8_t)m3(l*s->f[j][r0][e]); B2[e]=(int8_t)m3(m*s->f[j][r1][e]); C2[e]=(int8_t)m3(s->f[j][r2][e]*l*m); }
  int8_t D0[9],D1[9],D2[9]; for(int e=0;e<9;e++){ D0[e]=(int8_t)m3(A[e]-A2[e]); D1[e]=(int8_t)m3(B[e]-B2[e]); D2[e]=(int8_t)m3(C[e]+C2[e]); }
  if(iszero(D0)||iszero(D1)||iszero(D2)) return 0;
  memcpy(s->f[i][r0],D0,9); memcpy(s->f[j][r0],A2,9); memcpy(s->f[j][r1],D1,9); memcpy(s->f[j][r2],C,9);
  memcpy(s->f[n][r0],A2,9); memcpy(s->f[n][r1],B2,9); memcpy(s->f[n][r2],D2,9); s->n=n+1; return 1; }
static int CAP,CAP24,DEPTH,TS,home; static long MAXS,tail=0,edges=0,rankhits=0,suphits=0,over=0,exc_tested=0,exc_returned=0; static S*Q; static int hist23[700]; static int minsup=999,maxsh=0; static S minS; static const char*OUT;
static void consider_home(S*c){ if(c->n<home){ rankhits++; if(rankhits<=3){ char hf[512]; snprintf(hf,sizeof hf,"%s/RANK%d_%ld.txt",OUT,c->n,rankhits); save(hf,c); printf("!!! RANK %d violations %d -> %s\n",c->n,violations(c),hf); fflush(stdout);} return; }
  if(c->n!=home) return; int sup=support(c); if(sup>CAP){ over++; return; } uint64_t h=nhash(c); uint32_t idx; if(hfind(h,&idx)){ edges++; return; }
  if(tail>=MAXS) return; hput(h,(uint32_t)tail); Q[tail]=*c; tail++; edges++; hist23[sup]++; if(sup<minsup){ minsup=sup; minS=*c; }
  if(sup<=TS){ suphits++; if(suphits<=5){ char hf[512]; snprintf(hf,sizeof hf,"%s/SUP%d_%ld.txt",OUT,sup,suphits); save(hf,c); printf("!!! SUPPORT %d (violations %d) -> %s\n",sup,violations(c),hf); fflush(stdout);} }
  if(NTH){ int sh=shared(c); if(sh>maxsh) maxsh=sh; } }
/* explore rank-24 state x with remaining depth d: try reduction (-> home), and flips */
static void excursion(const S*x,int d){ S r=*x; reduce(&r); if(r.n<=home){ exc_returned++; consider_home(&r); return; }
  if(d==0) return; int n=x->n;
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(i!=j) for(int k=0;k<3;k++){ if(!prop(x->f[i][k],x->f[j][k])) continue;
    for(int sw=0;sw<2;sw++) for(int L=1;L<=2;L++){ int p=(k+1)%3,q=(k+2)%3; if(sw){ int t=p;p=q;q=t; } S c=*x; flip_at(&c,i,j,k,p,q,L);
      if(c.n<=home){ consider_home(&c); continue; } if(support(&c)>CAP24){ over++; continue; } exc_tested++; excursion(&c,d-1); } } }
int main(int argc,char**argv){ if(argc<8){ fprintf(stderr,"usage: flipbfs_exc start outdir CAP CAP24 DEPTH MAXS TARGETSUP [target]\n"); return 1; }
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,wc=k/3,wr=k%3; TG[81*i+9*j+k]=(ac==br && bc==wc && wr==ar); }
  S start; if(!load(argv[1],&start)||violations(&start)){ fprintf(stderr,"bad/invalid start\n"); return 1; }
  OUT=argv[2]; CAP=atoi(argv[3]); CAP24=atoi(argv[4]); DEPTH=atoi(argv[5]); MAXS=atol(argv[6]); TS=atoi(argv[7]); home=start.n;
  if(argc>8){ S tg; if(load(argv[8],&tg)) for(int t=0;t<tg.n;t++) TH[NTH++]=phash(tg.f[t][0],tg.f[t][1],tg.f[t][2]); }
  HK=calloc(1ULL<<HBITS,8); HV=calloc(1ULL<<HBITS,4); Q=malloc(sizeof(S)*MAXS); if(!Q||!HK){ fprintf(stderr,"alloc\n"); return 1; }
  long head=0; time_t t0=time(NULL); minS=start; Q[tail]=start; hput(nhash(&start),(uint32_t)tail); tail++; hist23[support(&start)]++;
  static const int R[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
  while(head<tail){ S s=Q[head]; int n=s.n;
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(i!=j) for(int k=0;k<3;k++){ if(!prop(s.f[i][k],s.f[j][k])) continue;
      for(int sw=0;sw<2;sw++) for(int L=1;L<=2;L++){ int p=(k+1)%3,q=(k+2)%3; if(sw){ int t=p;p=q;q=t; } S c=s; flip_at(&c,i,j,k,p,q,L); reduce(&c); consider_home(&c); } }
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(i!=j) for(int r=0;r<6;r++) for(int l=1;l<=2;l++) for(int m=1;m<=2;m++){ S c=s; if(!plus_at(&c,i,j,R[r][0],R[r][1],R[r][2],l,m)) continue; if(support(&c)>CAP24){ over++; continue; } exc_tested++; excursion(&c,DEPTH); }
    head++; if((head&255)==0){ printf("  [%lds] home visited %ld frontier %ld excursions tested %ld returned %ld minsup %d maxshared %d\n",(long)difftime(time(NULL),t0),head,tail-head,exc_tested,exc_returned,minsup,maxsh); fflush(stdout); } }
  int closed=tail<MAXS; printf("caps %d/%d depth %d: home set %s, states %ld, edges %ld, excursions tested %ld returned %ld, over-cap %ld, rank hits %ld, support hits (<=%d) %ld, min support %d, max shared with target %d, time %lds\n",CAP,CAP24,DEPTH,closed?"CLOSED":"TRUNCATED",tail,edges,exc_tested,exc_returned,over,rankhits,TS,suphits,minsup,maxsh,(long)difftime(time(NULL),t0));
  printf("hist23:"); for(int x=0;x<700;x++) if(hist23[x]) printf(" %d:%d",x,hist23[x]); printf("\n"); char fn[512]; snprintf(fn,sizeof fn,"%s/min_exc_cap%d_%d_d%d.txt",OUT,CAP,CAP24,DEPTH); save(fn,&minS); return 0; }
