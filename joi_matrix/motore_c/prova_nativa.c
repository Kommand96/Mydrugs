// Joi MATRIX — test cieco del sistema motorio in C: i 17 episodi esportati da
// strumenti/esporta_motore_c.py. Stampa una riga JSON per episodio.
// uso: prova_nativa cartella_dati [episodio ...]
#include <stdio.h>
#include <stdlib.h>
#include "joi_motore.h"

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "uso: %s cartella_dati [episodi...]\n", argv[0]); return 1; }
  char f[1024], err[1000];
  snprintf(f, sizeof f, "%s/joi_cmc.mjb", argv[1]);
  double t = joi_orologio();
  mjModel* m = mj_loadModel(f, NULL);
  if (!m) { fprintf(stderr, "modello non caricato: %s\n", f); return 1; }
  JoiParametri p;
  snprintf(f, sizeof f, "%s/parametri.bin", argv[1]);
  if (!joi_carica_parametri(f, &p)) { fprintf(stderr, "parametri non validi\n"); return 1; }
  fprintf(stderr, "modello: nq %d nv %d nu %d, muscoli %d, caricato in %.1f s\n", (int)m->nq, (int)m->nv, (int)m->nu, p.nmus, joi_orologio() - t);
  (void)err;
  JoiMotore* s = joi_motore_crea(m, &p);
  int n = argc > 2 ? argc - 2 : 17;
  for (int k = 0; k < n; k++) {
    int i = argc > 2 ? atoi(argv[2 + k]) : k;
    JoiEpisodio e;
    snprintf(f, sizeof f, "%s/episodio_%02d.bin", argv[1], i);
    if (!joi_carica_episodio(f, m->nq, m->nv, &e)) { fprintf(stderr, "episodio %d non letto\n", i); continue; }
    JoiEsito r = joi_prova(s, &e);
    printf("{\"i\": %d, \"caduta\": %s, \"durata\": %.3f, \"errore_rms_gradi\": %.4f, "
           "\"ms_maestro\": %.3f, \"ms_riflessi\": %.3f, \"ms_fisica\": %.3f, \"ms_totale\": %.3f, "
           "\"tempo_reale\": %.3f, \"iterazioni_medie\": %.2f, \"scarto_max\": %.2e}\n",
           i, r.caduta ? "true" : "false", r.durata, r.errore_rms_gradi, r.ms_maestro, r.ms_riflessi,
           r.ms_fisica, r.ms_totale, r.tempo_reale, r.iterazioni_medie, r.scarto_max);
    fflush(stdout);
#ifdef JOI_TEMPI
    { extern double joi_t[8]; const char* n[] = {"forward", "solveM+H", "Y/StT/HJM", "G e y", "duale"};
      extern double joi_n[8];
      fprintf(stderr, "  chol/passo %.1f  nL medio %.1f  K medio %.1f  iter/passo %.1f  libere %.0f  cambi/iter %.1f\n", joi_n[0]/r.passi, joi_n[1]/joi_n[0], joi_n[2]/joi_n[0], joi_n[3]/r.passi, joi_n[4]/joi_n[3], joi_n[5]/(joi_n[3]-r.passi));
      for (int q = 0; q < 8; q++) joi_n[q] = 0;
      for (int q = 0; q < 5; q++) fprintf(stderr, "  %-10s %.3f ms/passo\n", n[q], 1e3 * joi_t[q] / r.passi), joi_t[q] = 0; }
#endif
    joi_libera_episodio(&e);
  }
  joi_motore_libera(s);
  mj_deleteModel(m);
  return 0;
}
