/* Joi 6.7 — nucleo670.c: i prodotti fra matrici del Brain in WebAssembly SIMD (f32). GPL-3.0.
 * Compila: strumenti/compila670.sh. Le matrici sono per righe, le lunghezze multiple di 16. */
#include <wasm_simd128.h>
#define FUORI(n) __attribute__((export_name(#n)))
extern unsigned char __heap_base;
FUORI(base) int base(void) { return (int)&__heap_base; }
static inline float punto(const float *a, const float *b, int n) {
  v128_t s = wasm_f32x4_splat(0), t = s, u = s, w = s;
  for (int i = 0; i < n; i += 16) {
    s = wasm_f32x4_add(s, wasm_f32x4_mul(wasm_v128_load(a + i), wasm_v128_load(b + i)));
    t = wasm_f32x4_add(t, wasm_f32x4_mul(wasm_v128_load(a + i + 4), wasm_v128_load(b + i + 4)));
    u = wasm_f32x4_add(u, wasm_f32x4_mul(wasm_v128_load(a + i + 8), wasm_v128_load(b + i + 8)));
    w = wasm_f32x4_add(w, wasm_f32x4_mul(wasm_v128_load(a + i + 12), wasm_v128_load(b + i + 12)));
  }
  s = wasm_f32x4_add(wasm_f32x4_add(s, t), wasm_f32x4_add(u, w));
  return wasm_f32x4_extract_lane(s, 0) + wasm_f32x4_extract_lane(s, 1) + wasm_f32x4_extract_lane(s, 2) + wasm_f32x4_extract_lane(s, 3);
}
static inline void somma(float *y, const float *x, float a, int n) {
  v128_t q = wasm_f32x4_splat(a);
  for (int i = 0; i < n; i += 4) wasm_v128_store(y + i, wasm_f32x4_add(wasm_v128_load(y + i), wasm_f32x4_mul(q, wasm_v128_load(x + i))));
}
/* y = A x (r righe, c colonne) */
FUORI(mv) void mv(const float *A, const float *x, float *y, int r, int c) { for (int i = 0; i < r; i++) y[i] = punto(A + (long)i * c, x, c); }
/* y += A' w */
FUORI(tmv) void tmv(const float *A, const float *w, float *y, int r, int c) { for (int i = 0; i < r; i++) if (w[i] != 0.f) somma(y, A + (long)i * c, w[i], c); }
/* A += e x' */
FUORI(rango1) void rango1(float *A, const float *e, const float *x, int r, int c) { for (int i = 0; i < r; i++) somma(A + (long)i * c, x, e[i], c); }
