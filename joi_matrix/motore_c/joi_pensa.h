// Joi 6.9.8 — pensare un movimento prima di farlo. GPL-3.0.
// Il corpo prova in una copia della fisica: va avanti finché riesce; quando sta per cadere torna indietro di poco, cambia qualcosa e riprova, tenendo ciò che già riusciva.
// Il risultato è un piano (che cosa cambiare e a quale passo) che, eseguito dallo stesso stato, dà lo stesso movimento. È la ricerca a campioni della robotica
// (predictive sampling: Howell e altri 2022) con ritorno ai punti buoni (Ecoffet e altri 2021), scritta da zero.
#ifndef JOI_PENSA_H
#define JOI_PENSA_H
#include "joi_alzata.h"
#include "joi_pmc.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct JoiPensa JoiPensa;
JoiPensa* jr_crea(const mjModel* m, JoiMotore* s, JoiAlzata* a, JoiPmc* pm);
void jr_libera(JoiPensa* r);
void jr_inizia(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, unsigned seme, double secondi);     // fase < 0: a terra com'è; secondi: quanto movimento può provare al massimo
int jr_prefisso(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, int da); double jr_voto_da(JoiPensa* r, int i, int fase, int meta, double dopo, double* durata);
void jr_meta(JoiPensa* r, int fase);            // dove fermarsi: la fase da raggiungere (99: in piedi)
double jr_voto(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, int meta, double dopo, double* durata);      // per addestrare
int  jr_giro(JoiPensa* r, int passi);           // pensa per al massimo `passi` passi di 10 ms: 0 ancora, 1 ha trovato, -1 si arrende
void jr_conti(const JoiPensa* r, double* u);    // 8 numeri: secondi provati, prove, dove è arrivata, durata del piano, cambi, …
int  jr_piano(const JoiPensa* r, double* o, int max);      // il piano in numeri (NULL: quanti)
// l'esecuzione: lo stesso corpo, lo stesso stato, lo stesso piano
int  jr_esegui(JoiPensa* r, const double* qpos, const double* qvel, const double* act, const double* piano, int n);
double jr_scarto(const JoiPensa* r);            // solo per le prove
int  jr_passo(JoiPensa* r);                     // 10 ms: 1 in corso, 2 in piedi (guida il PMC), 0 è ricaduta
#ifdef __cplusplus
}
#endif
#endif
