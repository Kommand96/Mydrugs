// Joi 6.9.5 — misura dei costi: ogni episodio, con la fatica spenta o accesa. uso: prova_energia cartella fatica(0/1) ripetizioni episodi...
#include <cstdio>
#include <cstdlib>
#include "joi_energia.h"
int main(int argc, char** argv) {
  char f[1024]; snprintf(f, sizeof f, "%s/joi_cmc.mjb", argv[1]); mjModel* m = mj_loadModel(f, nullptr); JoiParametri p;
  snprintf(f, sizeof f, "%s/parametri.bin", argv[1]); if (!m || !joi_carica_parametri(f, &p)) return 1;
  JoiMotore* s = joi_motore_crea(m, &p); int fatica = atoi(argv[2]), rip = atoi(argv[3]);
  mjData* d = joi_dati(s); JoiEnergia* e = nullptr;
  for (int k = 4; k < argc; k++) for (int r = 0; r < rip; r++) {
    JoiEpisodio ep; int i = atoi(argv[k]); snprintf(f, sizeof f, "%s/episodio_%02d.bin", argv[1], i); if (!joi_carica_episodio(f, m->nq, m->nv, &ep)) continue;
    joi_tetto(s, nullptr); if (e && fatica) joi_tetto(s, je_tetto(e));
    joi_avvia(s, &ep);
    if (!e) { e = je_crea(m, &p, d); if (fatica) joi_tetto(s, je_tetto(e)); }
    je_azzera_conti(e); double zmin = 9, zmax = 0; int vivo = 1;
    while (vivo) { vivo = joi_passo(s); je_osserva(e, d, 0.01); double z = d->xpos[3 * p.pelvi + 2]; if (z < zmin) zmin = z; if (z > zmax) zmax = z; }
    JoiEsito o = joi_esito(s); double u[JE_USCITE]; je_leggi(e, u);
    printf("{\"i\":%d,\"rip\":%d,\"caduta\":%d,\"durata\":%.2f,\"err\":%.4f,\"W\":%.2f,\"Wu\":%.2f,\"Wp\":%.2f,\"Wn\":%.2f,\"massa\":%.2f,\"att\":%.4f,\"hz\":%.3f,\"zmin\":%.3f,\"zmax\":%.3f,\"MFmax\":%.3f,\"fat\":[%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f],\"reg\":[%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f]}\n",
      i, r, o.caduta, o.durata, o.errore_rms_gradi, u[1], u[2], u[3], u[4], u[5], u[6], u[7], zmin, zmax, u[22], u[8],u[9],u[10],u[11],u[12],u[13],u[14],u[15],u[16],u[17],u[18],u[19],u[20],u[21]);
    fflush(stdout); joi_libera_episodio(&ep);
  }
  return 0;
}
