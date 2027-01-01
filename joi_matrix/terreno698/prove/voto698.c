// Un tratto del rialzarsi, senza pensare, da tanti stati: quanto vale. Per addestrare. GPL-3.0.
// voto698 <gradi> <verso> <materiale> <fase> <fase d'arrivo> <secondi da reggere> <stato> [<stato> …]   stampa: voto medio, quanti riescono, e uno per uno
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include "joi_terreno.h"
#include "joi_alzata.h"
#include "joi_pensa.h"
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; jp_fatica(0); double p = atof(v[1]) * M_PI / 180, w = atof(v[2]) * M_PI / 180; if (p != 0) jt_inclinato(p, -M_PI / 2 + w, atoi(v[3])); if (!jv_avvia(0, 0, 0)) return 3; JoiAlzata* A = ja_crea(M, &P, S); JoiPensa* R = jr_crea(M, S, A, PM); if (!R) return 5;
  double *q = malloc(8 * M->nq), *qd = malloc(8 * M->nv), *at = malloc(8 * M->na), h, som = 0, V[256], T[256]; int k = 0, ok = 0;
  for (int i = 7; i < n && k < 256; i++) { FILE* f = fopen(v[i], "rb"); if (!f || fread(q, 8, M->nq, f) != (size_t)M->nq || fread(qd, 8, M->nv, f) != (size_t)M->nv || fread(at, 8, M->na, f) != (size_t)M->na || fread(&h, 8, 1, f) != 1) return 4; fclose(f); V[k] = jr_voto(R, q, qd, at, atoi(v[4]), h, atoi(v[5]), atof(v[6]), T + k); som += V[k]; ok += V[k] < 1; k++; }
  printf("%.4f %d/%d |", som / k, ok, k); for (int i = 0; i < k; i++) printf(" %.2f(%.1f)", V[i], T[i]); printf("\n"); return 0; }
