// Joi MATRIX — il sistema motorio di Joi dentro la pagina HTML (WebAssembly, in un Web Worker).
//
// Funzioni chiamate dal JavaScript del worker. I file (corpo compilato, parametri del maestro,
// episodi) li scrive il JavaScript nel file system in memoria di Emscripten, sotto /dati.
// Il ciclo è lo stesso del test cieco (joi_avvia / joi_passo di joi_motore.c): 10 ms di comando
// del maestro CMC, cinque passi di fisica da 2 ms con i riflessi spinali.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <emscripten/emscripten.h>
#include "joi_motore.h"
#include "joi_energia.h"

static mjModel* M = NULL;
static JoiParametri P;
static JoiMotore* S = NULL;
static JoiEpisodio E;
static int ha_episodio = 0;
static double esito[12];
// Joi 6.9.5: energia e fatica dei muscoli, e ripetizioni
static JoiEnergia* EN = NULL;
static int fatica = 1;
static double energia[JE_USCITE], fatica_da_mettere[JE_REGIONI];
static int da_mettere = 0;

EMSCRIPTEN_KEEPALIVE int jp_carica(void) {
  char err[1000] = "";
  M = mj_loadModel("/dati/joi_cmc.mjb", NULL);
  if (!M) { fprintf(stderr, "corpo non caricato\n"); return -1; }
  if (!joi_carica_parametri("/dati/parametri.bin", &P)) { fprintf(stderr, "parametri non validi\n"); return -2; }
  if (P.nq != M->nq || P.nv != M->nv || P.nu != M->nu) { fprintf(stderr, "parametri di un altro corpo\n"); return -3; }
  S = joi_motore_crea(M, &P);
  (void)err;
  return M->nbody;
}

static int avvia_corpo(void) {
  if (!joi_avvia(S, &E)) return 0;
  if (!EN) {                       // le regioni si leggono dai bracci di leva della posa di partenza
    EN = je_crea(M, &P, joi_dati(S));
    if (da_mettere) je_metti_fatica(EN, fatica_da_mettere);
    joi_tetto(S, fatica ? je_tetto(EN) : NULL);
  }
  je_azzera_conti(EN);
  return 1;
}

EMSCRIPTEN_KEEPALIVE int jp_avvia(int i) {
  char f[64];
  if (ha_episodio) { joi_libera_episodio(&E); ha_episodio = 0; }
  snprintf(f, sizeof f, "/dati/episodio_%02d.bin", i);
  if (!joi_carica_episodio(f, M->nq, M->nv, &E)) return 0;
  ha_episodio = 1;
  return avvia_corpo();
}

// Joi 6.9.5: n ripetizioni della parte periodica del movimento (da `da` secondi, lunga `periodo`), senza azzerare il corpo
EMSCRIPTEN_KEEPALIVE int jp_avvia_giri(int i, double da, double periodo, double durata) {
  char f[64];
  if (ha_episodio) { joi_libera_episodio(&E); ha_episodio = 0; }
  snprintf(f, sizeof f, "/dati/episodio_%02d.bin", i);
  if (!joi_carica_episodio(f, M->nq, M->nv, &E)) return 0;
  ha_episodio = 1;
  E.giro_da = da; E.giro_periodo = periodo; E.durata = durata;
  return avvia_corpo();
}
EMSCRIPTEN_KEEPALIVE void jp_smetti(double t) { if (ha_episodio) E.durata = t; }   // finisci a t (secondi del movimento)

// potenza metabolica, lavoro, fatica dall'ultima lettura (vedi joi_energia.h); la lettura azzera i conti, non la fatica
EMSCRIPTEN_KEEPALIVE double* jp_energia(void) {
  if (!EN) return NULL;
  je_leggi(EN, energia); je_azzera_conti(EN);
  return energia;
}
EMSCRIPTEN_KEEPALIVE void jp_fatica(int accesa) { fatica = accesa; if (EN) joi_tetto(S, fatica ? je_tetto(EN) : NULL); }
EMSCRIPTEN_KEEPALIVE void jp_fisiologia(double affatica, double recupera) { if (EN) je_fisiologia(EN, affatica, recupera); }
EMSCRIPTEN_KEEPALIVE void jp_recupera(double secondi, double recupera) { if (EN) je_recupera(EN, secondi, recupera); }
EMSCRIPTEN_KEEPALIVE double* jp_posto_fatica(void) { return fatica_da_mettere; }
EMSCRIPTEN_KEEPALIVE void jp_metti_fatica(void) { if (EN) je_metti_fatica(EN, fatica_da_mettere); else da_mettere = 1; }

// una spinta sul torace da adesso, come quelle del test cieco (forza orizzontale per dur secondi)
EMSCRIPTEN_KEEPALIVE void jp_spinta(double fx, double fy, double dur) {
  if (!ha_episodio) return;
  E.spinta = 1; E.t0 = joi_dati(S)->time; E.dur = dur;
  E.f[0] = fx; E.f[1] = fy; E.f[2] = 0;
}

EMSCRIPTEN_KEEPALIVE int jp_passo(void) {
  if (!ha_episodio) return 0;
  int vivo = joi_passo(S);
  if (EN) je_osserva(EN, joi_dati(S), 0.01);
  return vivo;
}

EMSCRIPTEN_KEEPALIVE double jp_tempo(void) { return joi_dati(S)->time; }
EMSCRIPTEN_KEEPALIVE double jp_durata(void) { return ha_episodio && E.durata > 0 ? E.durata : P.durata; }
EMSCRIPTEN_KEEPALIVE int jp_nbody(void) { return M->nbody; }
EMSCRIPTEN_KEEPALIVE int jp_nmus(void) { return P.nmus; }
EMSCRIPTEN_KEEPALIVE double* jp_xpos(void) { return joi_dati(S)->xpos; }
EMSCRIPTEN_KEEPALIVE double* jp_xquat(void) { return joi_dati(S)->xquat; }
EMSCRIPTEN_KEEPALIVE double* jp_act(void) { return joi_dati(S)->act; }
EMSCRIPTEN_KEEPALIVE int* jp_muscoli(void) { return P.mus; }
EMSCRIPTEN_KEEPALIVE int jp_actadr(int a) { return M->actuator_actadr[a]; }

// descrizione del modello caricato (per mostrare nella pagina che è il corpo completo)
static double info[12];
EMSCRIPTEN_KEEPALIVE double* jp_info(void) {
  info[0] = M->nbody; info[1] = M->njnt; info[2] = M->nu; info[3] = P.nmus; info[4] = M->nmesh;
  info[5] = M->nmeshvert; info[6] = M->nskin; info[7] = M->nskinvert; info[8] = M->ntex;
  info[9] = M->ntexdata; info[10] = M->ntendon; info[11] = M->opt.timestep;
  return info;
}

EMSCRIPTEN_KEEPALIVE double* jp_esito(void) {
  JoiEsito r = joi_esito(S);
  esito[0] = r.caduta; esito[1] = r.durata; esito[2] = r.errore_rms_gradi;
  esito[3] = r.ms_maestro; esito[4] = r.ms_riflessi; esito[5] = r.ms_fisica; esito[6] = r.ms_totale;
  esito[7] = r.tempo_reale; esito[8] = r.iterazioni_medie; esito[9] = r.scarto_max; esito[10] = r.passi;
  esito[11] = 0;
  return esito;
}
