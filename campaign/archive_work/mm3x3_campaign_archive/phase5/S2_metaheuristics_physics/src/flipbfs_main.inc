
/* ===== flipbfs.c : methods 110/111 -- exhaustive BFS of the rank-23 flip component (mod 3) under a support cap.
   Neighbours of a state = all flips (i,j,k) x slot order x L in {1,2}; a flip that triggers a reduction (rank drop) is recorded
   as a RANK hit and not enqueued.  States with support > CAP are not enqueued (capped component).  Output: component size
   (or MAXS if truncated), support histogram, edge list (binary uint32 pairs) for the spectral gap, min support state saved.
   Usage: flipbfs start outdir CAP MAXS [target]                                                                        */
static uint64_t phash(const int8_t*u,const int8_t*v,const int8_t*w){ int cu=0,cv=0; for(int e=0;e<9;e++) if(u[e]){ cu=u[e]; break; } for(int e=0;e<9;e++) if(v[e]){ cv=v[e]; break; }
  uint64_t x=1469598103934665603ULL; for(int e=0;e<9;e++){ x^=(uint64_t)m3(u[e]*cu)+1; x*=1099511628211ULL; }
  for(int e=0;e<9;e++){ x^=(uint64_t)m3(v[e]*cv)+1; x*=1099511628211ULL; } for(int e=0;e<9;e++){ x^=(uint64_t)m3(w[e]*cu*cv)+1; x*=1099511628211ULL; }
  x^=x>>31; x*=0x9E3779B97F4A7C15ULL; x^=x>>29; return x; }
/* scalar-invariant state hash: multiset of normalised product hashes */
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
int main(int argc,char**argv){ if(argc<5){ fprintf(stderr,"usage: flipbfs start outdir CAP MAXS [target]\n"); return 1; }
  for(int i=0;i<9;i++)for(int j=0;j<9;j++)for(int k=0;k<9;k++){ int ar=i/3,ac=i%3,br=j/3,bc=j%3,wc=k/3,wr=k%3; TG[81*i+9*j+k]=(ac==br && bc==wc && wr==ar); }
  S start; if(!load(argv[1],&start)||violations(&start)){ fprintf(stderr,"bad/invalid start\n"); return 1; }
  const char*out=argv[2]; int CAP=atoi(argv[3]); long MAXS=atol(argv[4]); int target=start.n;
  if(argc>5){ S tg; if(load(argv[5],&tg)) for(int t=0;t<tg.n;t++) TH[NTH++]=phash(tg.f[t][0],tg.f[t][1],tg.f[t][2]); }
  HK=calloc(1ULL<<HBITS,8); HV=calloc(1ULL<<HBITS,4); S*Q=malloc(sizeof(S)*MAXS); if(!Q){ fprintf(stderr,"alloc\n"); return 1; }
  char fn[512]; snprintf(fn,sizeof fn,"%s/edges_cap%d.bin",out,CAP); FILE*ef=fopen(fn,"wb");
  long head=0,tail=0,edges=0,rankhits=0,overcap=0; int hist[700]={0}; int minsup=999, maxsh=0; S minS=start; time_t t0=time(NULL);
  Q[tail]=start; hput(nhash(&start),(uint32_t)tail); tail++; hist[support(&start)]++;
  while(head<tail){ S s=Q[head]; int n=s.n;
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(i!=j) for(int k=0;k<3;k++){ if(!prop(s.f[i][k],s.f[j][k])) continue;
      for(int sw=0;sw<2;sw++) for(int L=1;L<=2;L++){ int p=(k+1)%3,q=(k+2)%3; if(sw){ int t=p;p=q;q=t; } S c=s; flip_at(&c,i,j,k,p,q,L); reduce(&c);
        if(c.n<target){ rankhits++; if(rankhits<=3){ char hf[512]; snprintf(hf,sizeof hf,"%s/RANK%d_%ld.txt",out,c.n,rankhits); save(hf,&c); printf("!!! RANK %d violations %d -> %s\n",c.n,violations(&c),hf); } continue; }
        if(c.n>target) continue; int sup=support(&c); if(sup>CAP){ overcap++; continue; }
        uint64_t h=nhash(&c); uint32_t idx; if(hfind(h,&idx)){ if((long)idx>head){ uint32_t pr[2]={(uint32_t)head,idx}; fwrite(pr,4,2,ef); edges++; } continue; }
        if(tail>=MAXS) continue; hput(h,(uint32_t)tail); Q[tail]=c; { uint32_t pr[2]={(uint32_t)head,(uint32_t)tail}; fwrite(pr,4,2,ef); edges++; } tail++; hist[sup]++;
        if(sup<minsup){ minsup=sup; minS=c; } if(NTH){ int sh=shared(&c); if(sh>maxsh) maxsh=sh; } } }
    head++; if((head&8191)==0){ printf("  [%lds] visited %ld frontier %ld edges %ld minsup %d\n",(long)difftime(time(NULL),t0),head,tail-head,edges,minsup); fflush(stdout); } }
  fclose(ef);
  int closed = tail<MAXS; printf("cap %d: component %s size %ld edges %ld over-cap rejections %ld rank-drop hits %ld min support %d max shared with target %d time %lds\n",CAP,closed?"CLOSED":"TRUNCATED",tail,edges,overcap,rankhits,minsup,maxsh,(long)difftime(time(NULL),t0));
  printf("support histogram:"); for(int x=0;x<700;x++) if(hist[x]) printf(" %d:%d",x,hist[x]); printf("\n");
  snprintf(fn,sizeof fn,"%s/minsup_cap%d_s%d.txt",out,CAP,minsup); save(fn,&minS); return 0; }
