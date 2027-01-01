// Joi MATRIX — il sistema motorio di Joi in C (nativo e WebAssembly).
//
// Midollo spinale (riflessi da stiramento, 500 Hz, 20 ms di ritardo) + maestro CMC veloce
// (100 Hz, risolutore duale esatto). È la traduzione di matrix/motore_joi.py e matrix/cmc_veloce.py:
// stesse formule, stesso ordine delle operazioni; i risultati coincidono con il Python a meno
// degli arrotondamenti.
#ifndef JOI_MOTORE_H
#define JOI_MOTORE_H

#include <mujoco/mujoco.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
  int nq, nv, nu, na;
  int nmus, *mus;          // muscoli (indici degli attuatori)
  int nres, *res;          // residui della base libera (quasi nulli)
  int nris, *ris;          // riserve articolari (quasi nulle)
  int ntrk, *trk;          // gradi di libertà inseguiti
  int nx;                  // variabili del problema: muscoli, residui, riserve
  double *W;               // pesi dello sforzo
  double kp, kv, dt, w_trk, w_base, w_scarto;
  double k_l, k_v;         // guadagni dei riflessi
  int n_rit;               // ritardo spinale in passi di fisica
  double *L0;              // lunghezza ottimale delle fibre
  int pelvi, torso;
  double h_caduta;
  int passi_fisica;
  double durata;
} JoiParametri;

typedef struct {
  int n; double dt; int nq, nv;
  double *Q, *QD, *QDD;    // campioni del movimento voluto
  int spinta; double t0, dur, f[3];
  double giro_da, giro_periodo, durata;   // Joi 6.9.5: ripetizioni (la parte periodica del movimento gira) e durata; 0 = come sempre
} JoiEpisodio;

typedef struct JoiMotore JoiMotore;

typedef struct {
  int caduta;
  double durata, errore_rms_gradi;
  double ms_maestro, ms_riflessi, ms_fisica, ms_totale;   // per 10 ms di movimento
  double tempo_reale;
  double iterazioni_medie, scarto_max;
  int passi;
} JoiEsito;

int joi_carica_parametri(const char* file, JoiParametri* p);
int joi_carica_episodio(const char* file, int nq, int nv, JoiEpisodio* e);
void joi_libera_episodio(JoiEpisodio* e);
void joi_riferimento(const JoiEpisodio* e, double t, double* q, double* qd, double* qdd);

JoiMotore* joi_motore_crea(const mjModel* m, const JoiParametri* p);
void joi_motore_libera(JoiMotore* s);

// un episodio completo in anello chiuso (come motore_joi.prova con ogni=1)
JoiEsito joi_prova(JoiMotore* s, const JoiEpisodio* e);

// lo stesso episodio a passi di 10 ms (per la pagina): joi_avvia, poi joi_passo finché restituisce 0
// (fine dell'episodio o caduta), joi_esito per le misure. L'episodio deve restare valido fino alla fine.
int joi_avvia(JoiMotore* s, const JoiEpisodio* e);
int joi_passo(JoiMotore* s);
JoiEsito joi_esito(const JoiMotore* s);
mjData* joi_dati(JoiMotore* s);
void joi_tetto(JoiMotore* s, const double* tetto);   // attivazione massima per muscolo; NULL = nessun limite

// Joi 6.9.7 — gli obiettivi del PMC. Con una guida, ad ogni passo di 10 ms il motore chiede dove andare invece di leggerlo da un episodio:
// chiama g(ctx, t, …) per il momento (qdd e o sono NULL: lo leggono i riflessi) e per la fine del passo.
//   traiettoria: q, qd, qdd di tutto il corpo;
//   forza (Joi 6.9.7): spinta totale del suolo sul corpo (N), suo momento attorno al baricentro (N·m), carico sul piede destro e sinistro (N),
//   centro di pressione di ogni piede (x, y del destro, x, y del sinistro: chiesto come momento nullo attorno a quel punto),
//   ognuno col suo peso (0 = non chiesto);  peso: quanto conta ogni grado di libertà nella traiettoria (NULL = 1 per tutti).
//   quota (Joi 6.9.8): a che altezza sta il centro di pressione di ogni piede (m), se il suolo non è piatto.
//   vuoto (Joi 6.9.8): peso della richiesta che una gamba o un braccio (gamba destra, sinistra, braccio destro, sinistro) non spinga a terra, anche se la sfiora: è in volo;  porta: quanto deve portare invece (N).
typedef struct { double forza[3], momento[3], carico[2], pressione[4], w_forza[3], w_momento[3], w_carico, w_pressione; const double* peso; double quota[2]; double vuoto[4], porta[4]; } JoiObiettivi;
typedef void (*JoiGuida)(void* ctx, double t, double* q, double* qd, double* qdd, JoiObiettivi* o);
void joi_guida(JoiMotore* s, JoiGuida g, void* ctx);     // NULL: torna agli episodi
void joi_a_terra(JoiMotore* s, int si);                  // Joi 6.9.8: 1 = è a terra e il motore continua (per rialzarsi); 0 = una caduta ferma tutto, come sempre
void joi_carico(const JoiMotore* s, double c[2]);         // peso misurato sui due piedi adesso (N)

// Joi 6.9.8 — istantanee: tutto ciò che il motore e il corpo ricordano da un passo all'altro, in `b` (NULL: solo quanto spazio serve, in byte).
// Dopo averla presa il motore riparte da lì come se l'avesse appena rimessa: da una stessa istantanea il futuro è sempre lo stesso, al bit.
size_t joi_istantanea(JoiMotore* s, void* b);
void joi_ripristina(JoiMotore* s, const void* b);
// il corpo in uno stato qualsiasi (posizioni, velocità, attivazioni), senza memoria di prima
void joi_riparti(JoiMotore* s, const double* qpos, const double* qvel, const double* act);

double joi_orologio(void);   // secondi, monotono

#ifdef __cplusplus
}
#endif
#endif
