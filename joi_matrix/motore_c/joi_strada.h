// Joi 6.9.8 — pensare un tratto di strada prima di farlo. GPL-3.0.
// Su un terreno difficile si prova a mente un tratto di pochi passi, da ferma: se un passo farebbe cadere si torna a quel passo (o a uno prima), si cambia dove mettere il piede, i tempi o
// l'altezza, e si riprova. Il tratto trovato, eseguito dallo stesso stato, è lo stesso movimento. Come joi_pensa.h: campioni (Howell e altri 2022) e ritorno ai punti buoni (Ecoffet e altri 2021).
#ifndef JOI_STRADA_H
#define JOI_STRADA_H
#include "joi_pmc.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct JoiStrada JoiStrada;
JoiStrada* js_crea(JoiPmc* pm); void js_libera(JoiStrada* r);
int  js_inizia(JoiStrada* r, int n, const double* punti, double lungo, double gira, int passi, unsigned seme, double secondi);      // n punti (x, y) da seguire; passi: quanti al massimo in questo tratto; secondi: quanto può provare. 0: non c'è da muoversi
void js_annulla(JoiStrada* r);      // mentre pensa: il corpo torna com'era, fermo
int  js_giro(JoiStrada* r, int passi);      // pensa per al massimo `passi` passi di 10 ms: 0 ancora, 1 trovato (il corpo è com'era e parte), -1 da qui non passa (il corpo è com'era, ferma)
void js_passo(JoiStrada* r);      // in esecuzione, prima di ogni joi_passo: nei punti in cui nella mente si poteva tornare indietro il corpo riparte come se ci fosse appena tornato
int  js_resta(const JoiStrada* r, double* punti);      // i punti che restano da raggiungere (0: arrivata)
void js_conti(const JoiStrada* r, double* u);      // 6 numeri: secondi provati, prove, passi del tratto, passi cambiati, dove cadeva la prima prova (s; 0: non cadeva), punti di strada che restano dopo il tratto
#ifdef __cplusplus
}
#endif
#endif
