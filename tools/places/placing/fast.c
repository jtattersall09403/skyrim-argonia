/* The placing modules' inner loops over a room's triangles, each number worked out as the numpy line it stands for works
   it out, to the last bit (fast.py holds those lines, and the test beside it holds the two together). Compiled with no
   contraction and no reordering of sums. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define PART 4000
#define MOST 2000

/* how many steps a triangle's longest side takes (geom.in_parts) */
#define STEPS(T, SQRT, CEIL) \
static long steps_##T(const T *t, T step) { \
    T e = 0; \
    static const int ab[3][2] = {{1, 0}, {2, 0}, {2, 1}}; \
    for (int k = 0; k < 3; k++) { \
        T x = t[3 * ab[k][0]] - t[3 * ab[k][1]], y = t[3 * ab[k][0] + 1] - t[3 * ab[k][1] + 1], z = t[3 * ab[k][0] + 2] - t[3 * ab[k][1] + 2]; \
        T l = SQRT(x * x + y * y + z * z); \
        if (l > e) e = l; \
    } \
    T n = CEIL(e / step); \
    return n < 1 ? 1 : n > MOST ? MOST : (long)n; \
}
STEPS(float, sqrtf, ceilf)
STEPS(double, sqrt, ceil)

/* the triangles of one part in the order in_parts gives them: fewest steps first, and as they came */
#define ORDER(T) \
static long order_##T(const T *t, long n, T step, int *many, int *at) { \
    static __thread int count[MOST + 2]; \
    memset(count, 0, sizeof count); \
    long points = 0; \
    for (long i = 0; i < n; i++) { \
        many[i] = (int)steps_##T(t + 9 * i, step); \
        count[many[i] + 1]++; \
        points += (long)(many[i] + 1) * (many[i] + 2) / 2; \
    } \
    for (int k = 1; k <= MOST + 1; k++) count[k] += count[k - 1]; \
    for (long i = 0; i < n; i++) at[count[many[i]]++] = (int)i; \
    return points; \
}
ORDER(float)
ORDER(double)

/* one triangle's points, one after the other */
#define EACH(T, t, k, body) \
    for (int i_ = 0; i_ <= (k); i_++) { \
        const float u_ = (float)((double)i_ / (k)); \
        for (int j_ = 0; j_ <= (k) - i_; j_++) { \
            const float v_ = (float)((double)j_ / (k)); \
            const float w_ = 1.0f - u_ - v_; \
            const T px = (t)[0] * w_ + (t)[3] * u_ + (t)[6] * v_; \
            const T py = (t)[1] * w_ + (t)[4] * u_ + (t)[7] * v_; \
            const T pz = (t)[2] * w_ + (t)[5] * u_ + (t)[8] * v_; \
            body \
        } \
    }

#define COUNT(T) \
long count_##T(const T *t, long n, T step) { \
    long points = 0; \
    for (long i = 0; i < n; i++) { long k = steps_##T(t + 9 * i, step); points += (k + 1) * (k + 2) / 2; } \
    return points; \
}
COUNT(float)
COUNT(double)

#define POINTS(T) \
void points_##T(const T *t, long n, T step, T *out) { \
    int many[PART], at[PART]; \
    for (long a = 0; a < n; a += PART) { \
        const long m = n - a < PART ? n - a : PART; \
        order_##T(t + 9 * a, m, step, many, at); \
        for (long q = 0; q < m; q++) { \
            const T *g = t + 9 * (a + at[q]); \
            EACH(T, g, many[at[q]], { *out++ = px; *out++ = py; *out++ = pz; }) \
        } \
    } \
}
POINTS(float)
POINTS(double)

/* Survey: every cube the fabric's points fall in marked in the bit grid ((nz + 7) / 8, nx, ny); 1 where a point falls outside */
int fill(const float *t, long n, float step, const float *lo, float cell, uint8_t *bits, long nx, long ny, long nz) {
    const long deep = (nz + 7) / 8;
    for (long a = 0; a < n; a++) {
        const float *g = t + 9 * a;
        const int many = (int)steps_float(g, step);
        EACH(float, g, many, {
            const long i = (long)floorf((px - lo[0]) / cell);
            const long j = (long)floorf((py - lo[1]) / cell);
            const long k = (long)floorf((pz - lo[2]) / cell);
            if (i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || (k >> 3) >= deep) return 1;
            bits[((k >> 3) * nx + i) * ny + j] |= (uint8_t)(1 << (k & 7));
        })
    }
    return 0;
}

/* Survey: the highest point in each cube, asked of the triangles in the bunches in_parts gives them in (one part's of one
   number of steps, 400,000 points at most). (cube, height) pairs, a bunch's own cubes once; how many, or -1 where `room` is too few */
long tops(const float *t, long n, float step, const float *lo, float cell, long ny, long nz, int64_t *cube, float *high, long room) {
    int many[PART], at[PART];
    long got = 0, size = 0;
    int64_t *key = NULL;
    long *where = NULL;
    for (long a = 0; a < n; a += PART) {
        const long m = n - a < PART ? n - a : PART;
        order_float(t + 9 * a, m, step, many, at);
        for (long q = 0; q < m;) {
            const int k0 = many[at[q]];
            const long each = (long)(k0 + 1) * (k0 + 2) / 2;
            long end = q, most = 400000 / each, want = 64;
            if (most < 1) most = 1;
            while (end < m && end - q < most && many[at[end]] == k0) end++;
            while (want < 2 * each * (end - q)) want *= 2;
            if (want > size) {
                free(key); free(where);
                size = want; key = malloc(size * sizeof *key); where = malloc(size * sizeof *where);
            }
            for (long i = 0; i < want; i++) key[i] = INT64_MIN;
            for (; q < end; q++) {
                const float *g = t + 9 * (a + at[q]);
                EACH(float, g, k0, {
                    const int64_t i = (int64_t)floorf((px - lo[0]) / cell);
                    const int64_t j = (int64_t)floorf((py - lo[1]) / cell);
                    const int64_t k = (int64_t)floorf((pz - lo[2]) / cell);
                    const int64_t lin = (i * ny + j) * nz + k;
                    uint64_t h = (uint64_t)lin * 0x9E3779B97F4A7C15ull;
                    h = (h ^ (h >> 32)) & (uint64_t)(want - 1);
                    while (key[h] != INT64_MIN && key[h] != lin) h = (h + 1) & (uint64_t)(want - 1);
                    if (key[h] == INT64_MIN) {
                        if (got >= room) { free(key); free(where); return -1; }
                        key[h] = lin; where[h] = got; cube[got] = lin; high[got++] = pz;
                    } else if (pz > high[where[h]]) high[where[h]] = pz;
                })
            }
        }
    }
    free(key); free(where);
    return got;
}

/* Which of a set's triangles lie in each cell of a grid over them (fast.Near): counted, then written. A triangle over more than
   `many` cells is told apart, and asked of every time. */
static int span(const double *lo, const double *hi, const double *org, double cell, long *a, long *b) {
    long c = 1;
    for (int k = 0; k < 3; k++) {
        a[k] = (long)floor((lo[k] - org[k]) / cell);
        b[k] = (long)floor((hi[k] - org[k]) / cell);
        c *= b[k] - a[k] + 1;
        if (c > 1 << 20) return 1 << 20;
    }
    return (int)c;
}
void near_count(const double *lo, const double *hi, long n, const double *org, double cell, const long *shape, int many, int64_t *start) {
    long a[3], b[3];
    for (long t = 0; t < n; t++) {
        if (span(lo + 3 * t, hi + 3 * t, org, cell, a, b) > many) continue;
        for (long i = a[0]; i <= b[0]; i++) for (long j = a[1]; j <= b[1]; j++) for (long k = a[2]; k <= b[2]; k++)
            start[(i * shape[1] + j) * shape[2] + k + 1]++;
    }
}
long near_fill(const double *lo, const double *hi, long n, const double *org, double cell, const long *shape, int many, const int64_t *start, int64_t *next, int32_t *ids, int32_t *big) {
    long a[3], b[3], bigs = 0;
    (void)start;
    for (long t = 0; t < n; t++) {
        if (span(lo + 3 * t, hi + 3 * t, org, cell, a, b) > many) { big[bigs++] = (int32_t)t; continue; }
        for (long i = a[0]; i <= b[0]; i++) for (long j = a[1]; j <= b[1]; j++) for (long k = a[2]; k <= b[2]; k++)
            ids[next[(i * shape[1] + j) * shape[2] + k]++] = (int32_t)t;
    }
    return bigs;
}
/* the triangles whose own boxes reach into lo..hi, each once, in no order; `strict`: a box that only touches is left out */
long near_ask(const double *lo, const double *hi, const double *org, double cell, const long *shape, const int64_t *start, const int32_t *ids,
              const int32_t *big, long bigs, int32_t *seen, int32_t now, const double *qlo, const double *qhi, int strict, int64_t *out) {
    long a[3], b[3], got = 0;
#define TRY(t) { \
        const double *l = lo + 3 * (long)(t), *h = hi + 3 * (long)(t); \
        if (strict ? (h[0] > qlo[0] && l[0] < qhi[0] && h[1] > qlo[1] && l[1] < qhi[1] && h[2] > qlo[2] && l[2] < qhi[2]) \
                   : (h[0] >= qlo[0] && l[0] <= qhi[0] && h[1] >= qlo[1] && l[1] <= qhi[1] && h[2] >= qlo[2] && l[2] <= qhi[2])) out[got++] = (t); }
    for (long q = 0; q < bigs; q++) TRY(big[q])
    for (int k = 0; k < 3; k++) {
        double u = floor((qlo[k] - org[k]) / cell), v = floor((qhi[k] - org[k]) / cell);
        a[k] = u < 0 ? 0 : u > shape[k] ? shape[k] : (long)u;
        b[k] = v >= shape[k] ? shape[k] - 1 : v < -1 ? -1 : (long)v;
    }
    for (long i = a[0]; i <= b[0]; i++) for (long j = a[1]; j <= b[1]; j++) for (long k = a[2]; k <= b[2]; k++) {
        const long c = (i * shape[1] + j) * shape[2] + k;
        for (int64_t q = start[c]; q < start[c + 1]; q++) {
            const int32_t t = ids[q];
            if (seen[t] == now) continue;
            seen[t] = now;
            TRY(t)
        }
    }
    return got;
}

/* which points lie in a box turned any way, `skin` in from its faces: a box is its middle, its half sizes and its turn (the columns its
   own axes), `reach` how far it goes along the room's */
void inside(const double *p, long n, const double *c, const double *h, const double *R, const double *reach, long boxes, double skin, uint8_t *out) {
    double lo[3] = {INFINITY, INFINITY, INFINITY}, hi[3] = {-INFINITY, -INFINITY, -INFINITY};
    for (long i = 0; i < n; i++) for (int k = 0; k < 3; k++) {
        if (p[3 * i + k] < lo[k]) lo[k] = p[3 * i + k];
        if (p[3 * i + k] > hi[k]) hi[k] = p[3 * i + k];
    }
    for (long b = 0; b < boxes; b++, c += 3, h += 3, R += 9, reach += 3) {
        if (c[0] - reach[0] > hi[0] || c[0] + reach[0] < lo[0] || c[1] - reach[1] > hi[1] || c[1] + reach[1] < lo[1] || c[2] - reach[2] > hi[2] || c[2] + reach[2] < lo[2]) continue;
        for (long i = 0; i < n; i++) {
            const double x = p[3 * i] - c[0], y = p[3 * i + 1] - c[1], z = p[3 * i + 2] - c[2];
            if (out[i] || fabs(x) > reach[0] || fabs(y) > reach[1]) continue;
            out[i] = fabs(x * R[0] + y * R[3] + z * R[6]) <= h[0] - skin && fabs(x * R[1] + y * R[4] + z * R[7]) <= h[1] - skin && fabs(x * R[2] + y * R[5] + z * R[8]) <= h[2] - skin;
        }
    }
}

/* lay.Ground: of the triangles' points between two heights, the lowest over each cell of a plan (n[0], n[1]) from cell `at` */
void lowest(const double *t, long n, double step, double z0, double z1, double cell, const long *at, const long *shape, double *low) {
    for (long a = 0; a < n; a++) {
        const double *g = t + 9 * a;
        const int many = (int)steps_double(g, step);
        EACH(double, g, many, {
            if (pz > z0 && pz < z1) {
                const long i = (long)floor(px / cell) - at[0];
                const long j = (long)floor(py / cell) - at[1];
                if (i >= 0 && i < shape[0] && j >= 0 && j < shape[1] && pz < low[i * shape[1] + j]) low[i * shape[1] + j] = pz;
            }
        })
    }
}

/* every place a mask (h, w) can stand on a board (H, W) with none of its cells on a bad one, row by row: how many, each (i, j) in `out`.
   A row of the mask is a few runs, and a run is clear where the bad cells counted to its two ends are as many. */
long fits(const uint8_t *bad, long H, long W, const uint8_t *mask, long h, long w, int64_t *out) {
    const long across = W - w + 1, down = H - h + 1;
    if (across < 1 || down < 1) return 0;
    int32_t *sum = malloc(sizeof(int32_t) * H * (W + 1));
    long *run = malloc(sizeof(long) * 3 * h * (w / 2 + 1)), runs = 0, n = 0;
    uint8_t *no = malloc(across);
    for (long i = 0; i < H; i++) {
        int32_t *s = sum + i * (W + 1);
        s[0] = 0;
        for (long j = 0; j < W; j++) s[j + 1] = s[j] + (bad[i * W + j] != 0);
    }
    for (long i = 0; i < h; i++)
        for (long j = 0; j < w; j++)
            if (mask[i * w + j] && (j == 0 || !mask[i * w + j - 1])) {
                long e = j;
                while (e < w && mask[i * w + e]) e++;
                run[3 * runs] = i, run[3 * runs + 1] = j, run[3 * runs + 2] = e, runs++;
            }
    for (long i = 0; i < down; i++) {
        memset(no, 0, across);
        for (long r = 0; r < runs; r++) {
            const int32_t *s = sum + (i + run[3 * r]) * (W + 1), *a = s + run[3 * r + 1], *b = s + run[3 * r + 2];
            for (long j = 0; j < across; j++) no[j] |= a[j] != b[j];
        }
        for (long j = 0; j < across; j++)
            if (!no[j]) out[2 * n] = i, out[2 * n + 1] = j, n++;
    }
    free(sum), free(run), free(no);
    return n;
}
