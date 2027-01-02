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
#include "joi_pmc.h"
#include "joi_terreno.h"
#include "joi_previsione.h"
#include "joi_alzata.h"
#include "joi_pensa.h"
#include "joi_strada.h"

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
// Joi 6.9.7: il PMC (piano) con la sua rete neurale (previsione), e il corpo che vive da solo invece di seguire un episodio
static JoiPmc* PM = NULL;
static JoiPrevisione* PV = NULL;
static int libero = 0, rialzo = 0;      // rialzo: 0 in piedi, 1 a terra, 2 pensa, 3 si rialza (Joi 6.9.8, più sotto)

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

// la vita continua (joi_energia.h): quanto lavorano i muscoli a stare dritta e ferma, misurato una volta su un secondo intero
static double* FERMA = NULL; static int ferma_n = 0; enum { FERMA_DA = 60, FERMA_A = 160 }; static const double FERMA_QUOTA = 10. / 62;      // watt per stare in piedi: una persona circa 10, lei 62
static int avvia_corpo(void) {
  if (EN) je_continua(EN, NULL, 0);
  if (libero) { joi_guida(S, NULL, NULL); libero = 0; }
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

// ---------------------------------------------------------------- Joi 6.9.7: il corpo libero, guidato dal PMC
static struct { int attivo, tipo, passi_ms; double t0, tau, err, dcm; long k; JoiMovimento m; double qui[JM_N], fat[JE_REGIONI], prev[JQ_N], vero[JQ_N], errore; } MV;
static struct { int attivo, fatti, n, quali, vai; double b[JE_REGIONI], vigore, prudenza, best, x, y, L, g; JoiMovimento m; double u[JQ_N]; } PE;
static double PASSO_LUNGO = .2, PASSO_GIRA = .16;      // il passo scelto dalla rete per la strada di adesso (jv_rischio)
static double Q0[2], POSA[JM_N], vita[72], punto_[32], EN0[JE_USCITE], conti[JE_USCITE];

EMSCRIPTEN_KEEPALIVE double* jv_posto(void) { return punto_; }                 // 32 numeri di passaggio dal JavaScript
EMSCRIPTEN_KEEPALIVE void jv_rimetti(void) { if (PV) jq_rimetti(PV, punto_); }      // ciò che aveva imparato del proprio corpo, salvato l'altra volta
EMSCRIPTEN_KEEPALIVE int jv_pesi(const void* w, int byte, unsigned seme) { if (PV) jq_libera(PV); PV = jq_crea(w, byte, seme); return PV != NULL; }

// in piedi, fermo, nel punto (x, y) rivolto verso `giro` (rad); da qui guida il PMC
enum { TRATTO = 6, PUNTI = 64 }; static JoiStrada* SP = NULL; static struct { int stato, passi, fermo, tratti, n, basta; unsigned seme; double provati, prove, cambiati; } ST; static double strada_[2 * PUNTI]; static double TETTO_T[1024];      // stato: 0 niente, 1 pensa, 2 cammina
// Su un pendio ripido di traverso non si sta: la caviglia di lato si piega poco (prove: fino a 15 gradi).  La direzione più vicina a `giro` in cui il pendio di lato è al massimo LATO_MAX
static double LATO_MAX = 11 * M_PI / 180;
EMSCRIPTEN_KEEPALIVE double jv_verso(double x, double y, double giro) {
  if (!jt_attivo) return giro; double g[2]; jt_media(x, y, .3, g); double p = hypot(g[0], g[1]), t = tan(LATO_MAX); if (p <= t) return giro;
  double su = atan2(g[0], -g[1]), d = giro - su; d = atan2(sin(d), cos(d)); double valle = fabs(d) > M_PI / 2, k = asin(t / p); if (valle) d -= copysign(M_PI, d);      // d: quanto è girata rispetto a monte, o a valle se è più vicina
  double e = mju_clip(d, -k, k); return giro + e - d; }
EMSCRIPTEN_KEEPALIVE int jv_avvia(double x, double y, double giro) {
  static double* q0 = NULL; if (!PM) { PM = jp_crea(M, &P, S); if (!PM) return 0; q0 = (double*)calloc(M->nq, 8); mju_copy(q0, jp_posa_voluta(PM), M->nq); Q0[0] = q0[0]; Q0[1] = q0[1]; }
  if (ha_episodio) { joi_libera_episodio(&E); ha_episodio = 0; }
  giro = jv_verso(x, y, giro);
  memset(&E, 0, sizeof E); E.n = 2; E.dt = 1; E.nq = M->nq; E.nv = M->nv; E.Q = (double*)calloc(2 * M->nq, 8); E.QD = (double*)calloc(2 * M->nv, 8); E.QDD = (double*)calloc(2 * M->nv, 8); if (!E.Q || !E.QD || !E.QDD) return 0;
  double* q = E.Q; mju_copy(q, q0, M->nq); if (giro != 0) { double a[4] = {cos(giro / 2), 0, 0, sin(giro / 2)}, b[4], v[3] = {q0[0], q0[1], q0[2]}; mju_mulQuat(b, a, q0 + 3); mju_copy(q + 3, b, 4); mju_rotVecQuat(q, v, a); } q[0] += x; q[1] += y; joi_guida(S, NULL, NULL); if (jt_attivo) { double v[2]; jp_posto(PM, q, v); q[0] += v[0]; q[1] += v[1]; jp_in_piedi(PM, q); } mju_copy(E.Q + M->nq, q, M->nq); E.durata = 1e9; ha_episodio = 1; libero = 0;
  joi_guida(S, NULL, NULL); if (!avvia_corpo()) return 0; jp_parti(PM, q); libero = 1; rialzo = 0; if (ferma_n >= FERMA_A) je_continua(EN, FERMA, FERMA_QUOTA); else ferma_n = 0; ST.stato = 0; memset(&MV, 0, sizeof MV); memset(&PE, 0, sizeof PE); memset(POSA, 0, sizeof POSA); return 1;
}
// ---------------------------------------------------------------- Joi 6.9.8: il suolo.  Dopo averlo cambiato si richiama jv_avvia, che la mette in piedi alla quota giusta
// tipo 0: pavimento piatto (come nella 6.9.7); 1: piano inclinato di `pendenza` rad che sale verso `verso` (rad, 0 = +x).  materiale: vedi joi_terreno.h
EMSCRIPTEN_KEEPALIVE void jv_terreno(int tipo, double pendenza, double verso, int materiale) { if (tipo == 1) jt_inclinato(pendenza, verso, materiale); else jt_piano(); }
// griglia di quote (float, m) e, se non è NULL, di materiali (un byte per punto): è così che un gioco le dà il suo terreno
EMSCRIPTEN_KEEPALIVE int jv_griglia(int nx, int ny, double x0, double y0, double cella, const float* quote, const unsigned char* materiale) { return jt_griglia(nx, ny, x0, y0, cella, quote, materiale); }
EMSCRIPTEN_KEEPALIVE void jv_tutto(int materiale) { jt_tutto(materiale); }
EMSCRIPTEN_KEEPALIVE double jv_quota(double x, double y) { return jt_attivo ? jt_quota(x, y, NULL) : 0; }
EMSCRIPTEN_KEEPALIVE void jv_materiale(int materiale, double attrito, double cede) { jt_attrito_di(materiale, attrito, cede); }
static int dritta(void);
static void quieta(const mjData* d) {
  if (MV.attivo || !dritta()) { ferma_n = 0; return; } int n = P.nmus; if (!FERMA) FERMA = (double*)calloc(n, 8); if (!ferma_n) memset(FERMA, 0, n * 8);
  if (++ferma_n > FERMA_DA) for (int j = 0; j < n; j++) FERMA[j] += d->act[M->actuator_actadr[P.mus[j]]] / (FERMA_A - FERMA_DA);
  if (ferma_n == FERMA_A && EN) je_continua(EN, FERMA, FERMA_QUOTA);
}
static int dritta(void) { for (int i = 0; i < JM_N; i++) if (fabs(POSA[i]) > .02) return 0; return 1; }
static void comincia(const JoiMovimento* m, const double* u) {      // un movimento parte: si annota che cosa si prevede
  double e[JE_USCITE]; je_leggi(EN, e); memset(&MV, 0, sizeof MV); MV.attivo = 1; MV.tipo = m->tipo; MV.m = *m; MV.t0 = joi_dati(S)->time; mju_copy(MV.qui, POSA, JM_N); mju_copy(MV.fat, e + 8, JE_REGIONI); mju_copy(EN0, conti, JE_USCITE); if (u) mju_copy(MV.prev, u, JQ_N); else if (PV) jq_prevedi(PV, MV.qui, m, MV.fat, MV.prev, NULL);
  if (m->tipo == 0) { mju_copy(POSA, m->meta, JM_N); jp_posa(PM, POSA, m->T); }
}
EMSCRIPTEN_KEEPALIVE void jv_posa(double T) { if (!libero) return; JoiMovimento m; memset(&m, 0, sizeof m); mju_copy(m.meta, punto_, JM_N); m.T = T; comincia(&m, NULL); }
EMSCRIPTEN_KEEPALIVE void jv_cammina(int n, double L, double g) { if (!libero) return; if (L <= 0) L = PASSO_LUNGO; JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = 1; m.passi = n; m.lungo = L; m.gira = g; m.td = jp_par(PM)[JP_TD]; m.tp = jp_par(PM)[JP_TP]; comincia(&m, NULL); jp_cammina(PM, n, L, g); }
EMSCRIPTEN_KEEPALIVE int jv_vai(double x, double y, double L, double g) { if (!libero) return 0; if (L <= 0) { L = PASSO_LUNGO; g = PASSO_GIRA; }      // L = 0: col passo scelto
  int n = jp_vai(PM, x, y, L, g); if (n) { JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = 1; m.passi = n; m.lungo = L; m.td = jp_par(PM)[JP_TD]; m.tp = jp_par(PM)[JP_TP]; comincia(&m, NULL); } return n; }
EMSCRIPTEN_KEEPALIVE int jv_prosegui(double x, double y) { return libero ? jp_vai(PM, x, y, PASSO_LUNGO, PASSO_GIRA) : 0; }      // il prossimo punto della strada, senza fermarsi
// ---- Joi 6.9.8: sul terreno la strada si pensa a tratti (joi_strada.h).  Da ferma prova a mente i prossimi passi; quando ha trovato come farli li fa, si ferma e guarda il tratto dopo ----
EMSCRIPTEN_KEEPALIVE double* jv_strada_punti(void) { return strada_; }
static int tratto(int passi) { ST.passi = passi; ST.fermo = 0; if (EN && fatica) { memcpy(TETTO_T, je_tetto(EN), sizeof(double) * P.nmus); joi_tetto(S, TETTO_T); }      // la stanchezza di adesso vale per tutto il tratto: nella mente e nel corpo dev'essere la stessa
  if (!js_inizia(SP, ST.n, strada_, PASSO_LUNGO, PASSO_GIRA, passi, ++ST.seme, 240. * passi / TRATTO)) { ST.stato = 0; return 0; } ST.stato = 1; return 1; }
// n punti in jv_strada_punti (x, y): torna 1 se c'è da camminare.  Poi, finché jv_passo torna 6, chiamare jv_strada_giro
EMSCRIPTEN_KEEPALIVE int jv_strada(int n, unsigned seme) {
  if (!libero || rialzo || n < 1 || n > PUNTI) return 0; if (!SP) SP = js_crea(PM); memset(&ST, 0, sizeof ST); ST.seme = seme * 1000; ST.n = n; 
  JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = 1; m.passi = TRATTO; m.lungo = PASSO_LUNGO; m.td = jp_par(PM)[JP_TD]; m.tp = jp_par(PM)[JP_TP]; comincia(&m, NULL); if (!tratto(TRATTO)) { MV.attivo = 0; return 0; } return 1; }
// pensa per `passi` passi di 10 ms: 0 ancora, 1 ha trovato e parte, -1 da qui non passa (resta ferma dov'è)
EMSCRIPTEN_KEEPALIVE int jv_strada_giro(int passi) {
  if (ST.stato != 1) return ST.stato ? 1 : -1; int r = js_giro(SP, passi); if (!r) return 0; double u[6]; js_conti(SP, u); ST.provati += u[0]; ST.prove += u[1];
  if (r > 0) { ST.cambiati += u[3]; ST.stato = 2; ST.tratti++; return 1; }
  if (ST.passi > 1) { int p = ST.passi / 2; return tratto(p) ? 0 : -1; }      // un tratto più corto
  ST.stato = 0; MV.attivo = 0; joi_tetto(S, EN && fatica ? je_tetto(EN) : NULL); return -1; }
// 0 stato, 1 secondi provati, 2 prove, 3 tratti fatti, 4 passi cambiati, 5 secondi provati in questo tratto, 6 prove in questo tratto
EMSCRIPTEN_KEEPALIVE double* jv_strada_conti(void) { static double o[8]; double u[6] = {0}; if (SP) js_conti(SP, u); o[0] = ST.stato; o[1] = ST.provati; o[2] = ST.prove; o[3] = ST.tratti; o[4] = ST.cambiati; o[5] = u[0]; o[6] = u[1]; return o; }
EMSCRIPTEN_KEEPALIVE void jv_strada_annulla(void) { if (ST.stato != 1) return; js_annulla(SP); ST.stato = 0; MV.attivo = 0; joi_tetto(S, EN && fatica ? je_tetto(EN) : NULL); }
EMSCRIPTEN_KEEPALIVE void jv_basta(void) { ST.basta = 1; if (libero) jp_basta(PM); }
// la mano l (0 destra, 1 sinistra) verso il punto in posto[0..2]: ritorna la distanza che resterebbe; se sta entro `max` il braccio parte
EMSCRIPTEN_KEEPALIVE double jv_raggiungi(int l, double T, double max) { if (!libero) return -1; double h[5]; double d = jp_raggiungi(PM, l, punto_, h); if (h[4] <= max) { JoiMovimento m; memset(&m, 0, sizeof m); mju_copy(m.meta, POSA, JM_N); for (int i = 0; i < 4; i++) m.meta[(l ? JM_SX_PIANO : JM_DX_PIANO) + i] = h[i]; m.T = T; comincia(&m, NULL); } (void)d; return h[4]; }

// si immagina `quanti` movimenti in più, poco per volta (il conto non deve rallentare il corpo); quando sono n parte il migliore
EMSCRIPTEN_KEEPALIVE void jv_decidi(double vigore, double prudenza, int quali, int n) { if (!libero || !PV || MV.attivo) return; memset(&PE, 0, sizeof PE); PE.attivo = 1; PE.n = n; PE.quali = quali; mju_copy(PE.b, punto_, JE_REGIONI); PE.vigore = vigore; PE.prudenza = prudenza; PE.best = -1e9; }
// Quanto rischia di cadere andando fin là con la stanchezza che ha adesso, e con quale passo conviene. La strada si divide come farà il piano: prima si gira camminando
// a passi di 12 cm, poi si va dritti; a pezzi di al massimo nove passi (quelli che la rete conosce), ognuno più stanco del precedente.
static double rischio_passo(double strada, double giro, double L, double g, const double* fat, int* passi) {
  double f[JE_REGIONI], u[JQ_N], qui[JM_N] = {0}, vivo = 1; mju_copy(f, fat, JE_REGIONI); int n[2]; n[0] = (int)ceil(fmax(0, giro - .35) / g); n[1] = (int)ceil(fmax(0, strada - n[0] * fmin(.12, L)) / L) + 1; *passi = n[0] + n[1];
  for (int k = 0; k < 2; k++) for (int r = n[k]; r > 0; r -= 9) { JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = 1; m.passi = r < 9 ? r : 9; if (m.passi < 2) m.passi = 2; m.lungo = k ? L : fmin(.12, L); m.gira = k ? 0 : g; m.td = jp_par(PM)[JP_TD]; m.tp = jp_par(PM)[JP_TP];
    double prima = 0; for (int i = 0; i < JE_REGIONI; i++) prima = fmax(prima, f[i]); jq_prevedi(PV, qui, &m, f, u, NULL); vivo *= 1 - u[JQ_CADUTA]; double d = fmax(0, u[JQ_FATICA] - prima); for (int i = 0; i < JE_REGIONI; i++) f[i] = fmin(.9, f[i] + d); }
  return 1 - vivo;
}
EMSCRIPTEN_KEEPALIVE double jv_rischio(double strada, double giro) {
  PASSO_LUNGO = .2; PASSO_GIRA = .16; if (!libero || !PV || !EN) return 0; static const double LL[4] = {.14, .17, .20, .23}, GG[3] = {.10, .13, .16}; double e[JE_USCITE], best = 1e9, ri = 0; je_leggi(EN, e); giro = fabs(giro);
  for (int a = 0; a < 4; a++) for (int b = 0; b < 3; b++) { int n; double r = rischio_passo(strada, giro, LL[a], GG[b], e + 8, &n), c = r + .003 * n; if (c < best) { best = c; ri = r; PASSO_LUNGO = LL[a]; PASSO_GIRA = GG[b]; } }
  return ri;
}
// un posto dove andare, visto dagli occhi: gareggia con i movimenti sul posto. interesse: quanto lo sguardo e la curiosità lo vogliono (nelle unità del valore)
EMSCRIPTEN_KEEPALIVE double jv_meta(double x, double y, double strada, double giro, double L, double g, double interesse) {
  if (!libero || !PV || !PE.attivo || !dritta()) return -1e9;
  double e[JE_USCITE], u[JQ_N]; je_leggi(EN, e); JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = 1; m.passi = (int)fmin(9, ceil(strada / L) + ceil(fabs(giro) / g) + 1); m.lungo = L * .8; m.gira = giro / fmax(m.passi, 1); m.td = jp_par(PM)[JP_TD]; m.tp = jp_par(PM)[JP_TP];
  jq_prevedi(PV, POSA, &m, e + 8, u, NULL); u[JQ_CADUTA] = jv_rischio(strada, giro); double w = jq_valore(u, PE.b, PE.vigore, PE.prudenza, NULL) + interesse; if (w > PE.best) { PE.best = w; PE.m = m; PE.vai = 1; PE.L = PASSO_LUNGO; PE.g = PASSO_GIRA; PE.x = x; PE.y = y; mju_copy(PE.u, u, JQ_N); } return w;
}
// ---------------------------------------------------------------- Joi 6.9.8: caduta, pensiero, rialzo
// 0 in piedi; 1 a terra, il corpo si sta fermando; 2 ferma a terra, pensa (il corpo che si vede non si muove); 3 esegue ciò che ha pensato
static JoiAlzata* AL = NULL; static JoiPensa* RI = NULL; static long rialzo_n = 0; static double *RQ = NULL, *RV, *RA, *RP = NULL, *RT = NULL, conti_r[16];
static double quanto_si_muove(const mjData* d) { double v = 0; for (int i = 0; i < M->nv; i++) v += d->qvel[i] * d->qvel[i]; return sqrt(v / M->nv); }
// dopo una caduta: il corpo si lascia andare finché non è fermo
EMSCRIPTEN_KEEPALIVE int jv_a_terra(void) {
  if (!PM) return 0; if (!AL) { AL = ja_crea(M, &P, S); RI = jr_crea(M, S, AL, PM); RQ = (double*)calloc(M->nq, 8); RV = (double*)calloc(M->nv, 8); RA = (double*)calloc(M->na, 8); RT = (double*)calloc(P.nmus, 8); if (!AL || !RI) return 0; }
  memset(&MV, 0, sizeof MV); memset(&PE, 0, sizeof PE); E.spinta = 0; libero = 1; if (EN) je_continua(EN, NULL, 0); ja_inizia(AL); rialzo = 1; rialzo_n = 0; return 1; }
EMSCRIPTEN_KEEPALIVE int jv_rialzo(void) { return rialzo; }
// comincia a pensare come rialzarsi da come sta adesso.  secondi: quanto al massimo può provare nella mente
EMSCRIPTEN_KEEPALIVE void jv_pensa(unsigned seme, double secondi) {
  mjData* d = joi_dati(S); mju_copy(RQ, d->qpos, M->nq); mju_copy(RV, d->qvel, M->nv); mju_copy(RA, d->act, M->na);
  if (EN && fatica) { memcpy(RT, je_tetto(EN), sizeof(double) * P.nmus); joi_tetto(S, RT); }      // la stanchezza di adesso vale per tutto il rialzo: nella mente e nel corpo dev'essere la stessa
  jr_inizia(RI, RQ, RV, RA, -1, 0, seme, secondi); rialzo = 2; }
// n passi di pensiero (10 ms l'uno, nella mente).  0 pensa ancora, 1 ha trovato (si può eseguire), -1 non ha trovato
EMSCRIPTEN_KEEPALIVE int jv_pensa_giro(int n) { return rialzo == 2 ? jr_giro(RI, n) : 0; }
EMSCRIPTEN_KEEPALIVE double* jv_pensa_conti(void) { if (RI) jr_conti(RI, conti_r); return conti_r; }
// Gli aiutanti del pensiero: la stessa fisica in altri Web Worker, che cercano partendo dallo stesso corpo a terra ma con idee diverse. Chi trova manda il piano, e il corpo lo esegue
// stato del corpo che pensa, in un solo blocco: quanti numeri, posizione, velocità, attivazioni, tetto dei muscoli
static double* BL = NULL; static int blocco_n(void) { return 2 + M->nq + M->nv + M->na + P.nmus; }
EMSCRIPTEN_KEEPALIVE double* jv_blocco(void) { if (!BL) BL = (double*)calloc(blocco_n(), 8); double* b = BL; b[0] = blocco_n(); if (!RQ) return b; b[1] = EN && fatica; b += 2; mju_copy(b, RQ, M->nq); b += M->nq; mju_copy(b, RV, M->nv); b += M->nv; mju_copy(b, RA, M->na); b += M->na; mju_copy(b, RT, P.nmus); return BL; }
EMSCRIPTEN_KEEPALIVE int jv_pensa_blocco(unsigned seme, double secondi) {      // nell'aiutante: il blocco è già in jv_blocco()
  if (!BL || BL[0] != blocco_n() || !jv_a_terra()) return 0; const double* b = BL + 2; mju_copy(RQ, b, M->nq); b += M->nq; mju_copy(RV, b, M->nv); b += M->nv; mju_copy(RA, b, M->na); b += M->na; mju_copy(RT, b, P.nmus);
  joi_tetto(S, BL[1] ? RT : NULL); jr_inizia(RI, RQ, RV, RA, -1, 0, seme, secondi); rialzo = 2; return 1; }
static int RPn = 0;
EMSCRIPTEN_KEEPALIVE double* jv_piano(int n) { if (n <= 0) { RPn = jr_piano(RI, NULL, 0); RP = (double*)realloc(RP, RPn * 8); jr_piano(RI, RP, RPn); } else { RPn = n; RP = (double*)realloc(RP, RPn * 8); } return RP; }      // 0: il piano trovato qui; n: il posto per un piano di n numeri che arriva da un aiutante
EMSCRIPTEN_KEEPALIVE int jv_piano_n(void) { return RPn; }
EMSCRIPTEN_KEEPALIVE int jv_esegui_piano(void) { if (rialzo != 2 || RPn < 4) return 0; if (!jr_esegui(RI, RQ, RV, RA, RP, RPn)) return 0; rialzo = 3; return 1; }
EMSCRIPTEN_KEEPALIVE int jv_esegui(void) { if (rialzo != 2) return 0; int n = jr_piano(RI, NULL, 0); RP = (double*)realloc(RP, n * 8); jr_piano(RI, RP, n); if (!jr_esegui(RI, RQ, RV, RA, RP, n)) return 0; rialzo = 3; return 1; }
// non ha trovato: il corpo torna com'era prima di pensare, a terra
EMSCRIPTEN_KEEPALIVE void jv_resta(void) { if (rialzo != 2) return; joi_riparti(S, RQ, RV, RA); ja_inizia(AL); joi_tetto(S, EN && fatica ? je_tetto(EN) : NULL); rialzo = 1; rialzo_n = 0; }
static int passo_rialzo(void) {
  mjData* d = joi_dati(S); int r;
  if (rialzo == 1) { r = joi_passo(S); if (EN) je_osserva(EN, d, .01); rialzo_n++; return rialzo_n > 100 && (quanto_si_muove(d) < .25 || rialzo_n > 600) ? 4 : r ? 1 : 0; }      // 4: è ferma, può pensare
  if (rialzo == 2) return 1;
  r = jr_passo(RI); if (EN) je_osserva(EN, d, .01); if (r == 1) return 1;
  rialzo = 0; joi_tetto(S, EN && fatica ? je_tetto(EN) : NULL); if (!r) return 0; memset(POSA, 0, sizeof POSA); ferma_n = 0; return 5;      // 5: di nuovo in piedi, da qui guida il PMC
}
static void pensa(void) {
  double e[JE_USCITE], u[JQ_N]; JoiMovimento m; je_leggi(EN, e); double w = jq_scegli(PV, POSA, e + 8, PE.b, PE.vigore, PE.prudenza, PE.quali, 4, &m, u); if (w > PE.best) { PE.best = w; PE.m = m; PE.vai = 0; mju_copy(PE.u, u, JQ_N); } PE.fatti += 4;
  if (PE.fatti >= PE.n) { PE.attivo = 0; if (PE.best > 0 || !dritta()) {      // stare ferma è sempre possibile, ma non in una posa storta: da lì si torna dritti comunque
      comincia(&PE.m, PE.u); if (PE.vai && jt_attivo) { PASSO_LUNGO = PE.L; PASSO_GIRA = PE.g; } else if (PE.vai) jp_vai(PM, PE.x, PE.y, PASSO_LUNGO = PE.L, PASSO_GIRA = PE.g); else if (PE.m.tipo) jp_cammina(PM, PE.m.passi, PE.m.lungo, PE.m.gira); } }
}
// un passo di 10 ms del corpo libero. 0: è caduta; 1: va; 2: ha appena finito un movimento (vedi jv_esito)
EMSCRIPTEN_KEEPALIVE int jv_passo(void) {
  if (!libero) return 0; if (rialzo) return passo_rialzo(); if (ST.stato == 1) return 6; if (ST.stato == 2) js_passo(SP); if (PE.attivo) pensa(); int vivo = joi_passo(S);      // 6: pensa a dove mettere i piedi (il mondo di Joi aspetta)
  mjData* d = joi_dati(S); if (EN) { je_umana(EN, MV.attivo && MV.m.tipo ? (double)JE_CAMMINO_UMANO / JE_CAMMINO_SUO : 1); je_osserva(EN, d, 0.01); } if (ferma_n < FERMA_A) quieta(d); if (!MV.attivo) return vivo;
  double u[16]; jp_stato(PM, u); MV.dcm = fmax(MV.dcm, u[6]); const double* qr = jp_posa_voluta(PM); double z = 0; for (int i = 0; i < P.ntrk; i++) { int dof = P.trk[i]; if (dof < 6) continue; int a = M->jnt_qposadr[M->dof_jntid[dof]]; double c = d->qpos[a] - qr[a]; z += c * c; } MV.err += z / (P.ntrk - 6); MV.k++;
  double t = d->time - MV.t0; int fine = !vivo;
#ifdef JOI_DIAGNOSI
  { void js_confronta(JoiStrada*, int); static int tr = -1; if (ST.stato == 2) { if (tr != ST.tratti) { tr = ST.tratti; js_confronta(SP, 1); } js_confronta(SP, 0); } }
#endif
  if (ST.stato == 2) { if (!vivo) ST.stato = 0; else { ST.fermo = u[0] == JF_FERMA && u[2] == 0 ? ST.fermo + 1 : 0; if (ST.fermo <= 60) return 1; ST.n = ST.basta ? 0 : js_resta(SP, strada_); if (ST.n && ST.tratti < 200 && tratto(TRATTO)) return 1; ST.stato = 0; fine = 1; } joi_tetto(S, EN && fatica ? je_tetto(EN) : NULL); } if (MV.tipo ? u[0] == JF_FERMA && u[2] == 0 && t > 1 : u[11] <= 0) { if (++MV.tau > 25) fine = 1; } if (t > (jt_attivo ? 600 : 90)) fine = 1; if (!fine) return vivo;
  double e[JE_USCITE]; je_leggi(EN, e); MV.attivo = 0; double* v = MV.vero; v[0] = !vivo; v[1] = t; v[2] = MV.dcm; v[3] = 57.2958 * sqrt(MV.err / (MV.k + 1)); double T0 = EN0[0], T1 = conti[0] + e[0], dT = fmax(T1 - T0, 1e-3); v[4] = (conti[1] + e[1] * e[0] - EN0[1]) / dT; for (int r = 0; r < JE_REGIONI; r++) v[5 + r] = (conti[15 + r] + e[15 + r] * e[0] - EN0[15 + r]) / dT; v[12] = e[22]; MV.errore = PV && !jt_attivo ? jq_impara(PV, MV.qui, &MV.m, MV.fat, v) : 0; return vivo ? 2 : 0;
}
// come jp_energia, ma tiene il conto totale (serve a sapere quanto è costato ogni movimento)
EMSCRIPTEN_KEEPALIVE double* jv_energia(void) { if (!EN) return NULL; je_leggi(EN, energia); conti[0] += energia[0]; conti[1] += energia[1] * energia[0]; for (int r = 0; r < JE_REGIONI; r++) conti[15 + r] += energia[15 + r] * energia[0]; je_azzera_conti(EN); return energia; }
// 0-15 stato del PMC, 16 in movimento, 17 sta pensando, 18 tipo, 19 passi, 20 lunghezza, 21 giro, 22 durata voluta, 23-35 previsto (13), 36-48 successo, 49 errore di previsione, 50 valore della scelta
EMSCRIPTEN_KEEPALIVE double* jv_stato(void) { if (!PM) return vita; jp_stato(PM, vita); vita[16] = MV.attivo; vita[17] = PE.attivo; vita[18] = MV.m.tipo; vita[19] = MV.m.passi; vita[20] = MV.m.lungo; vita[21] = MV.m.gira; vita[22] = MV.m.T; mju_copy(vita + 23, MV.prev, JQ_N); mju_copy(vita + 36, MV.vero, JQ_N); vita[49] = MV.errore; vita[50] = PE.best; vita[51] = PE.vai; vita[52] = PE.x; vita[53] = PE.y; vita[54] = joi_dati(S)->time; const double* q = joi_dati(S)->qpos; double g = vita[5]; vita[55] = q[0] - (cos(g) * Q0[0] - sin(g) * Q0[1]); vita[56] = q[1] - (sin(g) * Q0[0] + cos(g) * Q0[1]); mju_copy(vita + 57, q, 7); vita[64] = dritta() && !(MV.attivo && !MV.tipo); return vita; }
EMSCRIPTEN_KEEPALIVE double* jv_posa_adesso(void) { return POSA; }
EMSCRIPTEN_KEEPALIVE double* jv_correzione(void) { return PV ? jq_correzione(PV, NULL) : NULL; }      // 28 numeri: ciò che ha imparato del proprio corpo
