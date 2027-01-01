// Joi 6.9.7 — esegue traiettorie qualunque col motore (maestro CMC, riflessi, fisica) e ne misura l'esito. GPL-3.0.
// uso: node prova_traiettorie.js <cartella con joi_cmc.mjb e parametri.bin> [-t cartella tracce] file.bin ...      (file: come gli episodi)
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "joi_motore.h"
#include "joi_energia.h"
int main(int c, char** v) {
  char f[1024]; snprintf(f, sizeof f, "%s/joi_cmc.mjb", v[1]);
  mjModel* m = mj_loadModel(f, 0); JoiParametri p; snprintf(f, sizeof f, "%s/parametri.bin", v[1]);
  if (!m || !joi_carica_parametri(f, &p)) return 1;
  JoiMotore* s = joi_motore_crea(m, &p); JoiEnergia* en = 0; const char* tracce = 0; int da = 2;
  if (c > 3 && !strcmp(v[2], "-t")) { tracce = v[3]; da = 4; }
  mjData* rif = mj_makeData(m); double *q = (double*)calloc(m->nq, 8), *qd = (double*)calloc(m->nv, 8), *qa = (double*)calloc(m->nv, 8);
  for (int k = da; k < c; k++) {
    JoiEpisodio e; if (!joi_carica_episodio(v[k], m->nq, m->nv, &e)) { printf("{\"f\":\"%s\",\"errore\":1}\n", v[k]); continue; }
    e.durata = (e.n - 1) * e.dt; joi_avvia(s, &e); if (!en) en = je_crea(m, &p, joi_dati(s)); je_azzera_conti(en);
    FILE* t = 0; if (tracce) { const char* b = strrchr(v[k], '/'); snprintf(f, sizeof f, "%s/%s", tracce, b ? b + 1 : v[k]); t = fopen(f, "wb"); }
    double com = 0, comz = 0, amax = 0, pel = 0; int n = 0, vivo = 1, satura = 0;
    while (vivo) {
      vivo = joi_passo(s); mjData* d = joi_dati(s); je_osserva(en, d, 0.01); if (t) fwrite(d->qpos, 8, m->nq, t);
      joi_riferimento(&e, d->time, q, qd, qa); memcpy(rif->qpos, q, 8 * m->nq); mj_kinematics(m, rif); mj_comPos(m, rif);
      double dx = d->subtree_com[0] - rif->subtree_com[0], dy = d->subtree_com[1] - rif->subtree_com[1], r = sqrt(dx * dx + dy * dy); if (r > com) com = r;
      double dz = fabs(d->subtree_com[2] - rif->subtree_com[2]); if (dz > comz) comz = dz;
      double me = 0; for (int j = 0; j < p.nmus; j++) { double a = d->act[m->actuator_actadr[p.mus[j]]]; me += a; if (a > .99) satura++; } me /= p.nmus; if (me > amax) amax = me; pel = d->xpos[3 * p.pelvi + 2]; n++;
    }
    if (t) fclose(t);
    double E[JE_USCITE]; je_leggi(en, E); JoiEsito r = joi_esito(s);
    printf("{\"f\":\"%s\",\"cade\":%d,\"t\":%.2f,\"di\":%.2f,\"errore\":%.3f,\"com\":%.4f,\"comz\":%.4f,\"att\":%.3f,\"satura\":%.2f,\"J\":%.1f,\"iter\":%.1f,\"ms\":%.2f,\"pelvi\":%.3f}\n", v[k], r.caduta, r.durata, e.durata, r.errore_rms_gradi, com, comz, amax, satura / (double)n, E[2], r.iterazioni_medie, r.ms_totale, pel);
    fflush(stdout); joi_libera_episodio(&e);
  }
  return 0;
}
