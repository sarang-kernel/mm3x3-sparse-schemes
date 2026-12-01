// Exact pricing over ALL ternary rank-1 products u(x)v(x)w, u,v,w in {-1,0,1}^9 (u,v sign-normalised: first nonzero = +1).
// Reduced cost of column (u,v,w):  base(u,v) + OFF + sum_k [w_k!=0]*(ALPHA - w_k*g_k),  g_k = sum_{i,j} u_i v_j y[81i+9j+k]
// For fixed (u,v) the optimal w is w_k = sign(g_k) if |g_k| > ALPHA (else 0)  -> exact minimum over w.
//   mode "rank":    base = 1,                    ALPHA = 0   (column cost 1)
//   mode "support": base = nnz(u)+nnz(v),        ALPHA = 1   (column cost = nnz(u)+nnz(v)+nnz(w))
//   mode "mixed":   base = BETA + nnz(u)+nnz(v), ALPHA = 1   (column cost = BETA + support)
// Usage: price y.txt mode OFF K out.txt [BETA]     (y.txt: 729 doubles)
// Writes up to K columns with the most negative reduced cost: "rc u0..u8 v0..v8 w0..w8"; prints "globalmin count".
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define N3 19683
typedef struct { double rc; signed char x[27]; } Col;
static double y[729];
static signed char D[N3][9]; static int NZ[N3], FS[N3];
static void push(Col *h, int *n, int K, double rc, const signed char *u, const signed char *v, const double *g, double alpha) {
  if (*n == K && rc >= h[K-1].rc) return;
  int p = (*n < K) ? (*n)++ : K-1;
  while (p > 0 && h[p-1].rc > rc) { h[p] = h[p-1]; p--; }
  h[p].rc = rc; memcpy(h[p].x, u, 9); memcpy(h[p].x+9, v, 9);
  for (int k = 0; k < 9; k++) h[p].x[18+k] = (fabs(g[k]) > alpha + 1e-12) ? (g[k] > 0 ? 1 : -1) : 0;
}
int main(int argc, char **argv) {
  if (argc < 6) { fprintf(stderr, "usage: price y.txt mode OFF K out.txt [BETA]\n"); return 1; }
  FILE *f = fopen(argv[1], "r"); for (int i = 0; i < 729; i++) if (fscanf(f, "%lf", &y[i]) != 1) { fprintf(stderr, "bad y\n"); return 1; } fclose(f);
  int mode = !strcmp(argv[2], "rank") ? 0 : !strcmp(argv[2], "support") ? 1 : 2;
  double OFF = atof(argv[3]); int K = atoi(argv[4]); double BETA = argc > 6 ? atof(argv[6]) : 0;
  double alpha = mode == 0 ? 0.0 : 1.0;
  for (int n = 0; n < N3; n++) { int t = n, nz = 0, fs = 0; for (int d = 0; d < 9; d++) { int v = t % 3 - 1; t /= 3; D[n][d] = v; if (v) { nz++; if (!fs) fs = v; } } NZ[n] = nz; FS[n] = fs; }
  int T = omp_get_max_threads(); Col *H = calloc((size_t)T * K, sizeof(Col)); int *HN = calloc(T, sizeof(int));
  double gmin = 1e300;
  #pragma omp parallel for schedule(dynamic, 16) reduction(min:gmin)
  for (int a = 0; a < N3; a++) {
    if (FS[a] != 1) continue;
    int tid = omp_get_thread_num(); const signed char *u = D[a];
    double M[9][9];  // M[j][k] = sum_i u_i y[81i+9j+k]
    for (int j = 0; j < 9; j++) for (int k = 0; k < 9; k++) { double s = 0; for (int i = 0; i < 9; i++) if (u[i]) s += u[i] * y[81*i + 9*j + k]; M[j][k] = s; }
    for (int b = 0; b < N3; b++) {
      if (FS[b] != 1) continue;
      const signed char *v = D[b]; double g[9] = {0};
      for (int j = 0; j < 9; j++) if (v[j]) for (int k = 0; k < 9; k++) g[k] += v[j] * M[j][k];
      double base = mode == 0 ? 1.0 : (mode == 1 ? NZ[a] + NZ[b] : BETA + NZ[a] + NZ[b]);
      double rc = base + OFF; int any = 0;
      for (int k = 0; k < 9; k++) { double ag = fabs(g[k]); if (ag > alpha + 1e-12) { rc += alpha - ag; any = 1; } }
      if (!any) continue;   // optimal w is 0: not a column
      if (rc < gmin) gmin = rc;
      if (rc < -1e-9) push(H + (size_t)tid * K, &HN[tid], K, rc, u, v, g, alpha);
    }
  }
  Col *all = malloc(sizeof(Col) * (size_t)T * K); int m = 0;
  for (int t = 0; t < T; t++) for (int i = 0; i < HN[t]; i++) all[m++] = H[(size_t)t * K + i];
  for (int i = 1; i < m; i++) { Col c = all[i]; int p = i; while (p > 0 && all[p-1].rc > c.rc) { all[p] = all[p-1]; p--; } all[p] = c; }
  FILE *o = fopen(argv[5], "w");
  for (int i = 0; i < m && i < K; i++) { fprintf(o, "%.12g", all[i].rc); for (int q = 0; q < 27; q++) fprintf(o, " %d", all[i].x[q]); fprintf(o, "\n"); }
  fclose(o);
  printf("%.12g %d\n", gmin, m < K ? m : K);
  return 0;
}
