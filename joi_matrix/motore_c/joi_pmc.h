// Joi 6.9.7 — PMC, controllo motorio predittivo: lo strato che pianifica.
// Dal bisogno di muoversi a: passi, traiettoria del baricentro, posa di tutto il corpo e forze volute sotto ogni piede,
// ripianificati ogni 10 ms guardando il corpo vero. Le attivazioni dei 416 muscoli restano compito del maestro CMC (joi_motore.c).
#ifndef JOI_PMC_H
#define JOI_PMC_H
#include "joi_motore.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct JoiPmc JoiPmc;
enum { JP_TD, JP_TP, JP_TD0, JP_ALZA, JP_GIU, JP_KD, JP_MX, JP_MA, JP_MI, JP_KZ, JP_WF, JP_WC, JP_WP, JP_TR, JP_LARGA, JP_WN, JP_WTOR, JP_WPEL, JP_TAL, JP_WDITA, JP_DENT, JP_KPASSO, JP_BRACCIA, JP_WMANI, JP_RUL, JP_PRESA, JP_SEGUE, JP_PIEDE_ARIA, JP_PIEDE_TERRA, JP_LISCIO, JP_MARGINE, JP_WZ, JP_WL, JP_ROTOLA, JP_PBUSTO, JP_PBASE, JP_PRECISO, JP_CERV, JP_SALVA, JP_TSALVA, JP_LSALVA, JP_NPAR };
enum { JM_LATO, JM_AVANTI, JM_GIU, JM_BUSTO_AVANTI, JM_BUSTO_LATO, JM_BUSTO_GIRO, JM_DX_PIANO, JM_DX_ALZA, JM_DX_RUOTA, JM_DX_GOMITO, JM_SX_PIANO, JM_SX_ALZA, JM_SX_RUOTA, JM_SX_GOMITO, JM_N };
#define JP_DOPPIO .2038      // il passo tarato: doppio appoggio e appoggio su un piede, s
#define JP_SINGOLO .6307
enum { JF_FERMA, JF_SPOSTA, JF_PASSO, JF_CHIUDI, JF_PRONTA };
JoiPmc* jp_crea(const mjModel* m, const JoiParametri* p, JoiMotore* s);
void jp_libera(JoiPmc* x);
int  jp_ferma(const JoiPmc* x);                         // in piedi, ferma e in equilibrio, senza passi da fare
void jp_parti(JoiPmc* x, const double* q0);              // il corpo è appena stato messo in q0, fermo: da qui guida il PMC
double* jp_par(JoiPmc* x);
void jp_cammina(JoiPmc* x, int n, double lungo, double gira);           // n passi uguali, l'ultimo pareggia i piedi
int  jp_vai(JoiPmc* x, double px, double py, double lungo, double gira_max);   // fino a un punto della stanza; ritorna i passi previsti
void jp_basta(JoiPmc* x);                                // finisce il passo in corso e si ferma
void jp_posa(JoiPmc* x, const double* meta, double T);   // posa voluta (JM_N numeri) raggiunta in T secondi, a minimo strappo
double jp_raggiungi(JoiPmc* x, int l, const double* punto, double* h);         // angoli del braccio l (da mettere in posa) che portano la mano su `punto`; ritorna la distanza che resta
// stato: 0 fase, 1 passi fatti, 2 passi in coda, 3-4 baricentro x y, 5 direzione (rad), 6 scarto del DCM adesso (m), 7 massimo dall'avvio,
//        8-9 centro di pressione voluto, 10 altezza del baricentro meno voluta, 11 posa: tempo che manca, 12-13 piede destro, 14-15 sinistro
void jp_stato(const JoiPmc* x, double* u);
void jp_posto(JoiPmc* x, const double* q, double* dxy);          // il posto più vicino in cui metterla in piedi (spostamento in metri)
void jp_in_piedi(JoiPmc* x, double* q);                  // Joi 6.9.8: q, in piedi in piano nel punto e nella direzione voluti → in piedi lì sul terreno che c'è
const double* jp_posa_voluta(const JoiPmc* x);           // q di riferimento di adesso
void jp_cinematica(JoiPmc* x, double T, double* u);      // prova del solo piano, senza fisica
#ifdef __cplusplus
}
#endif
#endif
