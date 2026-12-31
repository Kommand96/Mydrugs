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
// Joi 6.9.7, la vita continua. Il modello 3CC-r pubblicato vale per sforzi veri e propri: fa recuperare in fretta solo il muscolo del tutto fermo, e dopo cinque minuti
// in piedi la direbbe esausta. Due correzioni, solo nel corpo libero (ferma = NULL: 3CC-r com'è pubblicato, come negli episodi e nella 6.9.5):
// 1) ferma[j] e' l'attivazione che il controllo spende per tenerla dritta e ferma; di quella conta solo la frazione `quota`, quanto spenderebbe una persona;
// 2) ai carichi bassi il sangue passa e il recupero resta svelto:  r(a) = 1 + (r - 1) min(1, 0,02/a)^1,6.  L'esponente e' tarato su un numero (un'ora al 5% della forza
//    massima ne toglie il 12%: Sjogaard e altri 1986) e ne ritrova un altro non usato (un'ora di sforzi intermittenti si regge fino al 14%: Bjorksten e Jonsson 1977).
// 3) camminando il controllo spende 283 W dove una persona di quel peso, a quella velocita', ne spende circa 125 (Ralston 1958): la fatica conta quella parte (`umana`); i joule restano quelli veri.
void je_continua(JoiEnergia* e, const double* ferma, double quota);
void je_umana(JoiEnergia* e, double umana);      // 1: tutto lo sforzo stanca
enum { JE_CAMMINO_UMANO = 125, JE_CAMMINO_SUO = 283 };
int je_regione(const JoiEnergia* e, int j);
#ifdef __cplusplus
}
#endif
#endif
