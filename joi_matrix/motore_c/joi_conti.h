// Joi 6.9.7 — algebra densa per il maestro, con istruzioni vettoriali (due numeri a 64 bit per volta: WebAssembly SIMD o SSE). GPL-3.0.
#ifndef JOI_CONTI_H
#define JOI_CONTI_H
#include <math.h>
#include <string.h>
typedef double v2 __attribute__((vector_size(16), aligned(8)));
static inline v2 carica2(const double* p) { return *(const v2*)p; }
static inline void metti2(double* p, v2 x) { *(v2*)p = x; }
static inline v2 due(double x) { return (v2){x, x}; }

static inline double dot(const double* restrict a, const double* restrict b, int n) {
  v2 s0 = due(0), s1 = s0, s2 = s0, s3 = s0; int i = 0;
  for (; i + 8 <= n; i += 8) {
    s0 += carica2(a + i) * carica2(b + i); s1 += carica2(a + i + 2) * carica2(b + i + 2);
    s2 += carica2(a + i + 4) * carica2(b + i + 4); s3 += carica2(a + i + 6) * carica2(b + i + 6);
  }
  s0 += s1 + s2 + s3; double s = s0[0] + s0[1];
  for (; i < n; i++) s += a[i] * b[i];
  return s;
}
static inline void axpy(double* restrict y, double a, const double* restrict x, int n) {
  int i = 0; v2 A = due(a);
  for (; i + 2 <= n; i += 2) metti2(y + i, carica2(y + i) + A * carica2(x + i));
  if (i < n) y[i] += a * x[i];
}
// y += Σ₄ a_k x_k : quattro righe per volta, un quarto delle scritture
static inline void axpy4(double* restrict y, const double a[4], const double* restrict x0, const double* restrict x1, const double* restrict x2, const double* restrict x3, int n) {
  int i = 0; v2 A = due(a[0]), B = due(a[1]), C = due(a[2]), D = due(a[3]);
  for (; i + 2 <= n; i += 2) metti2(y + i, carica2(y + i) + A * carica2(x0 + i) + B * carica2(x1 + i) + C * carica2(x2 + i) + D * carica2(x3 + i));
  if (i < n) y[i] += a[0] * x0[i] + a[1] * x1[i] + a[2] * x2[i] + a[3] * x3[i];
}
// somma di molte righe, con la coda a quattro: apri, aggiungi quante si vuole, chiudi
typedef struct { double* y; int n, k; double a[4]; const double* x[4]; } Somma;
static inline Somma somma_apri(double* y, int n) { Somma s; s.y = y; s.n = n; s.k = 0; return s; }
static inline void somma_piu(Somma* s, double a, const double* x) {
  s->a[s->k] = a; s->x[s->k++] = x;
  if (s->k == 4) { axpy4(s->y, s->a, s->x[0], s->x[1], s->x[2], s->x[3], s->n); s->k = 0; }
}
static inline void somma_chiudi(Somma* s) { for (int i = 0; i < s->k; i++) axpy(s->y, s->a[i], s->x[i], s->n); s->k = 0; }

// quattro prodotti scalari insieme: r[k] = a · b_k
static inline void dot4(const double* restrict a, const double* b0, const double* b1, const double* b2, const double* b3, int n, double r[4]) {
  v2 s0 = due(0), s1 = s0, s2 = s0, s3 = s0; int i = 0;
  for (; i + 2 <= n; i += 2) { v2 x = carica2(a + i); s0 += x * carica2(b0 + i); s1 += x * carica2(b1 + i); s2 += x * carica2(b2 + i); s3 += x * carica2(b3 + i); }
  r[0] = s0[0] + s0[1]; r[1] = s1[0] + s1[1]; r[2] = s2[0] + s2[1]; r[3] = s3[0] + s3[1];
  if (i < n) { double x = a[i]; r[0] += x * b0[i]; r[1] += x * b1[i]; r[2] += x * b2[i]; r[3] += x * b3[i]; }
}
static inline void dot8(const double* restrict a, const double* restrict e, const double* b0, const double* b1, const double* b2, const double* b3, int n, double r[4], double t[4]) {
  v2 s0 = due(0), s1 = s0, s2 = s0, s3 = s0, u0 = s0, u1 = s0, u2 = s0, u3 = s0; int i = 0;
  for (; i + 2 <= n; i += 2) {
    v2 x = carica2(a + i), z = carica2(e + i), b = carica2(b0 + i);
    s0 += x * b; u0 += z * b; b = carica2(b1 + i); s1 += x * b; u1 += z * b; b = carica2(b2 + i); s2 += x * b; u2 += z * b; b = carica2(b3 + i); s3 += x * b; u3 += z * b;
  }
  r[0] = s0[0] + s0[1]; r[1] = s1[0] + s1[1]; r[2] = s2[0] + s2[1]; r[3] = s3[0] + s3[1];
  t[0] = u0[0] + u0[1]; t[1] = u1[0] + u1[1]; t[2] = u2[0] + u2[1]; t[3] = u3[0] + u3[1];
  if (i < n) { double x = a[i], z = e[i]; r[0] += x * b0[i]; r[1] += x * b1[i]; r[2] += x * b2[i]; r[3] += x * b3[i]; t[0] += z * b0[i]; t[1] += z * b1[i]; t[2] += z * b2[i]; t[3] += z * b3[i]; }
}

// Cholesky in loco (triangolo inferiore, righe di passo ld), dalla riga `da`: le righe prima contengono già il fattore.
// Per righe, due per volta, colonne a blocchi di quattro. 0 se la matrice non è definita positiva.
static int cholesky_da(double* A, int n, int ld, int da) {
  int j = da;
  while (j < n) {
    int due_righe = j + 1 < n; double *Aj = A + (size_t)j * ld, *Ai = Aj + ld; int k = 0;
    for (; k + 4 <= j; k += 4) {
      const double *L0 = A + (size_t)k * ld, *L1 = L0 + ld, *L2 = L1 + ld, *L3 = L2 + ld; double r[4], t[4];
      if (due_righe) dot8(Aj, Ai, L0, L1, L2, L3, k, r, t); else dot4(Aj, L0, L1, L2, L3, k, r);
      double a = (Aj[k] - r[0]) / L0[k], b = (Aj[k + 1] - r[1] - a * L1[k]) / L1[k + 1], c = (Aj[k + 2] - r[2] - a * L2[k] - b * L2[k + 1]) / L2[k + 2];
      Aj[k] = a; Aj[k + 1] = b; Aj[k + 2] = c; Aj[k + 3] = (Aj[k + 3] - r[3] - a * L3[k] - b * L3[k + 1] - c * L3[k + 2]) / L3[k + 3];
      if (due_righe) {
        a = (Ai[k] - t[0]) / L0[k]; b = (Ai[k + 1] - t[1] - a * L1[k]) / L1[k + 1]; c = (Ai[k + 2] - t[2] - a * L2[k] - b * L2[k + 1]) / L2[k + 2];
        Ai[k] = a; Ai[k + 1] = b; Ai[k + 2] = c; Ai[k + 3] = (Ai[k + 3] - t[3] - a * L3[k] - b * L3[k + 1] - c * L3[k + 2]) / L3[k + 3];
      }
    }
    for (int q = 0; q < 1 + due_righe; q++) {
      double* R = Aj + q * ld;
      for (int c = k; c < j + q; c++) { const double* Lc = A + (size_t)c * ld; R[c] = (R[c] - dot(R, Lc, c)) / Lc[c]; }
      double s = R[j + q] - dot(R, R, j + q);
      if (!(s > 0)) return 0;
      R[j + q] = sqrt(s);
    }
    j += 1 + due_righe;
  }
  return 1;
}
// L Lᵀ x = b in loco
static inline void cholesky_risolvi_ld(const double* L, int n, int ld, double* b) {
  for (int i = 0; i < n; i++) { const double* Li = L + (size_t)i * ld; b[i] = (b[i] - dot(Li, b, i)) / Li[i]; }
  for (int i = n - 1; i >= 0; i--) { const double* Li = L + (size_t)i * ld; b[i] /= Li[i]; axpy(b, -b[i], Li, i); }
}
#ifndef JOI_FETTA
#define JOI_FETTA 48      // colonne per volta: la fetta di lavoro resta nella memoria più vicina al processore
#endif
// Y ← L⁻¹ Y, Y a righe lunghe m (passo m)
static inline void triangolo_giu(const double* L, int n, int ld, double* Y, int m) {
  for (int c = 0; c < m; c += JOI_FETTA) {
    int l = m - c < JOI_FETTA ? m - c : JOI_FETTA; double* Z = Y + c;
    for (int a = 0; a < n; a++) {
      const double* La = L + (size_t)a * ld; Somma s = somma_apri(Z + (size_t)a * m, l);
      for (int b = 0; b < a; b++) somma_piu(&s, -La[b], Z + (size_t)b * m);
      somma_chiudi(&s); double il = 1 / La[a], *y = s.y;
      for (int i = 0; i < l; i++) y[i] *= il;
    }
  }
}
// Y ← L⁻ᵀ Y, solo le righe da `da` in poi (le righe prima non servono e non vengono toccate)
static inline void triangolo_su(const double* L, int n, int ld, double* Y, int m, int da) {
  for (int c = 0; c < m; c += JOI_FETTA) {
    int l = m - c < JOI_FETTA ? m - c : JOI_FETTA; double* Z = Y + c;
    for (int a = n - 1; a >= da; a--) {
      Somma s = somma_apri(Z + (size_t)a * m, l);
      for (int b = a + 1; b < n; b++) somma_piu(&s, -L[(size_t)b * ld + a], Z + (size_t)b * m);
      somma_chiudi(&s); double il = 1 / L[(size_t)a * ld + a], *y = s.y;
      for (int i = 0; i < l; i++) y[i] *= il;
    }
  }
}
// B (m × n) ← Aᵀ, A (n × m)
static inline void trasponi(const double* A, int n, int m, double* B) {
  for (int a0 = 0; a0 < n; a0 += 8) for (int i = 0; i < m; i++) { double* b = B + (size_t)i * n; for (int a = a0; a < n && a < a0 + 8; a++) b[a] = A[(size_t)a * m + i]; }
}
#endif
