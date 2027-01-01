// Joi 6.9.7 — la rete neurale del PMC: il modello interno che prevede come andrà un movimento, e la scelta del movimento che serve.
// Come il cervelletto e la corteccia premotoria: si immaginano molti movimenti, si prevede per ognuno che cosa succederà (caduta, fatica, energia per
// regione del corpo, precisione, durata) e si sceglie quello che toglie più bisogno con meno rischio e spesa; poi si confronta con ciò che è successo.
#ifndef JOI_PREVISIONE_H
#define JOI_PREVISIONE_H
#include "joi_pmc.h"
#ifdef __cplusplus
extern "C" {
#endif
enum { JQ_CADUTA, JQ_DURATA, JQ_SCARTO, JQ_ERRORE, JQ_W, JQ_W0, JQ_FATICA = JQ_W0 + 7, JQ_N };
typedef struct { int tipo; double meta[JM_N], T; int passi; double lungo, gira, td, tp; } JoiMovimento;      // tipo 0: posa; 1: camminata
typedef struct JoiPrevisione JoiPrevisione;
JoiPrevisione* jq_crea(const void* pesi, int byte, unsigned seme);
void jq_libera(JoiPrevisione* q);
// previsione nelle unità vere (probabilità, s, m, gradi, W, W per regione, fatica 0..1); inc: quanto sono in disaccordo le copie della rete
void jq_prevedi(JoiPrevisione* q, const double* qui, const JoiMovimento* m, const double* fatica, double* u, double* inc);
// un movimento a caso fra quelli che il corpo sa provare. quali: bit 1 pose, 2 camminate, 4 pose anche partendo da una posa storta; regioni: bisogno per regione (NULL: qualunque)
void jq_caso(JoiPrevisione* q, const double* qui, int quali, const double* bisogno, JoiMovimento* m);
// la scelta: n candidati, il migliore per il bisogno (7 regioni, 0..1), con vigore 0..1 e prudenza ≥ 0. Ritorna il valore; u: ciò che prevede
double jq_scegli(JoiPrevisione* q, const double* qui, const double* fatica, const double* bisogno, double vigore, double prudenza, int quali, int n, JoiMovimento* m, double* u);
double jq_valore(const double* u, const double* bisogno, double vigore, double prudenza, double* tolto);      // quanto bisogno toglie (tolto) e quanto vale
// dopo: che cosa è successo davvero (JQ_N numeri come sopra; caduta 0/1). Corregge le previsioni successive; ritorna l'errore di previsione (0 = come previsto)
double jq_impara(JoiPrevisione* q, const double* qui, const JoiMovimento* m, const double* fatica, const double* vero);
double* jq_correzione(JoiPrevisione* q, int* n);         // da salvare
void jq_rimetti(JoiPrevisione* q, const double* v);      // rimette ciò che si era salvato (2·JQ_N + 2 numeri)
void jq_correggi(JoiPrevisione* q, int si);              // per le prove: spegne la correzione
#ifdef __cplusplus
}
#endif
#endif
