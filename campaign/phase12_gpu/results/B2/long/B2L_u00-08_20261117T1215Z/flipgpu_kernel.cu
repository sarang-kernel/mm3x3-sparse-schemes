// flipgpu_kernel.cu -- flip-graph random walks for 3x3 matrix multiplication schemes over F_P (P = 2 or 3),
// one CUDA thread per walk (Phase 12, 13 November 2026).
//
// A scheme of rank r is r products (a_t, b_t, c_t), each factor a vector of F_P^9 packed in one 32-bit word:
//   P = 3: bits 0..8 mark entries equal to +1, bits 16..24 mark entries equal to -1 (= 2).
//   P = 2: bits 0..8 mark entries equal to 1.
// Support = total number of nonzero entries = sum of popcounts.
//
// Moves (each preserves sum_t a_t (x) b_t (x) c_t exactly):
//   flip: if a_i = lam * a_j (slot s), for mu in F_P^*:  b_i += mu * b_j,  c_j -= lam * mu * c_i
//         (b, c are the two other slots in one of the two orders).
//   vanishing: if the changed factor becomes zero, the product is removed (rank - 1).
//   merge: if products q, k agree in two slots up to scalars (f_k,x = al f_q,x, f_k,y = be f_q,y),
//          then f_q,u += al*be*f_k,u and k is removed (rank - 1); q is removed too if f_q,u becomes 0.
//   plus: a_k (x) b_k (x) c_k = a_i (x) b_k (x) c_k + (a_k - a_i) (x) b_k (x) c_k  (rank + 1), a_i from product i.
// Acceptance: rank-reducing moves and support non-increasing flips are always taken; support-increasing flips by
// Metropolis on support with temperature T[w], and only while the new support is <= cap; plus moves only while
// support stays <= cap_plus.
// Recording: rows go to REC[0 .. rec_cap-LOWRES) through nrec[0]; rows of rank below the target go to the top
// LOWRES rows, filled downward through nrec[1], and a step that lowers the rank below the target is always recorded.
//
// Storage of walk w, product t, slot s: F[(t*3+s)*nwalk + w]  (coalesced across threads).

typedef unsigned int u32;
typedef unsigned long long u64;

#ifndef P
#define P 3
#endif
#ifndef LOWRES
#define LOWRES 4096
#endif
#ifndef RMAX
#define RMAX 28
#endif
#define RECW (4 + 3 * RMAX)

__device__ __forceinline__ u32 rnext(u64 &s) {  // xorshift64*
    s ^= s >> 12; s ^= s << 25; s ^= s >> 27;
    return (u32)((s * 2685821657736338717ULL) >> 32);
}
__device__ __forceinline__ float runif(u64 &s) { return (rnext(s) >> 8) * (1.0f / 16777216.0f); }

#if P == 3
__device__ __forceinline__ u32 fneg(u32 a) { return ((a & 0x1FFu) << 16) | ((a >> 16) & 0x1FFu); }
__device__ __forceinline__ u32 fadd(u32 a, u32 b) {
    u32 p1 = a & 0x1FFu, n1 = (a >> 16) & 0x1FFu, p2 = b & 0x1FFu, n2 = (b >> 16) & 0x1FFu;
    u32 z1 = ~(p1 | n1), z2 = ~(p2 | n2);
    u32 p = ((p1 & z2) | (p2 & z1) | (n1 & n2)) & 0x1FFu;
    u32 n = ((n1 & z2) | (n2 & z1) | (p1 & p2)) & 0x1FFu;
    return p | (n << 16);
}
__device__ __forceinline__ u32 fmul(u32 a, int c) { return c == 1 ? a : (c == 2 ? fneg(a) : 0u); }
// returns lam in {1,2} with a == lam * b, or 0 if a, b are not proportional (both assumed nonzero)
__device__ __forceinline__ int fpar(u32 a, u32 b) { return a == b ? 1 : (a == fneg(b) ? 2 : 0); }
#define NMU 2
#elif P == 2
__device__ __forceinline__ u32 fneg(u32 a) { return a; }
__device__ __forceinline__ u32 fadd(u32 a, u32 b) { return a ^ b; }
__device__ __forceinline__ u32 fmul(u32 a, int c) { return c ? a : 0u; }
__device__ __forceinline__ int fpar(u32 a, u32 b) { return a == b ? 1 : 0; }
#define NMU 1
#endif

__device__ __forceinline__ int pc(u32 a) { return __popc(a); }

__device__ __forceinline__ void rm(u32 f[RMAX][3], int &r, int q) {  // remove product q (swap with last)
    r -= 1;
    if (q != r) { f[q][0] = f[r][0]; f[q][1] = f[r][1]; f[q][2] = f[r][2]; }
    f[r][0] = f[r][1] = f[r][2] = 0u;
}

// try to merge product q with some other product; returns 1 if a merge happened.
// *moved receives the new index of product 'track' (or -1 if track was removed).
__device__ int merge_check(u32 f[RMAX][3], int &r, int &supp, int q, int track, int *moved) {
    *moved = track;
    for (int k = 0; k < r; ++k) {
        if (k == q) continue;
        int al[3], np = 0;
        for (int x = 0; x < 3; ++x) { al[x] = fpar(f[k][x], f[q][x]); np += (al[x] != 0); }
        if (np < 2) continue;
        int u = (al[2] == 0) ? 2 : ((al[1] == 0) ? 1 : ((al[0] == 0) ? 0 : 2));
        int x = (u + 1) % 3, y = (u + 2) % 3;
        int c = (al[x] * al[y]) % P;
        u32 old = f[q][u];
        u32 nw = fadd(old, fmul(f[k][u], c));
        supp -= pc(f[k][0]) + pc(f[k][1]) + pc(f[k][2]);
        supp += pc(nw) - pc(old);
        f[q][u] = nw;
        // remove k, keeping track of q and 'track'
        int last = r - 1;
        rm(f, r, k);
        if (q == last) q = k;
        if (*moved == k) *moved = -1; else if (*moved == last) *moved = k;
        if (nw == 0u) {
            supp -= pc(f[q][x]) + pc(f[q][y]);
            int last2 = r - 1;
            rm(f, r, q);
            if (*moved == q) *moved = -1; else if (*moved == last2) *moved = q;
        }
        return 1;
    }
    return 0;
}

extern "C" __global__ void walk(u32 *F, int *Rk, int *Sp, u64 *RNG, const float *T, int nwalk, int nsteps,
                                int tgt_rank, int rank_cap, int cap, int cap_plus, float pplus, int rec_thr, int rec_gap,
                                u32 *REC, int *nrec, int rec_cap, int *BEST_S, u32 *BEST_F, u64 *stats,
                                int *last_rec) {
    int w = blockIdx.x * blockDim.x + threadIdx.x;
    if (w >= nwalk) return;
    u32 f[RMAX][3];
    int r = Rk[w], supp = Sp[w];
    for (int t = 0; t < RMAX; ++t)
        for (int s = 0; s < 3; ++s) f[t][s] = F[(t * 3 + s) * nwalk + w];
    u64 st = RNG[w];
    float temp = T[w];
    int best = BEST_S[w];
    int lrec = last_rec[w];
    u64 c_try = 0, c_nofind = 0, c_acc = 0, c_rej = 0, c_van = 0, c_mrg = 0, c_plus = 0;
    for (int it = 0; it < nsteps; ++it) {
        if (r < 2) break;
        bool changed = false;
        int r0 = r;
        if (r < RMAX && r < rank_cap && runif(st) < pplus) {  // plus transition
            int i = rnext(st) % r;
            int k = rnext(st) % (r - 1); if (k >= i) k++;
            int s = rnext(st) % 3, s1 = (s + 1) % 3, s2 = (s + 2) % 3;
            u32 a = f[i][s], ap = f[k][s];
            if (ap != a) {
                u32 diff = fadd(ap, fneg(a));
                int d = pc(a) - pc(ap) + pc(diff) + pc(f[k][s1]) + pc(f[k][s2]);
                if (supp + d <= cap_plus) {
                    f[r][s] = diff; f[r][s1] = f[k][s1]; f[r][s2] = f[k][s2];
                    f[k][s] = a; r++; supp += d; c_plus++; changed = true;
                }
            }
        } else {
            c_try++;
            int i = rnext(st) % r;
            int s = rnext(st) % 3;
            u32 a = f[i][s];
            int cnt = 0, j = -1, lam = 0;
            for (int k = 0; k < r; ++k) {
                if (k == i) continue;
                int l = fpar(a, f[k][s]);
                if (l) { cnt++; if ((rnext(st) % cnt) == 0) { j = k; lam = l; } }
            }
            if (j < 0) { c_nofind++; continue; }
            int o = rnext(st) & 1;
            int s1 = (s + 1 + o) % 3, s2 = (s + 2 - o) % 3;
            int mu = (NMU == 1) ? 1 : 1 + (int)(rnext(st) & 1);
            int kap = (P - ((lam * mu) % P)) % P;  // -lam*mu mod P
            u32 bi = f[i][s1], bj = f[j][s1], ci = f[i][s2], cj = f[j][s2];
            u32 bin = fadd(bi, fmul(bj, mu));
            u32 cjn = fadd(cj, fmul(ci, kap));
            int d = pc(bin) - pc(bi) + pc(cjn) - pc(cj);
            bool vi = (bin == 0u), vj = (cjn == 0u);
            if (!(vi || vj)) {
                int ns = supp + d;
                bool acc = (d <= 0) || (ns <= cap && runif(st) < __expf(-(float)d / temp));
                if (!acc) { c_rej++; continue; }
                f[i][s1] = bin; f[j][s2] = cjn; supp = ns; c_acc++; changed = true;
                int jm;
                if (merge_check(f, r, supp, i, j, &jm)) {
                    c_mrg++;
                } else if (jm >= 0) {
                    int dummy;
                    if (merge_check(f, r, supp, jm, -1, &dummy)) c_mrg++;
                }
            } else {
                f[i][s1] = bin; f[j][s2] = cjn; supp += d; c_van++; changed = true;
                // remove vanished products (higher index first so the other index stays valid)
                int hi = (i > j) ? i : j, lo = (i > j) ? j : i;
                bool vhi = (hi == i) ? vi : vj, vlo = (lo == i) ? vi : vj;
                if (vhi) { supp -= pc(f[hi][0]) + pc(f[hi][1]) + pc(f[hi][2]); rm(f, r, hi); }
                if (vlo) { supp -= pc(f[lo][0]) + pc(f[lo][1]) + pc(f[lo][2]); rm(f, r, lo); }
            }
        }
        if (!changed) continue;
        if (r == tgt_rank && supp < best) {
            best = supp;
            for (int t = 0; t < RMAX; ++t)
                for (int s = 0; s < 3; ++s) BEST_F[(t * 3 + s) * nwalk + w] = f[t][s];
        }
        bool drop = (r < tgt_rank && r < r0);
        if (drop || (((r < tgt_rank) || (r == tgt_rank && supp <= rec_thr)) && it - lrec >= rec_gap)) {
            lrec = it;
            int slot = -1;
            if (r < tgt_rank) {
                int k = atomicAdd(&nrec[1], 1);
                if (k < LOWRES) slot = rec_cap - 1 - k;
            } else {
                int k = atomicAdd(&nrec[0], 1);
                if (k < rec_cap - LOWRES) slot = k;
            }
            if (slot >= 0) {
                u32 *q = REC + (size_t)slot * RECW;
                q[0] = (u32)w; q[1] = (u32)r; q[2] = (u32)supp; q[3] = (u32)it;
                for (int t = 0; t < RMAX; ++t)
                    for (int s = 0; s < 3; ++s) q[4 + t * 3 + s] = f[t][s];
            }
        }
    }
    for (int t = 0; t < RMAX; ++t)
        for (int s = 0; s < 3; ++s) F[(t * 3 + s) * nwalk + w] = f[t][s];
    Rk[w] = r; Sp[w] = supp; RNG[w] = st; BEST_S[w] = best; last_rec[w] = max(lrec - nsteps, -(1 << 30));
    atomicAdd(&stats[0], c_try); atomicAdd(&stats[1], c_nofind); atomicAdd(&stats[2], c_acc);
    atomicAdd(&stats[3], c_rej); atomicAdd(&stats[4], c_van); atomicAdd(&stats[5], c_mrg); atomicAdd(&stats[6], c_plus);
}
