/* mini.c — un codificatore di tipo BERT (MiniLM) con pesi a 8 bit e attivazioni a 7 bit per gettone. GPL-3.0.
 * Lo stesso sorgente si compila in WebAssembly per la pagina e in nativo per le misure: le somme intere sono identiche.
 * Attivazioni: q = round(x / s) + z, 0..127, scala e zero per ogni gettone; con i7 le istruzioni «relaxed dot» danno lo stesso risultato su ogni processore.
 * Scale per componente (intero 9 dell'intestazione = 1): le attivazioni si moltiplicano per c prima di arrotondarle e i pesi sono già divisi per c. Servono ai modelli con poche componenti enormi (XLM-R). */
#include <stdint.h>
#include <stddef.h>
#ifdef __wasm__
#include <wasm_simd128.h>
extern unsigned char __heap_base; static uintptr_t cima = 0;
__attribute__((export_name("alloca_"))) void *alloca_(uint32_t n) { if (!cima) cima = ((uintptr_t)&__heap_base + 63) & ~63; uintptr_t p = cima; cima = (cima + n + 63) & ~63u; uint32_t pg = (cima + 65535) >> 16, h = __builtin_wasm_memory_size(0); if (pg > h && __builtin_wasm_memory_grow(0, pg - h) == (size_t)-1) return 0; return (void *)p; }
#define ESPORTA(n) __attribute__((export_name(#n)))
static inline float radice(float x) { return __builtin_sqrtf(x); }
static inline float tondo(float x) { return __builtin_rintf(x); }
void *memcpy(void *d, const void *s, size_t n) { char *a = d; const char *b = s; while (n--) *a++ = *b++; return d; }
void *memset(void *d, int c, size_t n) { char *a = d; while (n--) *a++ = c; return d; }
#else
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include <immintrin.h>
#define ESPORTA(n)
static void *alloca_(size_t n) { void *p = aligned_alloc(64, (n + 63) & ~63ul); return p; }
static inline float radice(float x) { return sqrtf(x); }
static inline float tondo(float x) { return rintf(x); }
#endif
typedef struct { int in, out; const int8_t *w; const float *s, *b; const int32_t *t; const float *c; } Lin;          /* w[out][in], scala per riga, somma dei pesi per riga, scala delle attivazioni per componente (può mancare) */
typedef struct { Lin qkv, o, f1, f2; const float *n1, *b1, *n2, *b2; } Strato;
typedef struct { int nv, d, nl, nh, ff, np, nt, nu; const int8_t *ev; const float *es, *ep, *et, *en, *eb; Strato st[12]; Lin testa; int max; float *h, *a, *q, *f, *sc, *kt; uint8_t *u; float *us; int32_t *uz; float *fuori, *pari; } Mini;
static inline float esp(float x) {                                                                     /* e^x, errore relativo ~2e-7 */
  x = x < -87.f ? -87.f : x > 87.f ? 87.f : x; float n = tondo(x * 1.44269504088896341f), r = x - n * 0.693359375f + n * 2.12194440e-4f;
  float p = 1.9875691500e-4f; p = p * r + 1.3981999507e-3f; p = p * r + 8.3334519073e-3f; p = p * r + 4.1665795894e-2f; p = p * r + 1.6666665459e-1f; p = p * r + 5.0000001201e-1f; p = p * r * r + r + 1.f;
  union { int32_t i; float f; } v; v.i = ((int32_t)n + 127) << 23; return p * v.f;
}
static void gelu(float *x, int n) {
  for (int i = 0; i < n; i++) { float v = x[i], a = __builtin_fabsf(v) * 0.70710678118654752f, t = 1.f / (1.f + 0.3275911f * a), e = 1.f - ((((1.061405429f * t - 1.453152027f) * t + 1.421413741f) * t - 0.284496736f) * t + 0.254829592f) * t * esp(-a * a); x[i] = .5f * (v + __builtin_fabsf(v) * e); }
}
static void norma(float *x, int d, const float *g, const float *b) {
  float m = 0, v = 0; for (int i = 0; i < d; i++) m += x[i]; m /= d; for (int i = 0; i < d; i++) { x[i] -= m; v += x[i] * x[i]; } v = 1.f / radice(v / d + 1e-12f); for (int i = 0; i < d; i++) x[i] = x[i] * v * g[i] + b[i];
}
/* righe r0..r0+3 dei pesi per un gettone: quattro somme intere */
static inline void quattro(const uint8_t *restrict u, const int8_t *restrict w, int n, int32_t *restrict o) {
#if defined(__wasm_relaxed_simd__)
  v128_t a = wasm_i32x4_splat(0), b = a, c = a, d = a;
  for (int i = 0; i < n; i += 16) { v128_t x = wasm_v128_load(u + i); a = wasm_i32x4_relaxed_dot_i8x16_i7x16_add(wasm_v128_load(w + i), x, a); b = wasm_i32x4_relaxed_dot_i8x16_i7x16_add(wasm_v128_load(w + n + i), x, b); c = wasm_i32x4_relaxed_dot_i8x16_i7x16_add(wasm_v128_load(w + 2 * n + i), x, c); d = wasm_i32x4_relaxed_dot_i8x16_i7x16_add(wasm_v128_load(w + 3 * n + i), x, d); }
#elif defined(__wasm__)
  v128_t a = wasm_i32x4_splat(0), b = a, c = a, d = a;
  for (int i = 0; i < n; i += 8) { v128_t x = wasm_u16x8_load8x8(u + i); a = wasm_i32x4_add(a, wasm_i32x4_dot_i16x8(wasm_i16x8_load8x8(w + i), x)); b = wasm_i32x4_add(b, wasm_i32x4_dot_i16x8(wasm_i16x8_load8x8(w + n + i), x)); c = wasm_i32x4_add(c, wasm_i32x4_dot_i16x8(wasm_i16x8_load8x8(w + 2 * n + i), x)); d = wasm_i32x4_add(d, wasm_i32x4_dot_i16x8(wasm_i16x8_load8x8(w + 3 * n + i), x)); }
#elif defined(__AVX512VNNI__)
  __m512i a = _mm512_setzero_si512(), b = a, c = a, d = a;
  for (int i = 0; i < n; i += 64) { __m512i x = _mm512_loadu_si512(u + i); a = _mm512_dpbusd_epi32(a, x, _mm512_loadu_si512(w + i)); b = _mm512_dpbusd_epi32(b, x, _mm512_loadu_si512(w + n + i)); c = _mm512_dpbusd_epi32(c, x, _mm512_loadu_si512(w + 2 * n + i)); d = _mm512_dpbusd_epi32(d, x, _mm512_loadu_si512(w + 3 * n + i)); }
  o[0] = _mm512_reduce_add_epi32(a); o[1] = _mm512_reduce_add_epi32(b); o[2] = _mm512_reduce_add_epi32(c); o[3] = _mm512_reduce_add_epi32(d); return;
#else
  for (int r = 0; r < 4; r++) { int32_t s = 0; for (int i = 0; i < n; i++) s += (int32_t)u[i] * w[r * n + i]; o[r] = s; } return;
#endif
#ifdef __wasm__
  v128_t ab0 = wasm_i32x4_shuffle(a, b, 0, 4, 1, 5), ab1 = wasm_i32x4_shuffle(a, b, 2, 6, 3, 7), cd0 = wasm_i32x4_shuffle(c, d, 0, 4, 1, 5), cd1 = wasm_i32x4_shuffle(c, d, 2, 6, 3, 7); v128_t p = wasm_i32x4_add(ab0, ab1), q = wasm_i32x4_add(cd0, cd1); wasm_v128_store(o, wasm_i32x4_add(wasm_i64x2_shuffle(p, q, 0, 2), wasm_i64x2_shuffle(p, q, 1, 3)));
#endif
}
/* y[n][out] = x[n][in] * W + b */
static void lineare(Mini *m, const Lin *l, const float *x, int n, float *y) {
  int in = l->in, out = l->out;
  for (int k = 0; k < n; k++) {
    const float *v = x + (size_t)k * in; if (l->c) { for (int i = 0; i < in; i++) m->pari[i] = v[i] * l->c[i]; v = m->pari; } float a = 0, b = 0; for (int i = 0; i < in; i++) { a = v[i] < a ? v[i] : a; b = v[i] > b ? v[i] : b; }
    float s = (b - a) / 127.f; if (s < 1e-12f) s = 1e-12f; float r = 1.f / s; int z = (int)tondo(-a * r); z = z < 0 ? 0 : z > 127 ? 127 : z; uint8_t *u = m->u + (size_t)k * in;
    for (int i = 0; i < in; i++) { float t = tondo(v[i] * r) + (float)z; t = t < 0.f ? 0.f : t > 127.f ? 127.f : t; u[i] = (uint8_t)t; } m->us[k] = s; m->uz[k] = z;
  }
  for (int j = 0; j < out; j += 4) { const int8_t *w = l->w + (size_t)j * in; for (int k = 0; k < n; k++) { int32_t o[4]; quattro(m->u + (size_t)k * in, w, in, o); float *q = y + (size_t)k * out + j; for (int c = 0; c < 4; c++) q[c] = (float)(o[c] - m->uz[k] * l->t[j + c]) * m->us[k] * l->s[j + c] + l->b[j + c]; } }
}
static void attenzione(Mini *m, const Strato *s, int n) {
  int d = m->d, H = m->nh, c = d / H; lineare(m, &s->qkv, m->h, n, m->q); float sc = 1.f / radice((float)c); memset(m->a, 0, sizeof(float) * n * d);
  for (int h = 0; h < H; h++) {
    float *K = m->kt; for (int j = 0; j < n; j++) for (int e = 0; e < c; e++) K[e * n + j] = m->q[(size_t)j * 3 * d + d + h * c + e];
    for (int i = 0; i < n; i++) {
      const float *Q = m->q + (size_t)i * 3 * d + h * c; float *restrict p = m->sc; memset(p, 0, sizeof(float) * n);
      for (int e = 0; e < c; e += 4) { float q0 = Q[e] * sc, q1 = Q[e + 1] * sc, q2 = Q[e + 2] * sc, q3 = Q[e + 3] * sc; const float *restrict k0 = K + e * n, *restrict k1 = k0 + n, *restrict k2 = k1 + n, *restrict k3 = k2 + n; for (int j = 0; j < n; j++) p[j] += q0 * k0[j] + q1 * k1[j] + q2 * k2[j] + q3 * k3[j]; }
      float mx = p[0]; for (int j = 1; j < n; j++) mx = p[j] > mx ? p[j] : mx; float t = 0; for (int j = 0; j < n; j++) p[j] = esp(p[j] - mx); for (int j = 0; j < n; j++) t += p[j]; t = 1.f / t;
      float *restrict o = m->a + (size_t)i * d + h * c; for (int j = 0; j < n; j++) { float g = p[j] * t; if (g < 1e-7f) continue; const float *restrict v = m->q + (size_t)j * 3 * d + 2 * d + h * c; for (int e = 0; e < c; e++) o[e] += g * v[e]; }
    }
  }
  lineare(m, &s->o, m->a, n, m->f); for (int i = 0; i < n * d; i++) m->h[i] += m->f[i]; for (int i = 0; i < n; i++) norma(m->h + (size_t)i * d, d, s->n1, s->b1);
}
static const uint8_t *P; static int conC; static void *prendi(size_t n) { const uint8_t *p = P; P += (n + 63) & ~63ul; return (void *)p; }
static void prendiLin(Lin *l, int in, int out) { l->in = in; l->out = out; l->w = prendi((size_t)in * out); l->s = prendi(4 * out); l->b = prendi(4 * out); l->t = prendi(4 * out); l->c = conC ? prendi(4 * in) : 0; }
/* il modello è un blocco unico: 16 interi, poi le tabelle allineate a 64 byte */
ESPORTA(crea) Mini *crea(const uint8_t *dati, int max) {
  Mini *m = alloca_(sizeof(Mini)); const int32_t *t = (const int32_t *)dati; m->nv = t[1]; m->d = t[2]; m->nl = t[3]; m->nh = t[4]; m->ff = t[5]; m->np = t[6]; m->nt = t[7]; m->nu = t[8]; conC = t[9]; P = dati + 64; int d = m->d;
  m->ev = prendi((size_t)m->nv * d); m->es = prendi(4 * m->nv); m->ep = prendi(4 * m->np * d); m->et = prendi(4 * m->nt * d); m->en = prendi(4 * d); m->eb = prendi(4 * d);
  for (int i = 0; i < m->nl; i++) { Strato *s = m->st + i; prendiLin(&s->qkv, d, 3 * d); prendiLin(&s->o, d, d); s->n1 = prendi(4 * d); s->b1 = prendi(4 * d); prendiLin(&s->f1, d, m->ff); prendiLin(&s->f2, m->ff, d); s->n2 = prendi(4 * d); s->b2 = prendi(4 * d); }
  prendiLin(&m->testa, d, m->nu); m->max = max; m->h = alloca_(4 * max * d); m->a = alloca_(4 * max * d); m->q = alloca_(4 * max * 3 * d); m->f = alloca_(4 * max * m->ff); m->sc = alloca_(4 * max); m->kt = alloca_(4 * max * (d / m->nh)); m->u = alloca_(max * m->ff); m->us = alloca_(4 * max); m->uz = alloca_(4 * max); m->fuori = alloca_(4 * max * m->nu); m->pari = alloca_(4 * (m->ff > d ? m->ff : d)); return m;
}
/* ids: gettoni; tipo: segmento, può mancare. Restituisce fuori[n][nu], la testa applicata a ogni gettone (media = 1: alla media dei gettoni) */
ESPORTA(corri) float *corri(Mini *m, const int32_t *ids, const int32_t *tipo, int n, int media) {
  int d = m->d; if (n > m->max) n = m->max; if (n > m->np) n = m->np;
  for (int i = 0; i < n; i++) { const int8_t *e = m->ev + (size_t)ids[i] * d; float s = m->es[ids[i]]; const float *p = m->ep + i * d, *t = m->et + (tipo ? tipo[i] : 0) * d; float *h = m->h + (size_t)i * d; for (int j = 0; j < d; j++) h[j] = e[j] * s + p[j] + t[j]; norma(h, d, m->en, m->eb); }
  for (int l = 0; l < m->nl; l++) { const Strato *s = m->st + l; attenzione(m, s, n); lineare(m, &s->f1, m->h, n, m->f); gelu(m->f, n * m->ff); lineare(m, &s->f2, m->f, n, m->a); for (int i = 0; i < n * d; i++) m->h[i] += m->a[i]; for (int i = 0; i < n; i++) norma(m->h + (size_t)i * d, d, s->n2, s->b2); }
  if (media) { for (int i = 1; i < n; i++) for (int j = 0; j < d; j++) m->h[j] += m->h[(size_t)i * d + j]; for (int j = 0; j < d; j++) m->h[j] /= n; n = 1; }
  lineare(m, &m->testa, m->h, n, m->fuori); return m->fuori;
}
/* dopo corri(…, media = 1): la media dei gettoni prima della testa, d numeri */
ESPORTA(nascosto) float *nascosto(Mini *m) { return m->h; }
