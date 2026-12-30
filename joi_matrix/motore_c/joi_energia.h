// Joi 6.9.5 — quanto costano i muscoli del corpo fisico, e quanto si stancano. GPL-3.0.
//
// Legge lo stato del corpo MuJoCo ogni 10 ms e NON lo modifica: potenza metabolica muscolo per
// muscolo (Bhargava et al. 2004, con le costanti di OpenSim; per confronto anche Umberger 2010) e
// fatica a tre compartimenti (Xia e Frey-Law 2008; Frey-Law et al. 2012; recupero a riposo di
// Looft et al. 2018). L'unico effetto sul movimento passa per il «tetto» dell'attivazione: un
// muscolo stanco non puo' piu' attivarsi oltre 1 - MF. Con la fatica spenta il tetto non c'e'.
#ifndef JOI_ENERGIA_H
#define JOI_ENERGIA_H
#include "joi_motore.h"
#ifdef __cplusplus
extern "C" {
#endif
enum { JE_REGIONI = 7, JE_USCITE = 32 };   // caviglia, ginocchio, anca, tronco, spalla, gomito, mano
typedef struct JoiEnergia JoiEnergia;
JoiEnergia* je_crea(const mjModel* m, const JoiParametri* p, const mjData* posa);
void je_libera(JoiEnergia* e);
void je_osserva(JoiEnergia* e, const mjData* d, double dt);        // un passo di controllo (10 ms)
void je_recupera(JoiEnergia* e, double secondi, double recupero);  // riposo, senza movimento
void je_fisiologia(JoiEnergia* e, double affatica, double recupera);  // fattori dal corpo fisiologico
const double* je_tetto(const JoiEnergia* e);                       // 1 - MF, un valore per muscolo
void je_azzera_conti(JoiEnergia* e);
// 0 secondi, 1 W metabolici sopra il riposo (Bhargava), 2 W (Umberger), 3 W di lavoro positivo,
// 4 W di lavoro negativo, 5 massa muscolare, 6 attivazione media pesata, 7 ritmo delle contrazioni (al secondo),
// 8..14 fatica per regione (0..1), 15..21 W per regione, 22 fatica massima, 23 altezza del bacino,
// 24..30 il muscolo piu' stanco di ogni regione
void je_leggi(const JoiEnergia* e, double* uscita);
void je_metti_fatica(JoiEnergia* e, const double* regioni);
int je_regione(const JoiEnergia* e, int j);
#ifdef __cplusplus
}
#endif
#endif
