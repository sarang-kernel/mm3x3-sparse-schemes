/* fbp.c -- Phase 18 (27 November 2026): exhaustive mod-p flip BFS, p = P fixed at compile time (cc -O2 -DP=3 fbp.c -o fbp3).
   Written from flipbfs.c (Phase 6) with the same move set and the same canonical form:
     neighbours of a state = every flip: ordered pair i != j of products whose k-th factors are proportional (f_i[k] = c f_j[k]),
     both slot orders (a, b) of the two other factors, every multiplier L in F_p^*:
         f_i[k] <- f_j[k];  f_i[a] <- c f_i[a] + L f_j[a];  f_j[b] <- f_j[b] - L f_i[b]   (old f_i[b]),
     then products with a zero factor are deleted and reductions (two products sharing two factors up to scalars) applied.
     A neighbour of lower rank is a rank drop.  It is counted for every generated neighbour, before the visited test.
   Canonical form of a state: per product, u and v scaled so that their first non-zero coordinate is 1, w compensated; the 23 products
   (27 bytes each, values 0..p-1) sorted lexicographically.  States are stored in canonical form and compared byte by byte (the 64-bit
   hash only locates the slot), so two different states are never identified.
   Usage: fbp start outdir CAP MAXS LEAD
     start: "n" then n lines of 27 integers (reduced mod p on input); CAP: support cap, 0 = none; MAXS: state limit;
     LEAD: a state other than the start of support <= LEAD stops the run (status LEAD); a rank drop stops it too (status RANKDROP),
     including a start that admits a reduction (unless compiled with -DSKIP_START_REDUCE, used only by the tests).
     Environment DUMP=1: write outdir/states.bin (canonical states in BFS order, 621 bytes each).
   Output: outdir/summary.json (one JSON object), outdir/hashes.bin (uint64 hash of each state, BFS order), outdir/minsup.txt,
     outdir/lead.txt or outdir/rankdrop.txt when the run stops on a lead.  Exit 0 on CLOSED/TRUNCATED/LEAD/RANKDROP, 1 on bad input. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#ifndef P
#define P 3
#endif
#ifndef R23
#define R23 23   /* rank of the states; the tests build a copy with -DR23=24 */
#endif
#define MAXT 24
#define SB (R23 * 27)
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
/* c in F_p^* with a == c*b and the same zero pattern, else 0 */
static int prop(const uint8_t *a, const uint8_t *b) {
  int c = 0;
  for (int e = 0; e < 9; e++) {
    if (!b[e]) { if (a[e]) return 0; continue; }
    if (!a[e]) return 0;
    int cc = md(a[e] * INV[b[e]]);
    if (!c) c = cc; else if (cc != c) return 0; }
  return c; }
static void del(S *s, int t) { s->n--; if (t != s->n) memcpy(s->f[t], s->f[s->n], sizeof s->f[t]); }
static void reduce_(S *s) {
  int again = 1;
  while (again) { again = 0;
    for (int i = 0; i < s->n && !again; i++) for (int j = i + 1; j < s->n && !again; j++) for (int k = 0; k < 3; k++) {
      int k1 = (k + 1) % 3, k2 = (k + 2) % 3;
      int c1 = prop(s->f[i][k1], s->f[j][k1]); if (!c1) continue;
      int c2 = prop(s->f[i][k2], s->f[j][k2]); if (!c2) continue;
      for (int e = 0; e < 9; e++) s->f[j][k][e] = (uint8_t)md(s->f[j][k][e] + s->f[i][k][e] * c1 * c2);
      int jz = iszero(s->f[j][k]);
      del(s, i);
      if (jz) { int jj = (j == s->n) ? i : j; del(s, jj); }
      again = 1; break; } } }
static void flip_at(S *s, int i, int j, int k, int a, int b, int L) {
  int c = prop(s->f[i][k], s->f[j][k]);
  memcpy(s->f[i][k], s->f[j][k], 9);
  uint8_t yi[9]; memcpy(yi, s->f[i][b], 9);
  for (int e = 0; e < 9; e++) s->f[i][a][e] = (uint8_t)md(s->f[i][a][e] * c + L * s->f[j][a][e]);
  for (int e = 0; e < 9; e++) s->f[j][b][e] = (uint8_t)md(s->f[j][b][e] - L * yi[e]);
  for (int t = s->n - 1; t >= 0; t--) if (iszero(s->f[t][0]) || iszero(s->f[t][1]) || iszero(s->f[t][2])) del(s, t); }
static int first_nz(const uint8_t *v) { for (int e = 0; e < 9; e++) if (v[e]) return v[e]; return 0; }
static int cmp27(const void *x, const void *y) { return memcmp(x, y, 27); }
/* canonical bytes of a rank-23 state */
static void canon(const S *s, uint8_t *out) {
  for (int t = 0; t < s->n; t++) {
    int cu = first_nz(s->f[t][0]), cv = first_nz(s->f[t][1]); int iu = INV[cu], iv = INV[cv];
    uint8_t *o = out + 27 * t;
    for (int e = 0; e < 9; e++) { o[e] = (uint8_t)md(s->f[t][0][e] * iu); o[9 + e] = (uint8_t)md(s->f[t][1][e] * iv);
      o[18 + e] = (uint8_t)md(s->f[t][2][e] * cu * cv); } }
  qsort(out, s->n, 27, cmp27); }
static void from_canon(const uint8_t *in, S *s) { s->n = R23; for (int t = 0; t < R23; t++) for (int k = 0; k < 3; k++) memcpy(s->f[t][k], in + 27 * t + 9 * k, 9); }
static uint64_t hbytes(const uint8_t *b) {
  uint64_t x = 1469598103934665603ULL;
  for (int e = 0; e < SB; e++) { x ^= (uint64_t)b[e]; x *= 1099511628211ULL; }
  x ^= x >> 31; x *= 0x9E3779B97F4A7C15ULL; x ^= x >> 29; return x | 1; }
static int HB; static uint64_t *HK; static uint32_t *HV; static uint8_t *Q;
static long hfind(uint64_t h, const uint8_t *c) {
  uint64_t m = (1ULL << HB) - 1, i = (h >> 7) & m;
  while (HK[i]) { if (HK[i] == h && !memcmp(Q + (size_t)HV[i] * SB, c, SB)) return HV[i]; i = (i + 1) & m; }
  return -1; }
static void hput(uint64_t h, uint32_t idx) { uint64_t m = (1ULL << HB) - 1, i = (h >> 7) & m; while (HK[i]) i = (i + 1) & m; HK[i] = h; HV[i] = idx; }
static int load(const char *fn, S *s) {
  FILE *f = fopen(fn, "r"); if (!f) return 0; if (fscanf(f, "%d", &s->n) != 1 || s->n < 1 || s->n > MAXT) { fclose(f); return 0; }
  for (int t = 0; t < s->n; t++) for (int k = 0; k < 3; k++) for (int e = 0; e < 9; e++) { int v; if (fscanf(f, "%d", &v) != 1) { fclose(f); return 0; } s->f[t][k][e] = (uint8_t)md(v); }
  fclose(f); return 1; }
static void save(const char *fn, const S *s) {
  FILE *f = fopen(fn, "w"); if (!f) return; fprintf(f, "%d\n", s->n);
  for (int t = 0; t < s->n; t++) { for (int k = 0; k < 3; k++) for (int e = 0; e < 9; e++) fprintf(f, "%d ", s->f[t][k][e]); fprintf(f, "\n"); }
  fclose(f); }
int main(int argc, char **argv) {
  if (argc < 6) { fprintf(stderr, "usage: fbp start outdir CAP MAXS LEAD\n"); return 1; }
  for (int i = 0; i < 9; i++) for (int j = 0; j < 9; j++) for (int k = 0; k < 9; k++) TG[81 * i + 9 * j + k] = ((i % 3) == (j / 3) && (j % 3) == (k / 3) && (k % 3) == (i / 3));
  INV[0] = 0; for (int a = 1; a < P; a++) for (int b = 1; b < P; b++) if ((a * b) % P == 1) INV[a] = b;
  S start; if (!load(argv[1], &start) || start.n != R23 || violations(&start)) { fprintf(stderr, "bad or invalid start\n"); return 1; }
  for (int t = 0; t < R23; t++) if (iszero(start.f[t][0]) || iszero(start.f[t][1]) || iszero(start.f[t][2])) { fprintf(stderr, "start has a zero factor\n"); return 1; }
  const char *out = argv[2]; int CAP = atoi(argv[3]); long MAXS = atol(argv[4]); int LEAD = atoi(argv[5]); int dump = getenv("DUMP") && atoi(getenv("DUMP"));
  HB = 10; while ((1L << HB) < 2 * MAXS + 16) HB++;
  HK = calloc(1ULL << HB, 8); HV = calloc(1ULL << HB, 4); Q = malloc((size_t)SB * MAXS);
  if (!HK || !HV || !Q) { fprintf(stderr, "alloc\n"); return 1; }
  char fn[1024]; snprintf(fn, sizeof fn, "%s/hashes.bin", out); FILE *hf = fopen(fn, "wb");
  FILE *sf = NULL; if (dump) { snprintf(fn, sizeof fn, "%s/states.bin", out); sf = fopen(fn, "wb"); }
  if (!hf || (dump && !sf)) { fprintf(stderr, "cannot write %s\n", out); return 1; }
  long head = 0, tail = 0, edges = 0, rankdrops = 0, overcap = 0; long hist[700] = {0}; int minsup = 999, minsup_new = 999;
  const char *status = NULL; S lead; time_t t0 = time(NULL); clock_t c0 = clock();
  uint8_t cb[SB];
  canon(&start, cb); { uint64_t h = hbytes(cb); memcpy(Q, cb, SB); hput(h, 0); fwrite(&h, 8, 1, hf); if (sf) fwrite(cb, 1, SB, sf); }
  tail = 1; { int s0 = support(&start); hist[s0]++; minsup = s0; }   /* the start itself is never a lead */
#ifndef SKIP_START_REDUCE
  { S tmp = start; reduce_(&tmp); if (tmp.n < R23) { rankdrops++; status = "RANKDROP"; lead = tmp; } }   /* a reducible start is a rank drop */
#endif
  while (!status && head < tail) {
    S s; from_canon(Q + (size_t)head * SB, &s); int n = s.n;
    for (int i = 0; i < n && !status; i++) for (int j = 0; j < n && !status; j++) if (i != j) for (int k = 0; k < 3 && !status; k++) {
      if (!prop(s.f[i][k], s.f[j][k])) continue;
      for (int sw = 0; sw < 2 && !status; sw++) for (int L = 1; L < P && !status; L++) {
        int a = (k + 1) % 3, b = (k + 2) % 3; if (sw) { int tt = a; a = b; b = tt; }
        S c = s; flip_at(&c, i, j, k, a, b, L); reduce_(&c);
        if (c.n < R23) { rankdrops++; status = "RANKDROP"; lead = c; break; }
        if (c.n > R23) continue;
        int sup = support(&c);
        if (CAP > 0 && sup > CAP) { overcap++; continue; }
        canon(&c, cb); uint64_t h = hbytes(cb); long idx = hfind(h, cb);
        if (idx >= 0) { if (idx > head) edges++; continue; }
        if (tail >= MAXS) { status = "TRUNCATED"; break; }
        memcpy(Q + (size_t)tail * SB, cb, SB); hput(h, (uint32_t)tail); fwrite(&h, 8, 1, hf); if (sf) fwrite(cb, 1, SB, sf);
        tail++; edges++; hist[sup]++;
        if (sup < minsup) minsup = sup;
        if (sup < minsup_new) minsup_new = sup;
        if (sup <= LEAD) { status = "LEAD"; from_canon(cb, &lead); break; } } }
    if (!status) head++;
    if ((head & 65535) == 0 && !status) { fprintf(stderr, "[%lds] visited %ld frontier %ld edges %ld\n", (long)difftime(time(NULL), t0), head, tail - head, edges); }
  }
  if (!status) status = "CLOSED";
  fclose(hf); if (sf) fclose(sf);
  if (!strcmp(status, "LEAD")) { snprintf(fn, sizeof fn, "%s/lead.txt", out); save(fn, &lead); }
  if (!strcmp(status, "RANKDROP")) { snprintf(fn, sizeof fn, "%s/rankdrop.txt", out); save(fn, &lead); }
  { S m; for (long q = 0; q < tail; q++) { from_canon(Q + (size_t)q * SB, &m); if (support(&m) == minsup) { snprintf(fn, sizeof fn, "%s/minsup.txt", out); save(fn, &m); break; } } }
  snprintf(fn, sizeof fn, "%s/summary.json", out); FILE *jf = fopen(fn, "w"); if (!jf) return 1;
  fprintf(jf, "{\"p\": %d, \"cap\": %d, \"maxs\": %ld, \"lead\": %d, \"status\": \"%s\", \"size\": %ld, \"expanded\": %ld, \"edges\": %ld, \"overcap\": %ld, \"rank_drops\": %ld, \"min_support\": %d, \"min_support_new\": %d, \"cpu_s\": %.1f, \"wall_s\": %ld, \"hist\": {",
          P, CAP, MAXS, LEAD, status, tail, head, edges, overcap, rankdrops, minsup, minsup_new == 999 ? -1 : minsup_new, (double)(clock() - c0) / CLOCKS_PER_SEC, (long)difftime(time(NULL), t0));
  int first = 1; for (int x = 0; x < 700; x++) if (hist[x]) { fprintf(jf, "%s\"%d\": %ld", first ? "" : ", ", x, hist[x]); first = 0; }
  fprintf(jf, "}}\n"); fclose(jf);
  printf("%s size %ld edges %ld rank_drops %ld min_support %d\n", status, tail, edges, rankdrops, minsup);
  return 0; }
