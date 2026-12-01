/* exc19.c -- Phase 19: mod-p closure of a rank-23 flip component under rank-24 excursions.
   p = P fixed at compile time (cc -O2 -DP=3 exc19.c -o exc19_3).  Written from fbp.c (Phase 18): same flip move, same canonical form.

   Moves (all over F_p, every state has all factors non-zero):
     flip      as in fbp.c: ordered pair i != j with f_i[k] = c f_j[k], both slot orders (a, b), L in F_p^*:
               f_i[k] <- f_j[k]; f_i[a] <- c f_i[a] + L f_j[a]; f_j[b] <- f_j[b] - L f_i[b] (old); products with a zero factor deleted.
     plus      rank 23 -> 24: ordered pair i != j, role permutation (r0, r1, r2) of the three slots (the same for i and j), l, m in F_p^*:
               A, B, C = slots r0, r1, r2 of product i; A2 = l A', B2 = m B', C2 = (lm)^-1 C' from product j (so A2 B2 C2 = product j);
               product i <- (A - A2) B C,  product j <- A2 (B - B2) C,  new product A2 B2 (C + C2).  Skipped if A - A2, B - B2 or C + C2 is 0.
     reduction one pair i < j sharing two factors up to scalars (slots k1, k2 proportional), merged into one product (deleted if the
               merged factor is 0).  At rank 24 every reducible pair is a separate optional edge (the state is also kept and flipped).
   An excursion from a home state h (rank 23): one plus move, then at most F flips in all (the last of which may delete a product and
   return to rank 23), or at most F flips followed by one reduction (F = 0: a plus move followed by one reduction).  Rank-24 states must have support <= CAP24; the returned rank-23 state must have support
   <= CAP23 (0 = no cap).  A returned state that is reducible, or any state of rank <= 22, is a rank drop (status RANKDROP).
   States are stored in canonical form (fbp.c: per product u, v scaled to first non-zero coordinate 1, w compensated; products sorted)
   and compared byte by byte; the 64-bit hash only locates the slot.

   Usage:
     exc19 close H.bin SRC.bin outdir CAP23 MAXS LEAD
         flip closure (rank 23, cap CAP23) of the SRC states that are not in H, treating H as already closed.  H.bin may be "-" (empty);
         SRC.bin may be a text start file if it ends in .txt.  Writes outdir/add.bin (reached states not in H, BFS order) and summary.json.
     exc19 expand H.bin ROOTS.bin shard nshard outdir CAP23 CAP24 F LEAD MAX24
         excursions of depth <= F from the roots with index % nshard == shard.  Writes outdir/new.bin (distinct returned states that are
         not in H, support <= CAP23) and summary.json.  MAX24 bounds the rank-24 states held per root (status TRUNCATED if exceeded).
         Environment RETDUMP=1 (tests): also write outdir/returns.bin, records (uint32 root index, 621-byte state) for every distinct
         (root, returned state) pair, and outdir/x24.bin, records (uint32 root index, uint8 level, 648-byte state) for every rank-24
         state of every root.  X24DISTINCT=1: count the distinct rank-24 states over the shard's roots (64-bit hashes, capped at 2^25).
         roots_unsaturated counts the roots whose level F is not empty; 0 means the per-root searches are complete for every depth.
         roots_active counts the roots with at least one plus move within CAP24.
   LEAD: a reached state of support <= LEAD stops the run (status LEAD, outdir/lead.txt); a rank drop stops it (outdir/rankdrop.txt).
     In close mode the sources are not tested against LEAD (the driver tests starts, expand tests returns); they are tested for a rank drop.
   Test build only (-DTESTTG): the target tensor is read from the file named by $TG19.
   Exit 0 on CLOSED / TRUNCATED / LEAD / RANKDROP, 1 on bad input. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#ifndef P
#define P 3
#endif
#define MAXT 26
#define SB23 (23 * 27)
#define SB24 (24 * 27)
typedef struct { int n; uint8_t f[MAXT][3][9]; } S;
static uint8_t TG[729];
static int INV[P];
static inline int md(int a) { a %= P; return a < 0 ? a + P : a; }
static int nzv(const uint8_t *v) { int c = 0; for (int e = 0; e < 9; e++) c += (v[e] != 0); return c; }
static int iszero(const uint8_t *v) { for (int e = 0; e < 9; e++) if (v[e]) return 0; return 1; }
static int support(const S *s) { int c = 0; for (int t = 0; t < s->n; t++) for (int k = 0; k < 3; k++) c += nzv(s->f[t][k]); return c; }
static int violations(const S *s) {
  int bad = 0;
  for (int i = 0; i < 9; i++) for (int j = 0; j < 9; j++) for (int k = 0; k < 9; k++) {
    int sum = 0; for (int t = 0; t < s->n; t++) sum += s->f[t][0][i] * s->f[t][1][j] * s->f[t][2][k];
    if (md(sum) != TG[81 * i + 9 * j + k]) bad++; }
  return bad; }
static int prop(const uint8_t *a, const uint8_t *b) {
  int c = 0;
  for (int e = 0; e < 9; e++) {
    if (!b[e]) { if (a[e]) return 0; continue; }
    if (!a[e]) return 0;
    int cc = md(a[e] * INV[b[e]]);
    if (!c) c = cc; else if (cc != c) return 0; }
  return c; }
static void del(S *s, int t) { s->n--; if (t != s->n) memcpy(s->f[t], s->f[s->n], sizeof s->f[t]); }
static void drop_zero(S *s) { for (int t = s->n - 1; t >= 0; t--) if (iszero(s->f[t][0]) || iszero(s->f[t][1]) || iszero(s->f[t][2])) del(s, t); }
/* slot k of the pair (i, j) such that the other two slots are proportional, or -1 */
static int red_slot(const S *s, int i, int j) {
  for (int k = 0; k < 3; k++) { int k1 = (k + 1) % 3, k2 = (k + 2) % 3;
    if (prop(s->f[i][k1], s->f[j][k1]) && prop(s->f[i][k2], s->f[j][k2])) return k; }
  return -1; }
static int reducible(const S *s) { for (int i = 0; i < s->n; i++) for (int j = i + 1; j < s->n; j++) if (red_slot(s, i, j) >= 0) return 1; return 0; }
/* merge product i into product j along slot k (fbp.c reduce_ step) */
static void merge(S *s, int i, int j, int k) {
  int k1 = (k + 1) % 3, k2 = (k + 2) % 3;
  int c1 = prop(s->f[i][k1], s->f[j][k1]), c2 = prop(s->f[i][k2], s->f[j][k2]);
  for (int e = 0; e < 9; e++) s->f[j][k][e] = (uint8_t)md(s->f[j][k][e] + s->f[i][k][e] * c1 * c2);
  int jz = iszero(s->f[j][k]);
  del(s, i);
  if (jz) { int jj = (j == s->n) ? i : j; del(s, jj); } }
static void flip_at(S *s, int i, int j, int k, int a, int b, int L) {
  int c = prop(s->f[i][k], s->f[j][k]);
  memcpy(s->f[i][k], s->f[j][k], 9);
  uint8_t yi[9]; memcpy(yi, s->f[i][b], 9);
  for (int e = 0; e < 9; e++) s->f[i][a][e] = (uint8_t)md(s->f[i][a][e] * c + L * s->f[j][a][e]);
  for (int e = 0; e < 9; e++) s->f[j][b][e] = (uint8_t)md(s->f[j][b][e] - L * yi[e]);
  drop_zero(s); }
static const int PERM[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
static int plus_at(S *s, int i, int j, const int *r, int l, int m) {
  int n = s->n; if (n >= MAXT) return 0;
  int lm = INV[md(l * m)];
  uint8_t A[9], B[9], C[9], A2[9], B2[9], C2[9], D0[9], D1[9], D2[9];
  memcpy(A, s->f[i][r[0]], 9); memcpy(B, s->f[i][r[1]], 9); memcpy(C, s->f[i][r[2]], 9);
  for (int e = 0; e < 9; e++) { A2[e] = (uint8_t)md(l * s->f[j][r[0]][e]); B2[e] = (uint8_t)md(m * s->f[j][r[1]][e]); C2[e] = (uint8_t)md(lm * s->f[j][r[2]][e]); }
  for (int e = 0; e < 9; e++) { D0[e] = (uint8_t)md(A[e] - A2[e]); D1[e] = (uint8_t)md(B[e] - B2[e]); D2[e] = (uint8_t)md(C[e] + C2[e]); }
  if (iszero(D0) || iszero(D1) || iszero(D2)) return 0;
  memcpy(s->f[i][r[0]], D0, 9);
  memcpy(s->f[j][r[0]], A2, 9); memcpy(s->f[j][r[1]], D1, 9); memcpy(s->f[j][r[2]], C, 9);
  memcpy(s->f[n][r[0]], A2, 9); memcpy(s->f[n][r[1]], B2, 9); memcpy(s->f[n][r[2]], D2, 9);
  s->n = n + 1; return 1; }
static int first_nz(const uint8_t *v) { for (int e = 0; e < 9; e++) if (v[e]) return v[e]; return 0; }
static int cmp27(const void *x, const void *y) { return memcmp(x, y, 27); }
static void canon(const S *s, uint8_t *out) {
  for (int t = 0; t < s->n; t++) {
    int cu = first_nz(s->f[t][0]), cv = first_nz(s->f[t][1]); int iu = INV[cu], iv = INV[cv];
    uint8_t *o = out + 27 * t;
    for (int e = 0; e < 9; e++) { o[e] = (uint8_t)md(s->f[t][0][e] * iu); o[9 + e] = (uint8_t)md(s->f[t][1][e] * iv);
      o[18 + e] = (uint8_t)md(s->f[t][2][e] * cu * cv); } }
  qsort(out, s->n, 27, cmp27); }
static void from_canon(const uint8_t *in, int n, S *s) { s->n = n; for (int t = 0; t < n; t++) for (int k = 0; k < 3; k++) memcpy(s->f[t][k], in + 27 * t + 9 * k, 9); }
static uint64_t hbytes(const uint8_t *b, int len) {
  uint64_t x = 1469598103934665603ULL;
  for (int e = 0; e < len; e++) { x ^= (uint64_t)b[e]; x *= 1099511628211ULL; }
  x ^= x >> 31; x *= 0x9E3779B97F4A7C15ULL; x ^= x >> 29; return x | 1; }

/* a growable set of fixed-size byte strings (open addressing, generation stamps so that it can be emptied in O(1)) */
typedef struct { int len, hb; uint64_t *hk; uint32_t *hv, *hg; uint32_t gen; uint8_t *a; size_t n, cap; } Set;
static void set_init(Set *t, int len, int hb, size_t cap) {
  t->len = len; t->hb = hb; t->hk = calloc(1ULL << hb, 8); t->hv = calloc(1ULL << hb, 4); t->hg = calloc(1ULL << hb, 4); t->gen = 1;
  t->a = malloc((size_t)len * cap); t->n = 0; t->cap = cap;
  if (!t->hk || !t->hv || !t->hg || !t->a) { fprintf(stderr, "alloc\n"); exit(1); } }
static void set_clear(Set *t) { t->gen++; t->n = 0; }
static long set_find(const Set *t, const uint8_t *b, uint64_t h) {
  uint64_t m = (1ULL << t->hb) - 1, i = (h >> 7) & m;
  while (t->hg[i] == t->gen) { if (t->hk[i] == h && !memcmp(t->a + (size_t)t->hv[i] * t->len, b, t->len)) return t->hv[i]; i = (i + 1) & m; }
  return -1; }
/* returns index if newly added, -1 if present, -2 if full */
static long set_add(Set *t, const uint8_t *b, uint64_t h) {
  if (set_find(t, b, h) >= 0) return -1;
  if (t->n >= t->cap || 2 * (t->n + 1) > (1ULL << t->hb)) return -2;
  uint64_t m = (1ULL << t->hb) - 1, i = (h >> 7) & m;
  while (t->hg[i] == t->gen) i = (i + 1) & m;
  t->hg[i] = t->gen; t->hk[i] = h; t->hv[i] = (uint32_t)t->n;
  memcpy(t->a + (size_t)t->n * t->len, b, t->len); return (long)t->n++; }
static int hb_for(size_t n) { int hb = 10; while ((1ULL << hb) < 2 * n + 16) hb++; return hb; }

static int load_txt(const char *fn, S *s) {
  FILE *f = fopen(fn, "r"); if (!f) return 0; if (fscanf(f, "%d", &s->n) != 1 || s->n < 1 || s->n > 24) { fclose(f); return 0; }
  for (int t = 0; t < s->n; t++) for (int k = 0; k < 3; k++) for (int e = 0; e < 9; e++) { int v; if (fscanf(f, "%d", &v) != 1) { fclose(f); return 0; } s->f[t][k][e] = (uint8_t)md(v); }
  fclose(f); return 1; }
static void save_txt(const char *fn, const S *s) {
  FILE *f = fopen(fn, "w"); if (!f) return; fprintf(f, "%d\n", s->n);
  for (int t = 0; t < s->n; t++) { for (int k = 0; k < 3; k++) for (int e = 0; e < 9; e++) fprintf(f, "%d ", s->f[t][k][e]); fprintf(f, "\n"); }
  fclose(f); }
/* read a .bin of canonical rank-23 states (count = size / 621) */
static uint8_t *load_bin(const char *fn, size_t *cnt) {
  *cnt = 0; if (!strcmp(fn, "-")) return malloc(1);
  FILE *f = fopen(fn, "rb"); if (!f) return NULL; fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
  if (sz < 0 || sz % SB23) { fclose(f); return NULL; }
  uint8_t *b = malloc(sz ? (size_t)sz : 1); if (!b || fread(b, 1, sz, f) != (size_t)sz) { fclose(f); return NULL; }
  fclose(f); *cnt = (size_t)sz / SB23; return b; }
/* a stored state must be a valid canonical rank-23 scheme mod p with non-zero factors */
static int valid23(const uint8_t *cb) {
  S s; from_canon(cb, 23, &s); for (int t = 0; t < 23; t++) if (iszero(s.f[t][0]) || iszero(s.f[t][1]) || iszero(s.f[t][2])) return 0;
  for (int e = 0; e < SB23; e++) if (cb[e] >= P) return 0;
  uint8_t c2[SB23]; canon(&s, c2); if (memcmp(c2, cb, SB23)) return 0;
  return violations(&s) == 0; }

static const char *OUT; static const char *status = NULL; static S leadS; static int LEAD;
static void stop(const char *st, const S *s) { if (!status) { status = st; leadS = *s; } }
static void finish_files(void) {
  char fn[1024];
  if (status && !strcmp(status, "LEAD")) { snprintf(fn, sizeof fn, "%s/lead.txt", OUT); save_txt(fn, &leadS); }
  if (status && !strcmp(status, "RANKDROP")) { snprintf(fn, sizeof fn, "%s/rankdrop.txt", OUT); save_txt(fn, &leadS); } }

/* ---------------- close ---------------- */
static int do_close(int argc, char **argv) {
  if (argc < 8) { fprintf(stderr, "usage: exc19 close H.bin SRC outdir CAP23 MAXS LEAD\n"); return 1; }
  OUT = argv[4]; int CAP = atoi(argv[5]); long MAXS = atol(argv[6]); LEAD = atoi(argv[7]);
  size_t nh, ns; uint8_t *H = load_bin(argv[2], &nh); if (!H) { fprintf(stderr, "bad H\n"); return 1; }
  uint8_t *SRC; S st;
  size_t L = strlen(argv[3]);
  if (L > 4 && !strcmp(argv[3] + L - 4, ".txt")) {
    if (!load_txt(argv[3], &st) || st.n != 23 || violations(&st)) { fprintf(stderr, "bad or invalid start\n"); return 1; }
    for (int t = 0; t < 23; t++) if (iszero(st.f[t][0]) || iszero(st.f[t][1]) || iszero(st.f[t][2])) { fprintf(stderr, "start has a zero factor\n"); return 1; }
    SRC = malloc(SB23); canon(&st, SRC); ns = 1;
  } else { SRC = load_bin(argv[3], &ns); if (!SRC) { fprintf(stderr, "bad SRC\n"); return 1; } }
  for (size_t q = 0; q < nh; q++) if (!valid23(H + q * SB23)) { fprintf(stderr, "H state %zu invalid\n", q); return 1; }
  for (size_t q = 0; q < ns; q++) if (!valid23(SRC + q * SB23)) { fprintf(stderr, "SRC state %zu invalid\n", q); return 1; }
  Set hs; set_init(&hs, SB23, hb_for(nh), nh ? nh : 1);
  for (size_t q = 0; q < nh; q++) set_add(&hs, H + q * SB23, hbytes(H + q * SB23, SB23));
  free(H);
  Set ad; set_init(&ad, SB23, hb_for((size_t)MAXS), (size_t)MAXS);
  long edges = 0, overcap = 0, rankdrops = 0; int minsup = 999; long hist[700] = {0}; clock_t c0 = clock();   /* edges: generated within-cap neighbours (each undirected edge twice) */
  for (size_t q = 0; q < ns && !status; q++) {
    const uint8_t *cb = SRC + q * SB23; uint64_t h = hbytes(cb, SB23);
    if (set_find(&hs, cb, h) >= 0) continue;
    S s; from_canon(cb, 23, &s);
    if (reducible(&s)) { rankdrops++; stop("RANKDROP", &s); break; }   /* a reducible source is a rank drop; the source itself is saved */
    long x = set_add(&ad, cb, h); if (x == -2) { status = "TRUNCATED"; break; }
    if (x >= 0) { int sp = support(&s); hist[sp]++; if (sp < minsup) minsup = sp; } }   /* sources are not leads: starts are checked by
                                                                                         the driver, returns by expand */
  size_t head = 0; uint8_t cb[SB23];
  while (!status && head < ad.n) {
    S s; from_canon(ad.a + head * SB23, 23, &s); int n = s.n;
    for (int i = 0; i < n && !status; i++) for (int j = 0; j < n && !status; j++) if (i != j) for (int k = 0; k < 3 && !status; k++) {
      if (!prop(s.f[i][k], s.f[j][k])) continue;
      for (int sw = 0; sw < 2 && !status; sw++) for (int Lm = 1; Lm < P && !status; Lm++) {
        int a = (k + 1) % 3, b = (k + 2) % 3; if (sw) { int tt = a; a = b; b = tt; }
        S c = s; flip_at(&c, i, j, k, a, b, Lm);
        if (c.n < 23 || reducible(&c)) { rankdrops++; stop("RANKDROP", &c); break; }
        int sp = support(&c);
        if (CAP > 0 && sp > CAP) { overcap++; continue; }
        canon(&c, cb); uint64_t h = hbytes(cb, SB23);
        if (set_find(&hs, cb, h) >= 0) { edges++; continue; }
        long x = set_add(&ad, cb, h);
        if (x == -1) { edges++; continue; }
        if (x == -2) { status = "TRUNCATED"; break; }
        edges++; hist[sp]++; if (sp < minsup) minsup = sp;
        if (sp <= LEAD) { stop("LEAD", &c); break; } } }
    if (!status) head++; }
  if (!status) status = "CLOSED";
  char fn[1024]; snprintf(fn, sizeof fn, "%s/add.bin", OUT); FILE *f = fopen(fn, "wb"); if (!f) return 1;
  if (ad.n && fwrite(ad.a, SB23, ad.n, f) != ad.n) return 1;
  fclose(f);
  finish_files();
  snprintf(fn, sizeof fn, "%s/summary.json", OUT); FILE *jf = fopen(fn, "w"); if (!jf) return 1;
  fprintf(jf, "{\"mode\": \"close\", \"p\": %d, \"cap23\": %d, \"maxs\": %ld, \"lead\": %d, \"status\": \"%s\", \"h_in\": %zu, \"src\": %zu, \"added\": %zu, \"expanded\": %zu, \"edges\": %ld, \"overcap\": %ld, \"rank_drops\": %ld, \"min_support_added\": %d, \"cpu_s\": %.1f, \"hist\": {",
          P, CAP, MAXS, LEAD, status, nh, ns, ad.n, head, edges, overcap, rankdrops, minsup == 999 ? -1 : minsup, (double)(clock() - c0) / CLOCKS_PER_SEC);
  int first = 1; for (int x = 0; x < 700; x++) if (hist[x]) { fprintf(jf, "%s\"%d\": %ld", first ? "" : ", ", x, hist[x]); first = 0; }
  fprintf(jf, "}}\n"); fclose(jf);
  printf("%s added %zu edges %ld min_support_added %d\n", status, ad.n, edges, minsup == 999 ? -1 : minsup);
  return 0; }

/* ---------------- expand ---------------- */
static Set HS, NEWS, X24, RET; static int CAP23, CAP24, F; static long MAX24;
static long c_plus = 0, c_plus_deg = 0, c_plus_over = 0, c_flip24 = 0, c_flip24_over = 0, c_ret_flip = 0, c_ret_red = 0, c_ret_over = 0,
            c_ret_inH = 0, c_ret = 0, c_rank = 0, c_lvl[16]; static int minsup_new = 999, minsup_ret = 999; static long hist_new[700];
static FILE *RF; static uint32_t ROOT;
/* a rank-23 state returned by an excursion */
static void returned(S *y) {
  if (y->n < 23 || reducible(y)) { c_rank++; stop("RANKDROP", y); return; }
  int sp = support(y);
  if (CAP23 > 0 && sp > CAP23) { c_ret_over++; return; }
  c_ret++; if (sp < minsup_ret) minsup_ret = sp;
  uint8_t cb[SB23]; canon(y, cb); uint64_t h = hbytes(cb, SB23);
  if (RF) { long x = set_add(&RET, cb, h); if (x == -2) { status = "TRUNCATED"; return; } if (x >= 0) { fwrite(&ROOT, 4, 1, RF); fwrite(cb, 1, SB23, RF); } }
  if (set_find(&HS, cb, h) >= 0) { c_ret_inH++; return; }
  long x = set_add(&NEWS, cb, h);
  if (x == -2) { status = "TRUNCATED"; return; }
  if (x >= 0) { hist_new[sp]++; if (sp < minsup_new) minsup_new = sp; if (sp <= LEAD) stop("LEAD", y); } }
/* all returns and successors of a rank-24 state x at level d */
static void visit24(const S *x, int d) {
  for (int i = 0; i < x->n && !status; i++) for (int j = i + 1; j < x->n && !status; j++)
    for (int k = 0; k < 3 && !status; k++) { int k1 = (k + 1) % 3, k2 = (k + 2) % 3;
      if (!(prop(x->f[i][k1], x->f[j][k1]) && prop(x->f[i][k2], x->f[j][k2]))) continue;
      S y = *x; merge(&y, i, j, k); c_ret_red++; returned(&y); }
  if (d >= F) return;
  uint8_t cb[SB24];
  for (int i = 0; i < x->n && !status; i++) for (int j = 0; j < x->n && !status; j++) if (i != j) for (int k = 0; k < 3 && !status; k++) {
    if (!prop(x->f[i][k], x->f[j][k])) continue;
    for (int sw = 0; sw < 2 && !status; sw++) for (int Lm = 1; Lm < P && !status; Lm++) {
      int a = (k + 1) % 3, b = (k + 2) % 3; if (sw) { int tt = a; a = b; b = tt; }
      S c = *x; flip_at(&c, i, j, k, a, b, Lm); c_flip24++;
      if (c.n < 24) { c_ret_flip++; returned(&c); continue; }
      if (support(&c) > CAP24) { c_flip24_over++; continue; }
      canon(&c, cb); long r = set_add(&X24, cb, hbytes(cb, SB24));
      if (r == -2) { status = "TRUNCATED"; return; }
      if (r >= 0) c_lvl[d + 1]++; } } }
static int do_expand(int argc, char **argv) {
  if (argc < 12) { fprintf(stderr, "usage: exc19 expand H.bin ROOTS.bin shard nshard outdir CAP23 CAP24 F LEAD MAX24\n"); return 1; }
  int shard = atoi(argv[4]), nshard = atoi(argv[5]); OUT = argv[6]; CAP23 = atoi(argv[7]); CAP24 = atoi(argv[8]); F = atoi(argv[9]);
  LEAD = atoi(argv[10]); MAX24 = atol(argv[11]);
  if (nshard < 1 || shard < 0 || shard >= nshard || F < 0 || F > 15 || CAP24 < 1 || MAX24 < 1) { fprintf(stderr, "bad arguments\n"); return 1; }
  size_t nh, nr; uint8_t *H = load_bin(argv[2], &nh), *RT = load_bin(argv[3], &nr);
  if (!H || !RT) { fprintf(stderr, "bad input files\n"); return 1; }
  for (size_t q = 0; q < nh; q++) if (!valid23(H + q * SB23)) { fprintf(stderr, "H state %zu invalid\n", q); return 1; }
  set_init(&HS, SB23, hb_for(nh), nh ? nh : 1);
  for (size_t q = 0; q < nh; q++) set_add(&HS, H + q * SB23, hbytes(H + q * SB23, SB23));
  free(H);
  for (size_t q = 0; q < nr; q++) { if (!valid23(RT + q * SB23)) { fprintf(stderr, "root %zu invalid\n", q); return 1; }
    if (set_find(&HS, RT + q * SB23, hbytes(RT + q * SB23, SB23)) < 0) { fprintf(stderr, "root %zu not in H\n", q); return 1; } }
  set_init(&NEWS, SB23, 22, 2000000); set_init(&X24, SB24, hb_for((size_t)MAX24), (size_t)MAX24);
  char fn[1024]; int rd = getenv("RETDUMP") && atoi(getenv("RETDUMP"));
  FILE *XF = NULL;
  if (rd) { snprintf(fn, sizeof fn, "%s/returns.bin", OUT); RF = fopen(fn, "wb"); if (!RF) return 1; set_init(&RET, SB23, 22, 2000000);
            snprintf(fn, sizeof fn, "%s/x24.bin", OUT); XF = fopen(fn, "wb"); if (!XF) return 1; }
  /* X24DISTINCT=1: count the distinct rank-24 states over all roots of the shard (64-bit hashes, at most 2^25 of them) */
  int xd = getenv("X24DISTINCT") && atoi(getenv("X24DISTINCT")); uint64_t *XH = NULL; long xdn = 0; int xdcap = 0;
  if (xd) { XH = calloc(1ULL << 26, 8); if (!XH) { fprintf(stderr, "alloc\n"); return 1; } }
  clock_t c0 = clock(); long roots = 0; long max24 = 0, roots_active = 0, roots_unsat = 0; int act_min = 999, act_max = -1;
  uint8_t cb[SB24];
  for (size_t q = 0; q < nr && !status; q++) {
    if ((long)(q % nshard) != shard) continue;
    roots++; ROOT = (uint32_t)q; if (rd) set_clear(&RET);
    S h; from_canon(RT + q * SB23, 23, &h);
    set_clear(&X24);
    for (int i = 0; i < 23 && !status; i++) for (int j = 0; j < 23 && !status; j++) if (i != j) for (int r = 0; r < 6 && !status; r++)
      for (int l = 1; l < P && !status; l++) for (int m = 1; m < P && !status; m++) {
        S x = h; c_plus++;
        if (!plus_at(&x, i, j, PERM[r], l, m)) { c_plus_deg++; continue; }
        if (support(&x) > CAP24) { c_plus_over++; continue; }
        canon(&x, cb); long a = set_add(&X24, cb, hbytes(cb, SB24));
        if (a == -2) { status = "TRUNCATED"; break; }
        if (a >= 0) c_lvl[0]++; }
    if (X24.n) { roots_active++; int sh = support(&h); if (sh < act_min) act_min = sh; if (sh > act_max) act_max = sh; }
    /* breadth-first by level: states [lv[d], lv[d+1]) of X24 are level d */
    size_t lv[18]; lv[0] = 0;
    for (int d = 0; d <= F && !status; d++) {
      size_t hi = X24.n;
      for (size_t t = lv[d]; t < hi && !status; t++) { S x; from_canon(X24.a + t * SB24, 24, &x); visit24(&x, d); }
      lv[d + 1] = hi; }
    if (!status && F >= 1 && X24.n > lv[F]) roots_unsat++;          /* level F is not empty: deeper flips might reach new states */
    if (!status && F == 0 && X24.n) roots_unsat++;
    if (XF && !status) for (int d = 0; d <= F; d++) for (size_t t = lv[d]; t < (d < F ? lv[d + 1] : X24.n); t++) {
      uint8_t dd = (uint8_t)d; fwrite(&ROOT, 4, 1, XF); fwrite(&dd, 1, 1, XF); fwrite(X24.a + t * SB24, 1, SB24, XF); }
    if (xd && !status) for (size_t t = 0; t < X24.n && !xdcap; t++) {
      uint64_t hh = hbytes(X24.a + t * SB24, SB24), m = (1ULL << 26) - 1, i = (hh >> 7) & m;
      while (XH[i] && XH[i] != hh) i = (i + 1) & m;
      if (!XH[i]) { XH[i] = hh; if (++xdn >= (1L << 25)) xdcap = 1; } }
    if ((long)X24.n > max24) max24 = (long)X24.n;
    if ((roots & 15) == 0) fprintf(stderr, "[%.0fs] roots %ld new %zu x24 %zu\n", (double)(clock() - c0) / CLOCKS_PER_SEC, roots, NEWS.n, X24.n); }
  if (!status) status = "CLOSED";
  if (RF) fclose(RF);
  if (XF) fclose(XF);
  snprintf(fn, sizeof fn, "%s/new.bin", OUT); FILE *f = fopen(fn, "wb"); if (!f) return 1;
  if (NEWS.n && fwrite(NEWS.a, SB23, NEWS.n, f) != NEWS.n) return 1;
  fclose(f);
  finish_files();
  snprintf(fn, sizeof fn, "%s/summary.json", OUT); FILE *jf = fopen(fn, "w"); if (!jf) return 1;
  fprintf(jf, "{\"mode\": \"expand\", \"p\": %d, \"cap23\": %d, \"cap24\": %d, \"f\": %d, \"lead\": %d, \"max24\": %ld, \"shard\": %d, \"nshard\": %d, \"status\": \"%s\", \"h_in\": %zu, \"roots_in\": %zu, \"roots\": %ld, \"plus\": %ld, \"plus_degenerate\": %ld, \"plus_overcap\": %ld, \"flips24\": %ld, \"flips24_overcap\": %ld, \"returns\": %ld, \"returns_by_flip\": %ld, \"returns_by_reduction\": %ld, \"returns_overcap\": %ld, \"returns_in_h\": %ld, \"rank_drops\": %ld, \"new\": %zu, \"min_support_new\": %d, \"min_support_returned\": %d, \"max_x24_per_root\": %ld, \"roots_active\": %ld, \"active_support_min\": %d, \"active_support_max\": %d, \"roots_unsaturated\": %ld, \"x24_distinct\": %ld, \"x24_distinct_capped\": %d, \"cpu_s\": %.1f, \"levels\": [",
          P, CAP23, CAP24, F, LEAD, MAX24, shard, nshard, status, nh, nr, roots, c_plus, c_plus_deg, c_plus_over, c_flip24, c_flip24_over, c_ret, c_ret_flip, c_ret_red, c_ret_over, c_ret_inH, c_rank, NEWS.n,
          minsup_new == 999 ? -1 : minsup_new, minsup_ret == 999 ? -1 : minsup_ret, max24, roots_active, act_min == 999 ? -1 : act_min, act_max,
          roots_unsat, xd ? xdn : -1, xdcap, (double)(clock() - c0) / CLOCKS_PER_SEC);
  for (int d = 0; d <= F; d++) fprintf(jf, "%s%ld", d ? ", " : "", c_lvl[d]);
  fprintf(jf, "], \"hist_new\": {");
  int first = 1; for (int x = 0; x < 700; x++) if (hist_new[x]) { fprintf(jf, "%s\"%d\": %ld", first ? "" : ", ", x, hist_new[x]); first = 0; }
  fprintf(jf, "}}\n"); fclose(jf);
  printf("%s roots %ld returns %ld new %zu min_support_new %d\n", status, roots, c_ret, NEWS.n, minsup_new == 999 ? -1 : minsup_new);
  return 0; }

int main(int argc, char **argv) {
  for (int i = 0; i < 9; i++) for (int j = 0; j < 9; j++) for (int k = 0; k < 9; k++) TG[81 * i + 9 * j + k] = ((i % 3) == (j / 3) && (j % 3) == (k / 3) && (k % 3) == (i / 3));
#ifdef TESTTG
  /* test build only: the target tensor is read from $TG19 (729 integers), so that a reducible rank-23 state can be planted */
  { const char *tf = getenv("TG19"); if (tf) { FILE *f = fopen(tf, "r"); if (!f) return 1; for (int e = 0; e < 729; e++) { int v; if (fscanf(f, "%d", &v) != 1) return 1; TG[e] = (uint8_t)md(v); } fclose(f); } }
#endif
  INV[0] = 0; for (int a = 1; a < P; a++) for (int b = 1; b < P; b++) if ((a * b) % P == 1) INV[a] = b;
  if (argc >= 2 && !strcmp(argv[1], "close")) return do_close(argc, argv);
  if (argc >= 2 && !strcmp(argv[1], "expand")) return do_expand(argc, argv);
  fprintf(stderr, "usage: exc19 close|expand ...\n"); return 1; }
