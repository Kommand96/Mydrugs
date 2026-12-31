// Camminate chieste una dietro l'altra allo stesso corpo, come nella pagina (compilare con strumenti/vita_nat.sh). GPL-3.0.
// seguito697 <rete> <semi da> <a> <camminate per sessione> <pausa s> <prudente 0/1/2>
// prudente 1: come il lavoratore della pagina. La rete stima il rischio con la stanchezza di adesso; sopra 0,15 riposa in piedi finché scende sotto 0,08 (al massimo 4 minuti), poi va
// prudente 2: in più, lunghezza del passo e giro a ogni passo li sceglie la rete (come nella pagina); 0 e 1: 22 cm e 0,2 rad
// una riga per camminata: passo e giro usati, seme, quale, x, y, passi, caduta, durata, W, rischio stimato alla richiesta e alla partenza, secondi di riposo, fatica per regione alla partenza
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
static unsigned long long zz; static double Uz(void) { zz ^= zz << 13; zz ^= zz >> 7; zz ^= zz << 17; return (zz >> 11) / 9007199254740992.0; }
static double rischio(double x, double y) { double* s = jv_stato(), b = atan2(x - s[3], s[4] - y) - s[5]; return jv_rischio(hypot(x - s[3], y - s[4]), fabs(atan2(sin(b), cos(b)))); }
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; FILE* f = fopen(v[1], "rb"); if (!f) return 2; static char pesi[1 << 22]; int np = (int)fread(pesi, 1, sizeof pesi, f); fclose(f);
  int A = atoi(v[2]), B = atoi(v[3]), K = atoi(v[4]), Q = atoi(v[6]); double P_ = atof(v[5]); jp_fatica(1);
  for (int s = A; s < B; s++) {
    zz = 88172645463325252ull ^ ((unsigned long long)s * 2654435761ull); for (int i = 0; i < 20; i++) Uz(); for (int i = 0; i < 7; i++) jp_posto_fatica()[i] = 0; if (!jv_avvia(0, 0, 0)) return 3; jp_metti_fatica(); if (!jv_pesi(pesi, np, s)) return 4;
    for (int i = 0, n = K > 1 ? 200 : 150 + (int)(200 * Uz()); i < n; i++) jv_passo();      // una sola camminata: si parte da un istante a caso, se no le strade nella stessa direzione sono la stessa prova
    for (int k = 0; k < K; k++) {
      double* q = jv_stato(), x, y; do { x = -2 + 4 * Uz(); y = -2 + 4 * Uz(); } while (hypot(x - q[3], y - q[4]) < .8); if (k) for (int i = 0; i < (int)(P_ * 100); i++) jv_passo();
      double r0 = rischio(x, y), r1 = r0; int a = 0; if (Q && r0 > .15) while (r1 >= .08 && a < 24000) { jv_passo(); if (++a % 50 == 0) r1 = rischio(x, y); }
      double e[32]; memcpy(e, jp_energia(), sizeof e); if (Q > 1) rischio(x, y); int p = Q > 1 ? jv_vai(x, y, 0, 0) : jv_vai(x, y, .22, .2), r = 1, c = 0; if (!p) continue; while (c < 6000 && (r = jv_passo()) == 1) c++; double* z = jp_energia();
      printf("%.2f %.2f %d %d %.2f %.2f %d %d %.2f %.0f %.3f %.3f %.0f |", PASSO_LUNGO, PASSO_GIRA, s, k, x, y, p, r == 0, c * .01, z[1], r0, r1, a * .01); for (int i = 0; i < 7; i++) printf(" %.2f", e[24 + i]); printf("\n"); fflush(stdout); if (r == 0) { if (!jv_avvia(0, 0, 0)) return 3; for (int i = 0; i < 200; i++) jv_passo(); }      // è caduta: riparte dal centro, con la stanchezza che aveva
    }
  }
  return 0; }
