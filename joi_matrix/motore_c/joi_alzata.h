// Joi 6.9.8 — rialzarsi dopo una caduta. GPL-3.0.
// Un piano di pose, seguito dal maestro con i contatti che ci sono (mani, ginocchia, piedi, busto): il corpo si adagia, si gira a pancia in giù, si mette carponi,
// poi mani e piedi, avvicina i piedi alle mani, porta il peso sui piedi e si raddrizza; da lì riprende il PMC. Se una mossa non riesce si ricomincia da com'è.
#ifndef JOI_ALZATA_H
#define JOI_ALZATA_H
#include "joi_motore.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct JoiAlzata JoiAlzata;
enum { JA_GIU, JA_GIRA, JA_PRONA, JA_GOMITI, JA_BAMBINA, JA_CARPONI, JA_ORSO, JA_PASSI, JA_RACCOLTA, JA_CHINA, JA_SU, JA_FATTO, JA_NFASI };
JoiAlzata* ja_crea(const mjModel* m, const JoiParametri* p, JoiMotore* s);
void ja_libera(JoiAlzata* x);
void ja_inizia(JoiAlzata* x);                  // dal corpo com'è adesso; da qui guida lei
int  ja_fase(const JoiAlzata* x);              // JA_FATTO: in piedi, può riprendere il PMC
void ja_stato(const JoiAlzata* x, double* u);  // 12 numeri: fase, tempo nella fase, tentativi, inclinazione, giro, altezza del bacino, errore di posa, …
const double* ja_posa(const JoiAlzata* x);     // posa voluta adesso
#ifdef __cplusplus
}
#endif
#endif
