// Costo di un filtro di Kalman completo su d = 1024 componenti (covarianza densa d x d), in C e WebAssembly.
//  - aggiornamento di rango 1 (un'osservazione scalare: h·T + rumore): O(d^2)
//  - aggiornamento di rango r (r osservazioni insieme): O(r d^2)
//  - osservazione completa (tutto il vettore, H = I): Cholesky di S = P + R, O(d^3)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#define D 1024
typedef float R;   // cambiare in double per la doppia precisione
static double ora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static R P[D * D], S[D * D], x[D], h[D], k[D];
static void rango1(R r) {           // P <- P - (P h)(P h)^T / (h^T P h + r)
  for (int i = 0; i < D; i++) { R s = 0; for (int j = 0; j < D; j++) s += P[i * D + j] * h[j]; k[i] = s; }
  R a = r; for (int i = 0; i < D; i++) a += h[i] * k[i];
  R z = 0.1f; for (int i = 0; i < D; i++) z -= h[i] * x[i];
  for (int i = 0; i < D; i++) x[i] += k[i] * z / a;
  for (int i = 0; i < D; i++) { R c = k[i] / a; for (int j = 0; j < D; j++) P[i * D + j] -= c * k[j]; }
}
static int cholesky(R* A) {
  for (int j = 0; j < D; j++) {
    R s = A[j * D + j]; for (int p = 0; p < j; p++) s -= A[j * D + p] * A[j * D + p];
    if (s <= 0) return 0; s = sqrtf(s); A[j * D + j] = s;
    for (int i = j + 1; i < D; i++) { R t = A[i * D + j]; for (int p = 0; p < j; p++) t -= A[i * D + p] * A[j * D + p]; A[i * D + j] = t / s; }
  }
  return 1;
}
int main(void) {
  srand(1);
  for (int i = 0; i < D * D; i++) P[i] = 0; for (int i = 0; i < D; i++) P[i * D + i] = 1;
  for (int i = 0; i < D; i++) { x[i] = 0; }
  int n = 200; double t = ora();
  for (int it = 0; it < n; it++) { for (int i = 0; i < D; i++) h[i] = (rand() / (R)RAND_MAX - 0.5f) / 16; rango1(0.01f); }
  double t1 = (ora() - t) / n;
  for (int i = 0; i < D * D; i++) S[i] = P[i]; for (int i = 0; i < D; i++) S[i * D + i] += 0.01f;
  t = ora(); int ok = cholesky(S); double t3 = ora() - t;
  printf("{\"d\": %d, \"byte_covarianza\": %d, \"ms_rango1\": %.3f, \"ms_osservazione_completa_cholesky\": %.1f, \"cholesky_ok\": %d}\n",
         D, (int)(sizeof(R) * D * D), 1e3 * t1, 1e3 * t3, ok);
  return 0;
}
