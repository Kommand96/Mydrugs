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

double joi_orologio(void);   // secondi, monotono

#ifdef __cplusplus
}
#endif
#endif
