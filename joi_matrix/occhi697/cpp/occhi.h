// Joi 6.9.7 — gli occhi: ottica, retina, vie visive e muscoli degli occhi, per due occhi simulati che guardano una stanza simulata. GPL-3.0.
// Nessuna fotocamera: le immagini arrivano solo dalla stanza disegnata nella pagina.
//
// Giro di ogni fotogramma:  oc_prepara() dice dove stanno e dove guardano i due occhi → la pagina disegna 8 immagini (4 campi × 2 occhi) in
// oc_immagini() → oc_passo(dt) le guarda, decide dove guardare e muove occhi, palpebre, pupille, cristallino e testa.
#ifndef JOI_OCCHI_H
#define JOI_OCCHI_H
#ifdef __cplusplus
extern "C" {
#endif
enum { OC_N = 128, OC_LIV = 4, OC_ANELLI = 16, OC_SETTORI = 24, OC_CANALI = 11, OC_OGG = 24, OC_CLASSI = 16 };
typedef struct Occhi Occhi;
Occhi* oc_crea(unsigned seme);
void oc_libera(Occhi* o);
float* oc_immagini(Occhi* o);              // [occhio 2: destro, sinistro][livello 4][N][N][4]: rosso, verde, blu in cd/m² (lineari, primarie sRGB), distanza in metri. Righe dal basso
const double* oc_campi(void);              // larghezza in gradi di ogni livello
// posa della testa data dal corpo: assi destra, su, avanti (righe) e punto fra i due occhi, nel mondo; velocità del corpo per sapere che cosa si muove davvero
void oc_testa(Occhi* o, const double* R, const double* p);
const double* oc_prepara(Occhi* o);        // per ogni occhio: posizione 3, destra 3, su 3, avanti 3 (24 numeri); poi pupilla mm, fuoco in diottrie, palpebre aperte 0..1, collo: giro e chino (rad)
void oc_passo(Occhi* o, double dt, int immagini_nuove);
void oc_corpo(Occhi* o, double sonno, double attivazione, double noradrenalina, int in_cammino);   // dal corpo e dal sé: 0..1
void oc_guarda(Occhi* o, const double* punto, double forza, double secondi);                       // dall'alto (il PMC, la curiosità): guarda lì
void oc_ferma(Occhi* o, int si);                                                                   // per le prove: niente saccadi spontanee, ammiccamenti, tremolii
enum { OS_FISSA, OS_SACCADE, OS_INSEGUE };
// 0 stato, 1-2 occhi rispetto alla testa: destra, su (gradi), 3 convergenza (gradi), 4 pupilla (mm), 5 fuoco (D), 6 palpebre, 7-8 collo giro e chino (gradi), 9-11 punto guardato nel mondo,
// 12 distanza percepita (m), 13 incertezza (m), 14 luminanza media (cd/m²), 15 illuminamento retinico (troland), 16 pigmento dei coni, 17 dei bastoncelli, 18 soglia di luce (log10 cd/m²),
// 19 luce melanopica lenta (0..1), 20 saccadi, 21 ammiccamenti, 22 disparità alla fovea (primi), 23 velocità del bersaglio (gradi/s), 24 classe riconosciuta, 25 fiducia, 26-28 colore percepito (L M S relativi),
// 29 grandezza angolare (gradi), 30 grandezza vera stimata (m), 31 novità, 32 vuole girarsi (gradi), 33 microsaccadi, 34 quota di bastoncelli, 35 nitidezza
const double* oc_stato(Occhi* o);
const float* oc_corteccia(Occhi* o);       // [anelli][settori][canali]: acceso, spento, rosso-verde, verde-rosso, blu-giallo, giallo-blu, 4 orientamenti, movimento
int oc_oggetti(Occhi* o, double* v);       // ricordo di ciò che ha visto: per ognuno classe, x, y, z, grandezza (m), colore L M S, secondi da quando l'ha visto, fiducia (10 numeri)
void oc_pesi(Occhi* o, const float* w, int n);      // rete che riconosce le cose
void oc_ritaglia(Occhi* o, double distanza, double altezza, double dz);      // per l'addestramento
const float* oc_ritaglio(Occhi* o, int* n); // ciò che la rete vede dell'oggetto guardato (per l'addestramento)
void oc_dimentica(Occhi* o);
// per la verifica con le misure umane
double oc_prova_pupilla(double cd_m2, double gradi, double eta, int due_occhi);
double oc_prova_risposta(Occhi* o, double ecc, double cicli, double contrasto, double cd_m2);
void oc_prova_buio(double sbiancato_coni, double sbiancato_bast, double minuti, double* soglie);
#ifdef __cplusplus
}
#endif
#endif
