
/* ===== flipcyc.c : method 80 -- walks in the three cyclic roles simultaneously (mod 3).  State is a Z3-cyclic-symmetric
   scheme: the multiset of products is invariant under (u,v,w) -> (v,w,u).  A move = the same flip applied to a product pair
   and to its two cyclic images (same L); after the triple the symmetry is re-checked by multiset hash and the move is
   reverted if broken.  Reductions act on the whole scheme (images reduce together).  Energy = support, Metropolis.
   Usage: flipcyc start outdir s0 s1 target _ stepsB T0 T1 _ _ save_thresh   (argv[6], [10], [11] are accepted for CLI compatibility with flipx3 and ignored; L is drawn at random from {1,2})                                   */
static uint64_t phash(const int8_t*u,const int8_t*v,const int8_t*w){ int cu=0,cv=0; for(int e=0;e<9;e++) if(u[e]){ cu=u[e]; break; } for(int e=0;e<9;e++) if(v[e]){ cv=v[e]; break; }
  uint64_t x=1469598103934665603ULL; for(int e=0;e<9;e++){ x^=(uint64_t)m3(u[e]*cu)+1; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ x^=(uint64_t)m3(v[e]*cv)+1; x*=1099511628211ULL; } for(int e=0;e<9;e++){ x^=(uint64_t)m3(w[e]*cu*cv)+1; x*=1099511628211ULL; }
  x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; return x; }
static uint64_t ph(const S*s,int t){ return phash(s->f[t][0],s->f[t][1],s->f[t][2]); }
static uint64_t phimg(const S*s,int t){ return phash(s->f[t][1],s->f[t][2],s->f[t][0]); }   /* hash of sigma(t) = (v,w,u) */
static int symmetric(const S*s){ uint64_t a[MAXT],b[MAXT]; int n=s->n; for(int t=0;t<n;t++){ a[t]=ph(s,t); b[t]=phimg(s,t); }
  for(int i=1;i<n;i++){ uint64_t v=a[i]; int j=i-1; while(j>=0&&a[j]>v){ a[j+1]=a[j]; j--; } a[j+1]=v; }
  for(int i=1;i<n;i++){ uint64_t v=b[i]; int j=i-1; while(j>=0&&b[j]>v){ b[j+1]=b[j]; j--; } b[j+1]=v; }
  for(int t=0;t<n;t++) if(a[t]!=b[t]) return 0; return 1; }
static int find_img(const S*s,int t){ uint64_t h=phimg(s,t); for(int q=0;q<s->n;q++) if(ph(s,q)==h) return q; return -1; }
/* flip at (i,j,k): factor k shared (f[i][k] = c f[j][k]); modify slot p of i and slot q of j with multiplier L */
static int flip_at(S*s,int i,int j,int k,int p,int q,int L){ int c=prop(s->f[i][k],s->f[j][k]); if(!c) return 0;
  memcpy(s->f[i][k],s->f[j][k],9); scale(s->f[i][p],c); int8_t yi[9]; memcpy(yi,s->f[i][q],9);
  for(int e=0;e<9;e++) s->f[i][p][e]=(int8_t)m3(s->f[i][p][e]+L*s->f[j][p][e]);
  for(int e=0;e<9;e++) s->f[j][q][e]=(int8_t)m3(s->f[j][q][e]-L*yi[e]); return 1; }
static void drop_zero(S*s){ for(int t=s->n-1;t>=0;t--) if(iszero(s->f[t][0])||iszero(s->f[t][1])||iszero(s->f[t][2])) del(s,t); }
int main(int argc,char**argv){
  if(argc<13){ fprintf(stderr,"usage\n"); return 1; }
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,wc=k/3,wr=k%3; TG[81*i+9*j+k]=(ac==br && bc==wc && wr==ar); }
  S start; if(!load(argv[1],&start)){ fprintf(stderr,"bad start\n"); return 1; }
  if(violations(&start)){ fprintf(stderr,"start invalid mod 3 (%d)\n",violations(&start)); return 1; }
  if(!symmetric(&start)){ fprintf(stderr,"start is not cyclic-symmetric under (u,v,w)->(v,w,u)\n"); return 1; }
  const char*out=argv[2]; int s0=atoi(argv[3]),s1=atoi(argv[4]),target=atoi(argv[5]); long stepsB=atol(argv[7]); double T0=atof(argv[8]),T1=atof(argv[9]); int thresh=atoi(argv[12]);
  long WALL=getenv("WALL")?atol(getenv("WALL")):0; time_t T00=time(NULL); int hist[700]={0};
  printf("start: rank %d support %d symmetric\n",start.n,support(&start)); fflush(stdout);
  for(int seed=s0;seed<=s1;seed++){ if(WALL&&difftime(time(NULL),T00)>WALL){ printf("wall reached before seed %d\n",seed); break; }
    rs=0x9E3779B97F4A7C15ULL*(uint64_t)(seed+11); for(int w=0;w<10;w++) rnd(); S s=start; int sup=support(&s),best=sup; S bestS=s; long ok=0,brk=0,red=0;
    for(long b=0;b<stepsB;b++){ if(WALL&&(b&4095)==0&&difftime(time(NULL),T00)>WALL+120) break; double T=T0*pow(T1/T0,(double)b/stepsB);
      /* enumerate shared-factor pairs */
      static int ci[MAXT*MAXT*3],cj[MAXT*MAXT*3],ck[MAXT*MAXT*3]; int m=0;
      for(int i=0;i<s.n;i++) for(int j=0;j<s.n;j++) if(i!=j) for(int k=0;k<3;k++) if(prop(s.f[i][k],s.f[j][k])){ ci[m]=i; cj[m]=j; ck[m]=k; m++; }
      if(!m) break; int x=ri(m), i=ci[x], j=cj[x], k=ck[x]; int sw=rnd()&1; int L=1+ri(2); S prev=s;
      int i1=find_img(&s,i), j1=find_img(&s,j); int i2=i1>=0?find_img(&s,i1):-1, j2=j1>=0?find_img(&s,j1):-1;
      if(i1<0||j1<0||i2<0||j2<0){ continue; }
      int p=(k+1)%3,q=(k+2)%3; if(sw){ int t=p;p=q;q=t; }
      int good=flip_at(&s,i,j,k,p,q,L);
      if(good && !(i1==i&&j1==j)){ good=flip_at(&s,i1,j1,(k+2)%3,(p+2)%3,(q+2)%3,L); }
      if(good && !(i2==i&&j2==j) && !(i2==i1&&j2==j1)){ good=flip_at(&s,i2,j2,(k+1)%3,(p+1)%3,(q+1)%3,L); }
      if(!good){ s=prev; continue; }
      drop_zero(&s); int r=reduce(&s); if(r) red++;
      if(!symmetric(&s) || violations(&s)){ s=prev; brk++; continue; }
      if(s.n<target){ char fn[512]; snprintf(fn,sizeof fn,"%s/RANK%d_seed%d.txt",out,s.n,seed); save(fn,&s); printf("!!! RANK %d seed %d violations %d -> %s\n",s.n,seed,violations(&s),fn); fflush(stdout); s=prev; continue; }
      if(s.n>target){ s=prev; continue; }
      int ns=support(&s); if(ns<=sup||ru()<exp(-(ns-sup)/T)){ sup=ns; ok++; if(sup<best){ best=sup; bestS=s; } } else s=prev; }
    if(getenv("SAVEFINAL")){ char fn[512]; snprintf(fn,sizeof fn,"%s/final_seed%d_s%d.txt",out,seed,support(&s)); save(fn,&s); }
    int v=violations(&bestS); if(v){ printf("BUG\n"); return 2; } if(best<700) hist[best]++;
    if(best<=thresh){ char fn[512]; snprintf(fn,sizeof fn,"%s/cyc_r%d_s%d_seed%d.txt",out,bestS.n,best,seed); save(fn,&bestS); printf("[%lds] seed %d: best %d (valid, symmetric %d) -> %s\n",(long)difftime(time(NULL),T00),seed,best,symmetric(&bestS),fn); }
    else printf("[%lds] seed %d: rank %d best support %d final %d | accepted %ld symmetry-breaks %ld reductions %ld\n",(long)difftime(time(NULL),T00),seed,bestS.n,best,support(&s),ok,brk,red);
    fflush(stdout); }
  printf("done; histogram:"); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n"); return 0; }
