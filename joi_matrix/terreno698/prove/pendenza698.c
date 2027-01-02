// In piedi e in cammino su piani inclinati. GPL-3.0.
// pendenza698 <gradi> <verso in cui sale rispetto a lei, gradi: 0 di fronte, 180 alle spalle, 90 alla sua sinistra> <materiale> <secondi in piedi> <strada m> <direzione della strada, gradi rispetto a lei> [passo] [giro]
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include "joi_terreno.h"
#ifdef JOI_DIAGNOSI
void jp_diagnosi(JoiPmc*);
#endif
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; jp_fatica(0); int c = 0;
  double p = atof(v[1]) * M_PI / 180, w = atof(v[2]) * M_PI / 180, T = atof(v[4]), D = atof(v[5]), a = atof(v[6]) * M_PI / 180, L = n > 7 ? atof(v[7]) : .17, G = n > 8 ? atof(v[8]) : .13;
  if (p != 0) jt_inclinato(p, -M_PI / 2 + w, atoi(v[3])); if (!jv_avvia(0, 0, 0)) return 3; int r = 1; double e0 = 0;      // lei guarda verso −y
#ifdef JOI_DIAGNOSI
  jp_diagnosi(PM);
#endif
  for (; c < T * 100 && r; c++) r = jv_passo(); double* s = jv_stato(); double* e = jp_energia(); printf("%5.1f %5.1f in piedi: %s %.1f s, scarto DCM %.3f, altezza %+.3f, %4.0f W", atof(v[1]), atof(v[2]), r ? "ok    " : "CADUTA", c * .01, s[6], s[10], e[1]);
  if (r && D > 0) { double x = s[3] + D * sin(a), y = s[4] - D * cos(a); int k = jv_vai(x, y, L, G); int c0 = c; r = 1; while (c - c0 < 24000 && (r = jv_passo()) == 1) c++; s = jv_stato(); e = jp_energia(); printf(" | strada %.1f m a %4.0f: %s %.1f s, manca %.2f, passi %.0f/%d, %4.0f W", D, atof(v[6]), r == 2 ? "ok    " : r ? "TEMPO " : "CADUTA", (c - c0) * .01, hypot(x - s[3], y - s[4]), s[1], k, e[1]); }
  printf("\n"); return 0; }
