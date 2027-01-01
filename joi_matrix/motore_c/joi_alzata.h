// Joi 6.9.8 — rialzarsi dopo una caduta. GPL-3.0.
// Un piano di pose, seguito dal maestro con i contatti che ci sono (mani, ginocchia, piedi, busto): il corpo si adagia, si gira a pancia in giù, va sui gomiti e sulle ginocchia,
// raddrizza il busto, porta un piede avanti e spinge su con quella gamba; da lì riprende il PMC. Se una mossa non riesce si ricomincia da com'è.
#ifndef JOI_ALZATA_H
#define JOI_ALZATA_H
#include "joi_motore.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct JoiAlzata JoiAlzata;
enum { JA_GIU, JA_GIRA, JA_PRONA, JA_GOMITI, JA_BAMBINA, JA_RACCOLTA, JA_ALTE, JA_DRITTA, JA_PIEDE, JA_MEZZA, JA_SU, JA_FATTO, JA_NFASI };
JoiAlzata* ja_crea(const mjModel* m, const JoiParametri* p, JoiMotore* s);
void ja_libera(JoiAlzata* x);
void ja_inizia(JoiAlzata* x);                  // dal corpo com'è adesso; da qui guida lei
int  ja_fase(const JoiAlzata* x);              // JA_FATTO: in piedi, può riprendere il PMC
void ja_stato(const JoiAlzata* x, double* u);  // 12 numeri: fase, tempo nella fase, tentativi, inclinazione, giro, altezza del bacino, errore di posa, …
const double* ja_posa(const JoiAlzata* x);     // posa voluta adesso
void ja_prova(JoiAlzata* x, const char* posa, int fase);   // solo per le prove
double ja_scarto_appoggi(const JoiAlzata* x);      // di quanto piedi e ginocchia sono lontani da dove li vuole il piano (m)
void ja_dove(const JoiAlzata* x, double* u);              // solo per le prove: talloni, ginocchia e mani, veri e voluti
void ja_piede_davanti(const JoiAlzata* x, double* u);     // dove è atterrato il piede davanti, dal ginocchio d'appoggio (m: di lato, avanti col segno meno)
double ja_linea(const JoiAlzata* x, const double* v);      // in mezza ginocchia: quanto il punto di cattura (baricentro + v/ω) sta di fianco alla riga fra piede davanti e punta dietro, più verso il ginocchio a terra (m)
double ja_prona_scarto(const JoiAlzata* x);      // 0: pancia a terra, gambe distese, gomiti fuori e piegati, pronta a spingere
double ja_gomiti(const JoiAlzata* x);     // di quanto il gomito più lontano dal piano si è piegato (rad): se il braccio che regge cede, il busto cade
double ja_durata(const JoiAlzata* x);      // quanto dura la fase in corso
// le manopole (per il pensiero, joi_pensa.h), gli spostamenti dal vivo (8 numeri: dove andare) e le copie della strada in corso
int ja_npar(void); const char* ja_nome(int i); void ja_scosta(int i, char tipo, double d); void ja_applica(const JoiAlzata* x); int ja_valore(const char* nome, double v); void ja_correggi(const double* c320);
double* ja_viva(JoiAlzata* x);
void* ja_copia(const JoiAlzata* x); void ja_rimetti(JoiAlzata* x, const void* c); void ja_butta(void* c); void* ja_copia_di(const void* c);
void ja_riprendi(JoiAlzata* x, int fase, double verso);      // solo per le prove: riparte dall'inizio di una fase con il corpo com'è
#ifdef __cplusplus
}
#endif
#endif
