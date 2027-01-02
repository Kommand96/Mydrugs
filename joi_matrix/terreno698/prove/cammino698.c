// In piedi e in cammino su un terreno qualunque (griglia scritta da scrivi_terreno.js), da un punto e verso una meta scelti a caso. GPL-3.0.
// cammino698 <terreno.bin | p:gradi:verso:materiale | 0> <primo seme> <quanti> [secondi in piedi] [strada minima] [strada massima]
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include "joi_terreno.h"
static double caso(unsigned* a) { *a += 0x6D2B79F5u; unsigned t = (*a ^ (*a >> 15)) * (1u | *a); t = (t + ((t ^ (t >> 7)) * (61u | t))) ^ t; return ((t ^ (t >> 14)) >> 0) / 4294967296.0; }
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; jp_fatica(0); int s0 = atoi(v[2]), N = atoi(v[3]), inp = 0, arr = 0; double T = n > 4 ? atof(v[4]) : 3, a0 = n > 5 ? atof(v[5]) : 1, a1 = n > 6 ? atof(v[6]) : 2;
  if (v[1][0] == 'p') { double g, w; int m; if (sscanf(v[1], "p:%lf:%lf:%d", &g, &w, &m) != 3) return 2; if (g > 0) jt_inclinato(g * M_PI / 180, w * M_PI / 180, m); }
  else if (v[1][0] != '0') { FILE* f = fopen(v[1], "rb"); double h[5]; if (!f || fread(h, 8, 5, f) != 5) return 2; int k = (int)(h[0] * h[1]); float* q = malloc(4 * k); unsigned char* m = malloc(k); if (fread(q, 4, k, f) != (size_t)k || fread(m, 1, k, f) != (size_t)k) return 2; fclose(f); jt_griglia((int)h[0], (int)h[1], h[2], h[3], h[4], q, m); }
  for (int i = 0; i < N; i++) { unsigned a = (s0 + i) * 2654435761u; double x = 4 * (caso(&a) - .5), y = 4 * (caso(&a) - .5), g = 2 * M_PI * caso(&a), D = a0 + (a1 - a0) * caso(&a), w = 2 * M_PI * caso(&a), W = 0; int c = 0, r = 1, k = 0; if (!jv_avvia(x, y, g)) return 3;
    for (; c < T * 100 && r; c++) r = jv_passo(); double* e = jp_energia(); W = e[1]; double* s = jv_stato(); printf("s%d %s da %+.1f %+.1f ", s0 + i, r ? "in piedi" : "CADUTA DA FERMA", x, y); if (!r) { printf("dopo %.1f s\n", .01 * c); continue; } inp++;
    double X = s[3] + D * cos(w), Y = s[4] + D * sin(w); if (!jv_vai(X, Y, 0, 0)) { printf("non parte\n"); continue; } int c0 = c; while (c - c0 < 24000 && (r = jv_passo()) == 1) { c++; if (jt_attivo == 2 && 0) k++; } s = jv_stato(); e = jp_energia(); double manca = hypot(X - s[3], Y - s[4]); int ok = r == 2 && manca < .3; arr += ok; printf("%.0f W | %.1f m: %s in %.1f s, manca %.2f, passi %.0f, %.0f W\n", W, D, ok ? "arrivata" : r ? "fermata prima" : "CADUTA", .01 * (c - c0), manca, s[12], e[1]); fflush(stdout); }
  printf("TOTALE %s: in piedi %d/%d, arrivata %d/%d\n", v[1], inp, N, arr, N); return 0; }
