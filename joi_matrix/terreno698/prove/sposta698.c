// Lo stesso stato, qui e spostato di (dx, dy): il corpo deve fare esattamente le stesse cose. GPL-3.0.
// sposta698 <stato> <fase> <dx> <dy> <passi>
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include "joi_terreno.h"
#include "joi_alzata.h"
#include "joi_pensa.h"
int main(int n, char** v) {
  if (jp_carica() <= 0) return 1; jp_fatica(0); if (!jv_avvia(0, 0, 0)) return 3; JoiAlzata* A = ja_crea(M, &P, S); mjData* d = joi_dati(S); double h, *q = malloc(8 * M->nq), *qd = malloc(8 * M->nv), *at = malloc(8 * M->na);
  FILE* f = fopen(v[1], "rb"); if (!f || fread(q, 8, M->nq, f) != (size_t)M->nq || fread(qd, 8, M->nv, f) != (size_t)M->nv || fread(at, 8, M->na, f) != (size_t)M->na || fread(&h, 8, 1, f) != 1) return 4; fclose(f); int K = atoi(v[5]); double *Z[2], D[2] = {atof(v[3]), atof(v[4])}; int w = M->nq + M->nv + M->na + M->nu + 4;
  for (int g = 0; g < 2; g++) { Z[g] = malloc(8 * w * K); double* x = malloc(8 * M->nq); mju_copy(x, q, M->nq); if (g) { x[0] += D[0]; x[1] += D[1]; } joi_guida(S, NULL, NULL); d->time = 0; joi_riparti(S, x, qd, at); ja_riprendi(A, atoi(v[2]), h);
    for (int k = 0; k < K; k++) { joi_passo(S); double* o = Z[g] + k * w; mju_copy(o, d->qpos, M->nq); if (g) { o[0] -= D[0]; o[1] -= D[1]; } o += M->nq; mju_copy(o, d->qvel, M->nv); o += M->nv; mju_copy(o, d->act, M->na); o += M->na; mju_copy(o, d->ctrl, M->nu); o[M->nu] = d->nefc; o[M->nu + 1] = d->ncon; } }
  for (int k = 0; k < K; k++) { double m[4] = {0}; int l[4] = {M->nq, M->nv, M->na, M->nu}, c = 0; for (int b = 0; b < 4; b++) for (int i = 0; i < l[b]; i++, c++) m[b] = fmax(m[b], fabs(Z[0][k * w + c] - Z[1][k * w + c])); printf("passo %d: scarto qpos %.2g qvel %.2g act %.2g ctrl %.2g | vincoli %g %g contatti %g %g\n", k + 1, m[0], m[1], m[2], m[3], Z[0][k * w + c], Z[1][k * w + c], Z[0][k * w + c + 1], Z[1][k * w + c + 1]); } return 0; }
