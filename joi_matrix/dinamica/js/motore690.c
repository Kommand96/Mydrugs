/* Dinamica fra moduli — motore690.c: popolazioni semi-markoviane che si influenzano, in tempo continuo (passi piccoli), WebAssembly. GPL-3.0.
 * M moduli, S stati, N unità. Un'unità resta in uno stato per un tempo estratto dalla distribuzione del suo modulo: la probabilità di uscire dipende da quanto ci è già rimasta (tabella H).
 * Quando esce sceglie dove andare con la matrice P del modulo. L'influenza reciproca (K, fra moduli e dentro il modulo) e l'ingresso esterno (E) moltiplicano il tasso di uscita verso b per exp(Σ K[m][n](f[n][b] − f[n][a]) + E[m][b] − E[m][a]).
 * Con K = 0 ed E = 0 ogni unità è una catena semi-markoviana ordinaria, indipendente da tutte le altre. Compila: strumenti/compila690.sh */
#define FUORI(n) __attribute__((export_name(#n)))
typedef unsigned int u32; typedef unsigned char u8;
extern u8 __heap_base; FUORI(base) int base(void) { return (int)&__heap_base; }
static u32 r[4];
static u32 mesc(u32 *z) { u32 x = (*z += 0x9e3779b9u); x ^= x >> 16; x *= 0x21f0aaadu; x ^= x >> 15; x *= 0x735a2d97u; return x ^ x >> 15; }
FUORI(semina) void semina(u32 s) { for (int i = 0; i < 4; i++) r[i] = mesc(&s); }
static inline float caso(void) { u32 x = r[0] + r[3], t = r[1] << 9; r[2] ^= r[0]; r[3] ^= r[1]; r[1] ^= r[2]; r[0] ^= r[3]; r[2] ^= t; r[3] = r[3] << 11 | r[3] >> 21; return (x >> 8) * (1.f / 16777216.f); }      /* xoshiro128+ */
static inline float esp(float x) { if (x < -60.f) return 0.f; if (x > 60.f) x = 60.f; float k = __builtin_floorf(x * 1.44269504f + .5f), y = x - k * .693147181f, p = 1.f + y * (1.f + y * (.5f + y * (.166666667f + y * (.0416666667f + y * (.00833333333f + y * .00138888889f))))); union { u32 i; float f; } e; e.i = (u32)((int)k + 127) << 23; return p * e.f; }
/* n passi da dt; ogni `ogni` passi scrive in out le frazioni f (M*S) e, se fs non è 0, gli stati di tutte le unità. H: M tabelle di A tassi di uscita per età (media dei tempi = 1; v dice quanto corre l'unità). Torna quante righe ha scritto */
FUORI(passi) int passi(int n, int ogni, int N, int M, int S, int A, float dt, u8 *s, float *eta, const u8 *mod, const float *v, const float *H, const float *P, const float *K, const float *E, float *f, float *out, u8 *fs) {
  static float w[16 * 8 * 8], W[16 * 8]; int c[16] = {0}, righe = 0; const float inv = 1.f / dt;
  for (int i = 0; i < M * S; i++) f[i] = 0.f;
  for (int i = 0; i < N; i++) { f[mod[i] * S + s[i]] += 1.f; c[mod[i]]++; }
  for (int t = 0; t < n; t++) {
    for (int m = 0; m < M; m++) {
      float h[8]; for (int a = 0; a < S; a++) { h[a] = E[m * S + a]; for (int q = 0; q < M; q++) if (K[m * M + q] != 0.f && c[q]) h[a] += K[m * M + q] * f[q * S + a] / c[q]; }
      for (int a = 0; a < S; a++) { float z = 0.f; for (int b = 0; b < S; b++) { const float p = P[(m * S + a) * S + b], x = p > 0.f ? p * esp(h[b] - h[a]) : 0.f; w[(m * S + a) * S + b] = x; z += x; } W[m * S + a] = z; }
    }
    for (int i = 0; i < N; i++) {
      const int m = mod[i], a = s[i]; int k = (int)(eta[i] * inv); if (k >= A) k = A - 1; const float x = H[m * A + k] * v[i] * dt * W[m * S + a];
      if (x > 0.f && caso() < 1.f - esp(-x)) { float z = caso() * W[m * S + a]; int b = 0; const float *q = w + (m * S + a) * S; for (; b < S - 1; b++) { z -= q[b]; if (z < 0.f) break; } while (q[b] <= 0.f) b = b ? b - 1 : S - 1; s[i] = (u8)b; eta[i] = 0.f; f[m * S + a] -= 1.f; f[m * S + b] += 1.f; }
      else eta[i] += dt * v[i];
    }
    if ((t + 1) % ogni == 0) { for (int m = 0; m < M; m++) for (int a = 0; a < S; a++) out[righe * M * S + m * S + a] = c[m] ? f[m * S + a] / c[m] : 0.f; if (fs) for (int i = 0; i < N; i++) fs[righe * N + i] = s[i]; righe++; }
  }
  return righe;
}
