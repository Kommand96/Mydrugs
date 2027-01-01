// Joi 6.9.8 — il suolo: una quota per ogni punto, invece di un pavimento piatto.
// Lo leggono in tre: la fisica (dove e con che inclinazione il corpo tocca), il PMC (dove mettere i piedi e come orientarli)
// e la pagina o il gioco (che danno la griglia delle quote e il materiale). Senza terreno tutto resta come nella 6.9.7, numero per numero.
#ifndef JOI_TERRENO_H
#define JOI_TERRENO_H
#ifdef __cplusplus
extern "C" {
#endif
enum { JT_ROCCIA, JT_ERBA, JT_TERRA, JT_SABBIA, JT_SABBIA_BAGNATA, JT_FANGO, JT_ROCCIA_BAGNATA, JT_LEGNO, JT_NEVE, JT_MATERIALI };
extern int jt_attivo;                                    // 0: pavimento piatto a quota zero, come sempre
void jt_piano(void);                                     // torna al pavimento
void jt_inclinato(double pendenza, double verso, int materiale);          // piano inclinato infinito: pendenza (rad), verso in cui sale (rad, 0 = +x)
// griglia di nx × ny quote (m) copiate, riga per riga lungo x; (x0, y0) l'angolo, cella il passo (m); materiale: uno per punto, o NULL (roccia). Fuori dalla griglia vale il bordo.
int  jt_griglia(int nx, int ny, double x0, double y0, double cella, const float* quote, const unsigned char* materiale);
void jt_tutto(int materiale);                            // un solo materiale dappertutto
double jt_quota(double x, double y, double* n);          // quota e, se n non è NULL, normale unitaria: superficie liscia che passa per i punti della griglia
double jt_media(double x, double y, double r, double* g);          // quota media in un cerchio di raggio r e pendenza media g[2] = dz/dx, dz/dy
double jt_attrito(double x, double y);                   // coefficiente di attrito
const char* jt_nome(int materiale);
void jt_attrito_di(int materiale, double mu, double cede);         // cambia un materiale: attrito e tempo di cedimento (s): più lungo, più molle
#ifdef __cplusplus
}
#endif
#endif
