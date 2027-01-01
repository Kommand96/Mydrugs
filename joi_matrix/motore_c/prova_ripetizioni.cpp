// Joi 6.9.5 — ripetizioni di fila con la fatica. uso: prova_ripetizioni cartella episodio da periodo quante fatica affatica recupera
#include <cstdio>
#include <cstdlib>
#include "joi_energia.h"
int main(int argc, char** argv) {
  char f[1024]; snprintf(f, sizeof f, "%s/joi_cmc.mjb", argv[1]); mjModel* m = mj_loadModel(f, nullptr); JoiParametri p;
  snprintf(f, sizeof f, "%s/parametri.bin", argv[1]); if (!m || !joi_carica_parametri(f, &p) || argc < 9) return 1;
  JoiMotore* s = joi_motore_crea(m, &p); JoiEpisodio ep; int i = atoi(argv[2]); snprintf(f, sizeof f, "%s/episodio_%02d.bin", argv[1], i);
  if (!joi_carica_episodio(f, m->nq, m->nv, &ep)) return 1;
  ep.giro_da = atof(argv[3]); ep.giro_periodo = atof(argv[4]); int n = atoi(argv[5]); ep.durata = n * ep.giro_periodo;
  joi_avvia(s, &ep); JoiEnergia* e = je_crea(m, &p, joi_dati(s)); if (atoi(argv[6])) joi_tetto(s, je_tetto(e)); je_fisiologia(e, atof(argv[7]), atof(argv[8]));
  double z = 9, t0 = 0, u[JE_USCITE]; int vivo = 1, k = 0;
  while (vivo) {
    vivo = joi_passo(s); je_osserva(e, joi_dati(s), 0.01); double q = joi_dati(s)->xpos[3 * p.pelvi + 2]; if (q < z) z = q;
    if (!vivo || joi_dati(s)->time - t0 >= ep.giro_periodo - 1e-6) {
      je_leggi(e, u); JoiEsito o = joi_esito(s); k++; t0 = joi_dati(s)->time;
      if (k <= 3 || k % 5 == 0 || !vivo) printf("ep %d rip %d t %.2f caduta %d err %.2f W %.1f Wp %.1f z %.3f hz %.2f MFmax %.2f fatica %.2f %.2f %.2f %.2f %.2f %.2f %.2f\n", i, k, t0, o.caduta, o.errore_rms_gradi, u[1], u[3], z, u[7], u[22], u[8],u[9],u[10],u[11],u[12],u[13],u[14]);
      je_azzera_conti(e); z = 9; fflush(stdout);
    }
  }
}
