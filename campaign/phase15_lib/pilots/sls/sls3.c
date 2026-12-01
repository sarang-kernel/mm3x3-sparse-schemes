/* sls3.c -- prototype: focused stochastic local search on the Brent equations of <3,3,3> modulo 3 with a support cap.
 *
 * State: R rank-one terms u_r (x) v_r (x) w_r with entries in {0,1,2}; residual E = T - sum_r u_r v_r w_r (mod 3),
 * T the matrix multiplication tensor (cells (3x+y, 3y+z, 3z+x)).  Cost = number of nonzero residual cells.
 * Step: pick a nonzero residual cell (a,b,c) at random; candidates are the single-coefficient changes of u_r[a], v_r[b]
 * or w_r[c] (r = 0..R-1, two new values each) that keep the total support <= S; with probability NOISE take a random
 * candidate, else one of minimal cost change (random tie).  Restart from a fresh random state after MAXF steps without
 * a new best cost.  Prints one line per solution (cost 0) with its support and the number of nonzero products.
 *
 * usage: sls3 R S seconds seed [noise=0.2] [maxf=200000] [start_support_per_product=6]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>

#define RMAXX 32
static int R, S;
static int8_t F[RMAXX][3][9];      /* F[r][0]=u, [1]=v, [2]=w */
static int8_t E[9][9][9];
static int cost, supp;
static uint64_t rs;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int rndi(int n) { return (int)(rnd() % (uint64_t)n); }
static inline double rndu(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static void target(int8_t T[9][9][9]) {
    memset(T, 0, 729);
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) for (int z = 0; z < 3; z++) T[3*x+y][3*y+z][3*z+x] = 1;
}

static void recompute(void) {
    int8_t T[9][9][9]; target(T);
    static int acc[9][9][9]; memset(acc, 0, sizeof acc);
    for (int r = 0; r < R; r++)
        for (int a = 0; a < 9; a++) if (F[r][0][a])
            for (int b = 0; b < 9; b++) if (F[r][1][b])
                for (int c = 0; c < 9; c++) if (F[r][2][c]) acc[a][b][c] += F[r][0][a] * F[r][1][b] * F[r][2][c];
    cost = 0;
    for (int a = 0; a < 9; a++) for (int b = 0; b < 9; b++) for (int c = 0; c < 9; c++) {
        int e = ((T[a][b][c] - acc[a][b][c]) % 3 + 3) % 3; E[a][b][c] = (int8_t)e; cost += (e != 0);
    }
    supp = 0;
    for (int r = 0; r < R; r++) for (int f = 0; f < 3; f++) for (int i = 0; i < 9; i++) supp += (F[r][f][i] != 0);
}

static void random_start(int spp) {
    memset(F, 0, sizeof F);
    int per = spp / 3; if (per < 1) per = 1;
    for (int r = 0; r < R; r++) for (int f = 0; f < 3; f++)
        for (int k = 0; k < per; k++) F[r][f][rndi(9)] = (int8_t)(1 + rndi(2));
    recompute();
    while (supp > S) { int r = rndi(R), f = rndi(3), i = rndi(9); if (F[r][f][i]) { F[r][f][i] = 0; supp--; } }
    recompute();
}

/* cost change of setting F[r][f][i] to nv; with apply, E is updated too */
static int delta(int r, int f, int i, int nv, int apply) {
    int d = ((nv - F[r][f][i]) % 3 + 3) % 3;
    if (!d) return 0;
    int g = (f + 1) % 3, h = (f + 2) % 3, dc = 0;
    for (int j = 0; j < 9; j++) { int x = F[r][g][j]; if (!x) continue;
        for (int k = 0; k < 9; k++) { int y = F[r][h][k]; if (!y) continue;
            int a, b, c;
            if (f == 0) { a = i; b = j; c = k; } else if (f == 1) { b = i; c = j; a = k; } else { c = i; a = j; b = k; }
            int eo = E[a][b][c], en = ((eo - d * x * y) % 3 + 3) % 3;
            dc += (en != 0) - (eo != 0);
            if (apply) E[a][b][c] = (int8_t)en;
        } }
    return dc;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: sls3 R S seconds seed [noise] [maxf] [spp]\n"); return 2; }
    R = atoi(argv[1]); S = atoi(argv[2]); double secs = atof(argv[3]); rs = 0x9E3779B97F4A7C15ULL ^ (uint64_t)atoll(argv[4]);
    double noise = argc > 5 ? atof(argv[5]) : 0.2; long maxf = argc > 6 ? atol(argv[6]) : 200000; int spp = argc > 7 ? atoi(argv[7]) : 6;
    for (int i = 0; i < 20; i++) rnd();
    clock_t t0 = clock(); long long steps = 0; long restarts = 0, sols = 0; static int histo[730]; memset(histo, 0, sizeof histo);
    random_start(spp); int best = cost; long since = 0; int gbest = 999;
    static int cr[RMAXX * 6], cf[RMAXX * 6], ci[RMAXX * 6], cv[RMAXX * 6], cd[RMAXX * 6];
    while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs) {
        for (int it = 0; it < 4096; it++) {
            steps++;
            if (cost == 0) {
                int nz = 0; for (int r = 0; r < R; r++) { int a = 0, b = 0, c = 0;
                    for (int i = 0; i < 9; i++) { a |= F[r][0][i]; b |= F[r][1][i]; c |= F[r][2][i]; } nz += (a && b && c); }
                sols++;
                printf("SOL steps %lld support %d nonzero_products %d :", steps, supp, nz);
                for (int r = 0; r < R; r++) { printf(" "); for (int f = 0; f < 3; f++) { for (int i = 0; i < 9; i++) printf("%d", F[r][f][i]); if (f < 2) printf("|"); } }
                printf("\n"); fflush(stdout);
                random_start(spp); best = cost; since = 0; restarts++; continue;
            }
            int a, b, c;
            do { a = rndi(9); b = rndi(9); c = rndi(9); } while (!E[a][b][c]);
            int n = 0, idx3[3] = {a, b, c};
            for (int r = 0; r < R; r++) for (int f = 0; f < 3; f++) {
                int i = idx3[f], old = F[r][f][i];
                for (int nv = 0; nv < 3; nv++) { if (nv == old) continue;
                    int ns = supp + (nv != 0) - (old != 0); if (ns > S) continue;
                    cr[n] = r; cf[n] = f; ci[n] = i; cv[n] = nv; cd[n] = delta(r, f, i, nv, 0); n++; }
            }
            if (!n) { random_start(spp); restarts++; best = cost; since = 0; continue; }
            int pick;
            if (rndu() < noise) pick = rndi(n);
            else { int m = 1 << 30, cnt = 0; pick = 0;
                for (int q = 0; q < n; q++) { if (cd[q] < m) { m = cd[q]; cnt = 1; pick = q; } else if (cd[q] == m && rndi(++cnt) == 0) pick = q; } }
            int r = cr[pick], f = cf[pick], i = ci[pick], nv = cv[pick];
            int dc = delta(r, f, i, nv, 1);
            supp += (nv != 0) - (F[r][f][i] != 0); F[r][f][i] = (int8_t)nv; cost += dc;
            if (cost < best) { best = cost; since = 0; if (best < gbest) gbest = best; }
            else if (++since > maxf) { histo[best]++; random_start(spp); restarts++; best = cost; since = 0; }
        }
    }
    double el = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("END R %d S %d steps %lld secs %.1f rate %.3g restarts %ld solutions %ld global_best %d best_hist", R, S, steps, el, steps / el, restarts, sols, gbest);
    for (int k = 0; k < 60; k++) if (histo[k]) printf(" %d:%d", k, histo[k]);
    printf("\n");
    return 0;
}
