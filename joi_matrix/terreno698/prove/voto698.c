// Un tratto del rialzarsi, senza pensare, da tanti stati: quanto vale. Per addestrare. GPL-3.0.
// voto698 <gradi> <verso> <materiale> <fase> <fase d'arrivo> <secondi da reggere> <stato> [<stato> …]   stampa: voto medio, quanti riescono, e uno per uno
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include "joi_terreno.h"
#include "joi_alzata.h"
#include "joi_pensa.h"
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; jp_fatica(0); double p = atof(v[1]) * M_PI / 180, w = atof(v[2]) * M_PI / 180; if (p != 0) jt_inclinato(p, -M_PI / 2 + w, atoi(v[3])); if (!jv_avvia(0, 0, 0)) return 3; JoiAlzata* A = ja_crea(M, &P, S); JoiPensa* R = jr_crea(M, S, A, PM); if (!R) return 5;
  double O[256][2]; double *q = malloc(8 * M->nq), *qd = malloc(8 * M->nv), *at = malloc(8 * M->na), h, som = 0, V[256], T[256]; int k = 0, ok = 0;
  if (getenv("SERVE")) {      // resta acceso: fa una volta la parte prima della fase SERVE, poi legge righe «nome valore … | 320 correzioni» e risponde
    int da = atoi(getenv("SERVE")), np = 0; static double* sv[256]; for (int i = 7; i < n; i++) { FILE* f = fopen(v[i], "rb"); if (!f || fread(q, 8, M->nq, f) != (size_t)M->nq || fread(qd, 8, M->nv, f) != (size_t)M->nv || fread(at, 8, M->na, f) != (size_t)M->na || fread(&h, 8, 1, f) != 1) return 4; fclose(f); if (atoi(v[4]) == da) { double* w = sv[np++] = malloc(8 * (M->nq + M->nv + M->na + 1)); memcpy(w, q, 8 * M->nq); memcpy(w + M->nq, qd, 8 * M->nv); memcpy(w + M->nq + M->nv, at, 8 * M->na); w[M->nq + M->nv + M->na] = h; continue; } int z = jr_prefisso(R, q, qd, at, atoi(v[4]), h, da); if (z) np = z; }      // se si parte già da quella fase, le tappe vanno rifatte ogni volta coi valori nuovi
    printf("pronti %d\n", np); fflush(stdout); static char R_[1 << 20]; static double C[320];
    while (fgets(R_, sizeof R_, stdin)) { char* e = R_; for (;;) { char nm[40]; int z = 0; while (*e == ' ') e++; if (*e == '|' || !*e || *e == '\n') break; while (*e && *e != ' ' && z < 39) nm[z++] = *e++; nm[z] = 0; if (!ja_valore(nm, strtod(e, &e))) { fprintf(stderr, "manopola ignota %s\n", nm); return 6; } } if (*e == '|') { e++; for (int j = 0; j < 320; j++) C[j] = strtod(e, &e); ja_correggi(C); }
      som = 0; ok = 0; for (int i = 0; i < np; i++) { V[i] = sv[i] ? jr_voto(R, sv[i], sv[i] + M->nq, sv[i] + M->nq + M->nv, da, sv[i][M->nq + M->nv + M->na], atoi(v[5]), atof(v[6]), T + i) : jr_voto_da(R, i, da, atoi(v[5]), atof(v[6]), T + i); som += V[i]; ok += V[i] < 1; } printf("%.4f %d/%d |", som / np, ok, np); for (int i = 0; i < np; i++) printf(" %.2f(%.1f)", V[i], T[i]); printf("\n"); fflush(stdout); }
    return 0; }
  for (int i = 7; i < n && k < 256; i++) { FILE* f = fopen(v[i], "rb"); if (!f || fread(q, 8, M->nq, f) != (size_t)M->nq || fread(qd, 8, M->nv, f) != (size_t)M->nv || fread(at, 8, M->na, f) != (size_t)M->na || fread(&h, 8, 1, f) != 1) return 4; fclose(f); V[k] = jr_voto(R, q, qd, at, atoi(v[4]), h, atoi(v[5]), atof(v[6]), T + k); ja_piede_davanti(A, O[k]); som += V[k]; ok += T[k] > 0 && V[k] < 1.0; k++; }
  printf("%.4f %d/%d |", som / k, ok, k); for (int i = 0; i < k; i++) printf(" %.2f(%.1f %+.2f%+.2f)", V[i], T[i], O[i][0], O[i][1]); printf("\n"); return 0; }
