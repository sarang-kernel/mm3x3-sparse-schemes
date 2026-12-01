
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
