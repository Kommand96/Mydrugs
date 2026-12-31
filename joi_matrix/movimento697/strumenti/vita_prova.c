// Il corpo libero come nella pagina: sta in piedi, sente il bisogno di muoversi, sceglie con la rete, impara.  vita_prova <pesi> <secondi> <seme> [vai x y]
#define EMSCRIPTEN_KEEPALIVE
#define emscripten_h
#include "pagina_nat.c"
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; FILE* f = fopen(v[1], "rb"); static char w[1 << 22]; int b = f ? (int)fread(w, 1, sizeof w, f) : 0; printf("pesi %d\n", jv_pesi(w, b, atoi(v[3]))); double giro = n > 6 ? atof(v[6]) : 0; if (!jv_avvia(n > 6 ? .5 : 0, 0, giro)) return 2;
  double S_ = atof(v[2]), B[7] = {0}, st[7]; int cadute = 0, mov = 0; unsigned r = atoi(v[3]) * 77 + 5; for (int i = 0; i < 7; i++) st[i] = .3 + .5 * ((r = r * 1103515245u + 12345) >> 16 & 1023) / 1023.; memcpy(B, st, sizeof B);
  double tw = 0, tmax = 0; int k = 0; if (n > 5) { for (int i = 0; i < 50; i++) jv_passo(); printf("passi previsti %d\n", jv_vai(atof(v[4]), atof(v[5]), getenv("LU") ? atof(getenv("LU")) : .25, getenv("GI") ? atof(getenv("GI")) : .3)); }
  for (; joi_dati(S)->time < S_ && k < S_ * 100; k++) { double t0 = 1000*joi_orologio(); int e = jv_passo(); double t1 = 1000*joi_orologio() - t0; tw += t1; if (t1 > tmax) tmax = t1; if (k % 50 == 49) { double* en = jv_energia(); for (int i = 0; i < 7; i++) { B[i] = fmin(1, B[i] + .5 / 60) * exp(-fmax(0, en[15 + i] - 8) * en[0] / 150); } }
    if (e != 1) { double* u = jv_stato(); mov++; printf("%6.1f s %s tipo %.0f passi %.0f L %.2f giro %.2f | caduta prev %.2f | durata %.1f/%.1f errore %.1f/%.1f W %.0f/%.0f sorpresa %.2f | com %.2f %.2f dir %.2f\n", joi_dati(S)->time, e ? "fatto" : "CADUTA", u[18], u[19], u[20], u[21], u[23], u[24], u[37], u[26], u[39], u[27], u[40], u[49], u[3], u[4], u[5]); if (!e) { cadute++; jv_avvia(0, 0, 0); if (n > 5) break; } }
    if (n <= 5) { double* u = jv_stato(); double s = 0; for (int i = 0; i < 7; i++) s = fmax(s, B[i]); if (!u[16] && !u[17] && s > .35) { memcpy(jv_posto(), B, sizeof B); jv_decidi(.6, .5, 3, 192); } } }
  printf("movimenti %d cadute %d; %.2f ms a passo, massimo %.1f\n", mov, cadute, tw / k, tmax); return 0; }
