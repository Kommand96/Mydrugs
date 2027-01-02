// Joi MATRIX — il sistema motorio di Joi in C. Vedi joi_motore.h.
//
// Il maestro risolve ogni 10 ms
//     min  xᵀWx + w‖Ax − y‖² + w_s‖max(0, −f_c − D_c x)‖²     con  lo ≤ x ≤ hi
// passando per il duale (77 + n_contatti variabili): x(z) = clip(−Gᵀz / 2W, lo, hi), G = [A; D_c].
// Newton proiettato con ricerca del passo esatta; la matrice di Newton H = Σ_{j libere} g_j g_jᵀ / 2W_j
// si aggiorna solo per le attivazioni che entrano o escono dai limiti.
// Le matrici A e D_c si costruiscono sfruttando la sparsità dei bracci di leva dei muscoli.
#include "joi_motore.h"
#include "joi_terreno.h"
#include "joi_tendini.h"
#include "joi_conti.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifdef JOI_TEMPI
double joi_t[8]; double joi_n[8];
#define CRONO(k) do { double _t = joi_orologio(); joi_t[k] += _t - _tc; _tc = _t; } while (0)
#define CRONO_INIZIO double _tc = joi_orologio()
#else
#define CRONO(k) do {} while (0)
#define CRONO_INIZIO do {} while (0)
#endif
#define JOI_RIGHE_F 14      // righe di forza al massimo: spinta (3), momento (3), carico dei due piedi (2) o arti in volo (4), centro di pressione dei due piedi (4)
#ifdef JOI_DIAGNOSI
double joi_forza[24];
double joi_voluta[256], joi_prevista[256], joi_diag[8], joi_wq[256]; double joi_tol = 1e-4; int joi_giri = 25, joi_misto = 6, joi_largo = 0, joi_verifica = 0;     // accelerazioni chieste e promesse, per capire chi sbaglia
#endif
static int joi_stato_vecchio = 0;      // solo per confronto nelle prove
#define NUOVO(T, n) ((T*)calloc((size_t)((n) > 0 ? (n) : 1), sizeof(T)))

double joi_orologio(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

// ---------------------------------------------------------------------------------------------
// lettura dei file esportati da strumenti/esporta_motore_c.py (float64 little-endian)

static int leggi(FILE* f, double* v, int n) { return (int)fread(v, sizeof(double), (size_t)n, f) == n; }

static int leggi_indici(FILE* f, int* n, int** idx) {
  double x;
  if (!leggi(f, &x, 1)) return 0;
  *n = (int)x;
  double* t = NUOVO(double, *n);
  int ok = leggi(f, t, *n);
  *idx = NUOVO(int, *n);
  for (int i = 0; i < *n; i++) (*idx)[i] = (int)t[i];
  free(t);
  return ok;
}

int joi_carica_parametri(const char* file, JoiParametri* p) {
  FILE* f = fopen(file, "rb");
  if (!f) return 0;
  double h[5], c[6], r[3], fine[5], x;
  int ok = leggi(f, h, 5);
  p->nq = (int)h[1]; p->nv = (int)h[2]; p->nu = (int)h[3]; p->na = (int)h[4];
  ok = ok && leggi_indici(f, &p->nmus, &p->mus) && leggi_indici(f, &p->nres, &p->res) &&
       leggi_indici(f, &p->nris, &p->ris) && leggi_indici(f, &p->ntrk, &p->trk);
  ok = ok && leggi(f, &x, 1);
  p->nx = (int)x;
  p->W = NUOVO(double, p->nx);
  ok = ok && leggi(f, p->W, p->nx) && leggi(f, c, 6);
  p->kp = c[0]; p->kv = c[1]; p->dt = c[2]; p->w_trk = c[3]; p->w_base = c[4]; p->w_scarto = c[5];
  ok = ok && leggi(f, r, 3);
  p->k_l = r[0]; p->k_v = r[1]; p->n_rit = (int)r[2];
  p->L0 = NUOVO(double, p->nmus);
  ok = ok && leggi(f, p->L0, p->nmus) && leggi(f, fine, 5);
  p->pelvi = (int)fine[0]; p->torso = (int)fine[1]; p->h_caduta = fine[2];
  p->passi_fisica = (int)fine[3]; p->durata = fine[4];
  fclose(f);
  return ok && h[0] == 1 && p->nx == p->nmus + p->nres + p->nris;
}

int joi_carica_episodio(const char* file, int nq, int nv, JoiEpisodio* e) {
  FILE* f = fopen(file, "rb");
  if (!f) return 0;
  double h[2], sp[6];
  e->giro_da = e->giro_periodo = e->durata = 0;   // Joi 6.9.5: una volta sola, durata di sempre
  int ok = leggi(f, h, 2);
  e->n = (int)h[0]; e->dt = h[1]; e->nq = nq; e->nv = nv;
  e->Q = NUOVO(double, e->n * nq); e->QD = NUOVO(double, e->n * nv); e->QDD = NUOVO(double, e->n * nv);
  ok = ok && leggi(f, e->Q, e->n * nq) && leggi(f, e->QD, e->n * nv) && leggi(f, e->QDD, e->n * nv) &&
       leggi(f, sp, 6);
  e->spinta = (int)sp[0]; e->t0 = sp[1]; e->dur = sp[2];
  e->f[0] = sp[3]; e->f[1] = sp[4]; e->f[2] = sp[5];
  fclose(f);
  return ok;
}

void joi_libera_episodio(JoiEpisodio* e) { free(e->Q); free(e->QD); free(e->QDD); }

// come movimenti.Riferimento: interpolazione lineare fra i campioni, quaternione normalizzato
void joi_riferimento(const JoiEpisodio* e, double t, double* q, double* qd, double* qdd) {
  if (e->giro_periodo > 0 && t > e->giro_da + e->giro_periodo) t = e->giro_da + fmod(t - e->giro_da, e->giro_periodo);
  double s = t / e->dt;
  if (s < 0) s = 0;
  if (s > e->n - 1.000001) s = e->n - 1.000001;
  int i = (int)s;
  double a = s - i;
  if (q) {
    for (int k = 0; k < e->nq; k++) q[k] = (1 - a) * e->Q[i * e->nq + k] + a * e->Q[(i + 1) * e->nq + k];
    double n = sqrt(q[3] * q[3] + q[4] * q[4] + q[5] * q[5] + q[6] * q[6]);
    for (int k = 3; k < 7; k++) q[k] /= n;
  }
  for (int k = 0; k < e->nv; k++) {
    if (qd) qd[k] = (1 - a) * e->QD[i * e->nv + k] + a * e->QD[(i + 1) * e->nv + k];
    if (qdd) qdd[k] = (1 - a) * e->QDD[i * e->nv + k] + a * e->QDD[(i + 1) * e->nv + k];
  }
}

// mediana di pochi numeri (inserimento)
static double mediana(const double* v, int n, double* tmp) {
  for (int i = 0; i < n; i++) { double x = v[i]; int k = i; while (k > 0 && tmp[k - 1] > x) { tmp[k] = tmp[k - 1]; k--; } tmp[k] = x; }
  return n % 2 ? tmp[n / 2] : 0.5 * (tmp[n / 2 - 1] + tmp[n / 2]);
}

static double limita(double x, double a, double b) { return x < a ? a : (x > b ? b : x); }

// ---------------------------------------------------------------------------------------------
// il motore

int pv_giri = 60, pv_misto = 6; double pv_tol = 1e-4, pv_rif = 1, pv_delta = 0, pv_kp = 1, pv_kv = 1;
struct JoiMotore {
  const mjModel* m;
  const JoiParametri* p;
  mjData *d, *dr;               // corpo, posa di riferimento dei riflessi
  int* xatt;                    // attuatore di ogni variabile del maestro (muscoli, residui, riserve)
  int* actadr;                  // indirizzo dell'attivazione di ogni muscolo
  // riflessi
  double *coda_l, *coda_v;      // fusi neuromuscolari negli ultimi n_rit+1 passi
  int coda_cap, coda_n, coda_testa;
  double *l_ref, *v_ref, *riflesso;
  int ha_rif;
  // maestro
  double *x, *y, *fcm;          // soluzione e termini noti del problema
  double *iW2;                  // 1 / 2W
  double *lam;                  // duale delle accelerazioni del passo precedente (partenza a caldo)
  int lam_valido, nc_prec, non_finiti, primale; double *x_prec, *Lm_x, *x_min;
  double* z_prec; long *chiave, *chiave_prec;    // forze di contatto del passo precedente, e di quale contatto sono
  double *ultimo_a;
  long passi_qp, iterazioni_qp;
  double scarto_max;
  // spazio di lavoro
  int cap_K;                    // dimensione allocata per i vincoli attivi
  double *R, *X, *Hc, *SD, *f0, *GT, *r, *reg, *z, *c, *cd, *xq, *Gx, *grad, *dir;
  double *Hf, *Hr, *HL, *dL, *W2, *lo, *hi, *wq, *tmp, *dtau, *qddst, *e, *gm, *bm;
  int *att, *uni, *libero, *libero_prec, *Lm, *Lidx, *Lprec, *riga_ok;
  double t_maestro, t_riflessi, t_fisica;
  // episodio in corso (joi_avvia / joi_passo)
  const JoiEpisodio* ep;
  double *rq, *rqd, *rqdd, *rctrl, *ru, *rerr, somma_err2, t_inizio;
  int passi, caduta, a_terra;      // a_terra (Joi 6.9.8): il corpo è caduto e si sta rialzando, stare in basso non ferma niente
  JoiGuida guida; void* ctx; JoiObiettivi ob; int piede[4], coscia[4];   // Joi 6.9.7: obiettivi del PMC; tallone e punta, destro e sinistro
  // Joi 6.9.7: tre problemi più piccoli al posto di uno: le dita di ogni mano per conto loro, poi il resto del corpo sapendo che cosa fanno le mani
  int nP;                       // righe inseguite del corpo (le prime di p->trk; poi 20 per mano)
  int nM[2]; unsigned char *tocca[2], *mani; int *giu_adr, *giu_i, *giu_q; double *Sc, *coppia0; JoiMotore* parte[3]; int* quali[3]; int* di_chi;      // parte 0 corpo, 1 mano destra, 2 mano sinistra; quali attuatori ha ciascuna
  const double* tetto;          // Joi 6.9.5: attivazione massima di ogni muscolo (NULL = nessun limite: motore di sempre)
};

static int dito(const mjModel* m, int dof) {          // 0: non è un dito; 1 destra, 2 sinistra
  const char* n = mj_id2name(m, mjOBJ_JOINT, m->dof_jntid[dof]); if (!n || dof < 6) return 0;
  const char* pre[] = {"cmc", "mp_", "ip_", "mcp", "pm", "md"}; int si = 0; for (int i = 0; i < 6; i++) si |= !strncmp(n, pre[i], strlen(pre[i]));
  return si ? (strstr(n, "_l") ? 2 : 1) : 0;
}
static void prepara_spazio(JoiMotore* s, int K) {
  if (K <= s->cap_K) return;
  const JoiParametri* p = s->p;
  int nv = p->nv, nx = p->nx, ntrk = p->ntrk + JOI_RIGHE_F;
  s->cap_K = K + 64;
  K = s->cap_K;
#define RIALLOCA(v, n) do { free(s->v); s->v = NUOVO(double, (n)); } while (0)
  RIALLOCA(R, (size_t)nv * (ntrk + K)); RIALLOCA(X, K * nv); RIALLOCA(Hc, K * K); RIALLOCA(SD, (size_t)nv * (ntrk + K));
  RIALLOCA(f0, K); RIALLOCA(GT, (size_t)nx * (ntrk + K)); RIALLOCA(r, ntrk + K);
  RIALLOCA(reg, ntrk + K); RIALLOCA(z, ntrk + K); RIALLOCA(Gx, ntrk + K);
  RIALLOCA(grad, ntrk + K); RIALLOCA(dir, ntrk + K);
  RIALLOCA(Hf, ntrk * ntrk); RIALLOCA(Hr, K * (ntrk + K)); RIALLOCA(HL, (ntrk + K) * (ntrk + K) + K * nv);
  RIALLOCA(dL, ntrk + K); RIALLOCA(fcm, K);
#undef RIALLOCA
  free(s->att); s->att = NUOVO(int, K);
  free(s->uni); s->uni = NUOVO(int, K);
  free(s->Lm); s->Lm = NUOVO(int, ntrk + K);
  free(s->Lidx); s->Lidx = NUOVO(int, ntrk + K);
  free(s->Lprec); s->Lprec = NUOVO(int, ntrk + K);
  free(s->riga_ok); s->riga_ok = NUOVO(int, K);
  s->z_prec = (double*)realloc(s->z_prec, sizeof(double) * K); s->chiave_prec = (long*)realloc(s->chiave_prec, sizeof(long) * K);
  free(s->chiave); s->chiave = NUOVO(long, K);
}

// divide attuatori e articolazioni inseguite in corpo e mani, e prepara a ciascuna il suo piccolo risolutore
static void dividi(JoiMotore* s) {
  const mjModel* m = s->m; JoiParametri* p = (JoiParametri*)s->p; int nx = p->nx, nt = p->ntrk, k = 0; int* t = NUOVO(int, nt);
  for (int c = 0; c < 3; c++) { int da = k; for (int i = 0; i < nt; i++) if (dito(m, p->trk[i]) == c) t[k++] = p->trk[i]; if (c == 0) s->nP = k; else s->nM[c - 1] = k - da; }
  memcpy(p->trk, t, sizeof(int) * nt); free(t);
  s->di_chi = NUOVO(int, nx); mj_resetDataKeyframe(m, s->dr, 0); mj_forward(m, s->dr);
  for (int j = 0; j < nx; j++) { int a = s->xatt[j], adr = s->dr->moment_rowadr[a]; for (int i = 0; i < s->dr->moment_rownnz[a]; i++) if (fabs(s->dr->actuator_moment[adr + i]) > 1e-9) { int c = dito(m, s->dr->moment_colind[adr + i]); if (c) s->di_chi[j] = c; } }
  s->Sc = NUOVO(double, m->nv); s->coppia0 = NUOVO(double, m->nv);
  for (int c = 0; c < 2; c++) { s->tocca[c] = NUOVO(unsigned char, m->nv); for (int j = 0; j < nx; j++) if (s->di_chi[j] == c + 1) { int a = s->xatt[j], adr = s->dr->moment_rowadr[a]; for (int i = 0; i < s->dr->moment_rownnz[a]; i++) s->tocca[c][s->dr->moment_colind[adr + i]] = 1; } }
  // le articolazioni toccate dai muscoli delle mani o con dita, e tutte quelle a monte
  s->mani = NUOVO(unsigned char, m->nv);
  int nM = m->M_rowadr[m->nv - 1] + m->M_rownnz[m->nv - 1]; s->giu_adr = NUOVO(int, m->nv + 1); s->giu_i = NUOVO(int, nM); s->giu_q = NUOVO(int, nM);     // M per colonne
  for (int j = 0, t = 0; j < m->nv; j++) { s->giu_adr[j] = t; for (int i = j + 1; i < m->nv; i++) for (int q = 0; q < m->M_rownnz[i] - 1; q++) if (m->M_colind[m->M_rowadr[i] + q] == j) { s->giu_i[t] = i; s->giu_q[t++] = m->M_rowadr[i] + q; } s->giu_adr[j + 1] = t; }
  for (int i = m->nv - 1; i >= 0; i--) { if (s->tocca[0][i] || s->tocca[1][i] || dito(m, i)) s->mani[i] = 1; if (s->mani[i] && m->dof_parentid[i] >= 0) s->mani[m->dof_parentid[i]] = 1; }
  for (int c = 0; c < 3; c++) {
    int n = 0; s->quali[c] = NUOVO(int, nx); for (int j = 0; j < nx; j++) if (s->di_chi[j] == c) s->quali[c][n++] = j;
    JoiMotore* z = s->parte[c] = NUOVO(JoiMotore, 1); JoiParametri* q = NUOVO(JoiParametri, 1); *q = *p; q->nx = n; q->nv = 1; q->ntrk = c ? s->nM[c - 1] : s->nP; q->W = NUOVO(double, n); z->p = q; z->m = m;
    double** v[] = {&z->x_prec, &z->Lm_x, &z->x_min, &z->c, &z->cd, &z->xq, &z->W2, &z->iW2, &z->lo, &z->hi, &z->x}; for (int i = 0; i < 11; i++) *v[i] = NUOVO(double, n + 2);
    z->libero = NUOVO(int, n); z->libero_prec = NUOVO(int, n); z->lam = NUOVO(double, q->ntrk + JOI_RIGHE_F); z->y = NUOVO(double, q->ntrk + JOI_RIGHE_F);
    for (int i = 0; i < n; i++) { q->W[i] = p->W[s->quali[c][i]]; z->W2[i] = 2 * q->W[i]; z->iW2[i] = 1 / z->W2[i]; }
    prepara_spazio(z, c ? 32 : 128);
  }
  prepara_spazio(s, 128);
}

JoiMotore* joi_motore_crea(const mjModel* m, const JoiParametri* p) {
  JoiMotore* s = NUOVO(JoiMotore, 1);
  s->m = m; s->p = p;
  joi_stato_vecchio = getenv("JOI_STATO_VECCHIO") != NULL;
  s->x_prec = NUOVO(double, p->nx); s->Lm_x = NUOVO(double, p->nx); s->x_min = NUOVO(double, p->nx); s->primale = getenv("JOI_PRIMALE") != NULL;
  { const char* n[] = {"calcn_r", "toes_r", "calcn_l", "toes_l"}; for (int i = 0; i < 4; i++) s->piede[i] = mj_name2id(m, mjOBJ_BODY, n[i]); s->coscia[0] = mj_name2id(m, mjOBJ_BODY, "femur_r"); s->coscia[1] = mj_name2id(m, mjOBJ_BODY, "femur_l"); s->coscia[2] = mj_name2id(m, mjOBJ_BODY, "humerus_r"); s->coscia[3] = mj_name2id(m, mjOBJ_BODY, "humerus_l"); }
#ifndef JOI_SENZA_GANCI      // il MuJoCo già pronto non ha i due agganci di mujoco_joi.patch
  if (!getenv("JOI_LENTO") && joi_tendini_prepara(m)) { joi_gancio_tendini = joi_tendini; joi_gancio_cholesky = joi_cholesky; }      // Joi 6.9.7
  if (!getenv("JOI_LENTO")) {                                 // si calcola solo quello che serve: niente orientamento dei punti d'attacco, niente figure solo da vedere, niente sensori
    unsigned char* g = NUOVO(unsigned char, m->ngeom); for (int i = 0; i < m->ngeom; i++) g[i] = m->geom_contype[i] || m->geom_conaffinity[i];
    for (int i = 0; i < m->npair; i++) g[m->pair_geom1[i]] = g[m->pair_geom2[i]] = 1; for (int i = 0; i < m->nwrap; i++) if (m->wrap_type[i] == mjWRAP_SPHERE || m->wrap_type[i] == mjWRAP_CYLINDER) g[m->wrap_objid[i]] = 1;
    joi_gancio_geomi = g; joi_gancio_cinematica = 1; ((mjModel*)m)->opt.disableflags |= mjDSBL_SENSOR;
  }
#endif
  ((mjModel*)m)->opt.jacobian = mjJAC_SPARSE;                // Joi 6.9.7: vincoli sparsi (stesse equazioni, meno conti)
  s->d = mj_makeData(m); s->dr = mj_makeData(m);
  int nx = p->nx, nv = p->nv, nm = p->nmus;
  s->xatt = NUOVO(int, nx);
  for (int j = 0; j < nm; j++) s->xatt[j] = p->mus[j];
  for (int j = 0; j < p->nres; j++) s->xatt[nm + j] = p->res[j];
  for (int j = 0; j < p->nris; j++) s->xatt[nm + p->nres + j] = p->ris[j];
  s->actadr = NUOVO(int, nm);
  for (int j = 0; j < nm; j++) s->actadr[j] = m->actuator_actadr[p->mus[j]];
  s->coda_cap = p->n_rit + 1;
  s->coda_l = NUOVO(double, s->coda_cap * nm); s->coda_v = NUOVO(double, s->coda_cap * nm);
  s->l_ref = NUOVO(double, nm); s->v_ref = NUOVO(double, nm); s->riflesso = NUOVO(double, nm);
  s->lam = NUOVO(double, p->ntrk + JOI_RIGHE_F); s->ultimo_a = NUOVO(double, nm);
  s->c = NUOVO(double, nx); s->cd = NUOVO(double, nx); s->xq = NUOVO(double, nx);
  s->W2 = NUOVO(double, nx); s->lo = NUOVO(double, nx); s->hi = NUOVO(double, nx);
  s->wq = NUOVO(double, p->ntrk); s->tmp = NUOVO(double, nv + nx);
  s->dtau = NUOVO(double, nv); s->qddst = NUOVO(double, nv); s->e = NUOVO(double, nv);
  s->gm = NUOVO(double, nm); s->bm = NUOVO(double, nm);
  s->libero = NUOVO(int, nx); s->libero_prec = NUOVO(int, nx);
  s->iW2 = NUOVO(double, nx); s->x = NUOVO(double, nx); s->y = NUOVO(double, p->ntrk + JOI_RIGHE_F);
  for (int j = 0; j < nx; j++) { s->W2[j] = 2 * p->W[j]; s->iW2[j] = 1 / s->W2[j]; }
  prepara_spazio(s, 128);
  dividi(s);
  return s;
}

void joi_motore_libera(JoiMotore* s) {
  mj_deleteData(s->d); mj_deleteData(s->dr);
  void* v[] = {s->x_prec, s->Lm_x, s->x_min, s->xatt, s->actadr, s->coda_l, s->coda_v, s->l_ref, s->v_ref, s->riflesso, s->lam,
               s->ultimo_a, s->R, s->X, s->Hc, s->SD, s->f0, s->GT, s->r, s->reg,
               s->z, s->c, s->cd, s->xq, s->Gx, s->grad, s->dir, s->Hf, s->Hr, s->HL, s->dL, s->W2, s->lo,
               s->hi, s->wq, s->tmp, s->dtau, s->qddst, s->e, s->gm, s->bm, s->att, s->uni,
               s->libero, s->libero_prec, s->Lm, s->Lidx, s->Lprec, s->riga_ok, s->iW2, s->x, s->y, s->fcm, s->z_prec, s->chiave, s->chiave_prec,
               s->rq, s->rqd, s->rqdd, s->rctrl, s->ru, s->rerr};
  for (size_t i = 0; i < sizeof(v) / sizeof(v[0]); i++) free(v[i]);
  for (int c = 0; c < 3; c++) if (s->parte[c]) {
    JoiMotore* z = s->parte[c]; void* w[] = {z->x_prec, z->Lm_x, z->x_min, z->c, z->cd, z->xq, z->W2, z->iW2, z->lo, z->hi, z->x, z->libero, z->libero_prec, z->lam, z->y, z->R, z->X, z->Hc, z->SD, z->f0, z->GT, z->r, z->reg, z->z,
      z->Gx, z->grad, z->dir, z->Hf, z->Hr, z->HL, z->dL, z->fcm, z->att, z->uni, z->Lm, z->Lidx, z->Lprec, z->riga_ok, z->z_prec, z->chiave, z->chiave_prec, z->p->W, (void*)z->p, z, s->quali[c]};
    for (size_t i = 0; i < sizeof(w) / sizeof(w[0]); i++) free(w[i]);
  }
  free(s->di_chi); free(s->tocca[0]); free(s->tocca[1]); free(s->mani); free(s->giu_adr); free(s->giu_i); free(s->giu_q); free(s->Sc); free(s->coppia0);
  free(s);
}

// ---------------------------------------------------------------------------------------------
// riflessi da stiramento (riflessi.py)

static void riflessi_azzera(JoiMotore* s) { s->coda_n = 0; s->coda_testa = 0; }

static void riflessi_osserva(JoiMotore* s, const mjData* d) {
  int nm = s->p->nmus, k;
  if (s->coda_n < s->coda_cap) {
    k = (s->coda_testa + s->coda_n) % s->coda_cap;
    s->coda_n++;
  } else {
    k = s->coda_testa;
    s->coda_testa = (s->coda_testa + 1) % s->coda_cap;
  }
  for (int j = 0; j < nm; j++) {
    s->coda_l[k * nm + j] = d->actuator_length[s->p->mus[j]];
    s->coda_v[k * nm + j] = d->actuator_velocity[s->p->mus[j]];
  }
}

static void riflessi_riferimento(JoiMotore* s, const double* q, const double* qd) {
  const mjModel* m = s->m;
  mjData* dr = s->dr;
  const JoiParametri* p = s->p;
  memcpy(dr->qpos, q, sizeof(double) * m->nq);
  memcpy(dr->qvel, qd, sizeof(double) * m->nv);
  mj_kinematics(m, dr); mj_comPos(m, dr); mj_tendon(m, dr); mj_transmission(m, dr);
  for (int j = 0; j < p->nmus; j++) {
    int a = p->mus[j];
    s->l_ref[j] = dr->actuator_length[a];
    double v = 0;
    int adr = dr->moment_rowadr[a];
    for (int k = 0; k < dr->moment_rownnz[a]; k++) v += dr->actuator_moment[adr + k] * qd[dr->moment_colind[adr + k]];
    s->v_ref[j] = v;
  }
  s->ha_rif = 1;
}

static const double* riflessi_eccitazione(JoiMotore* s) {
  int nm = s->p->nmus;
  if (!s->ha_rif || !s->coda_n) {
    memset(s->riflesso, 0, sizeof(double) * nm);
    return s->riflesso;
  }
  const double* l = s->coda_l + s->coda_testa * nm;       // lo stato più vecchio: ritardo spinale
  const double* v = s->coda_v + s->coda_testa * nm;
  for (int j = 0; j < nm; j++) {
    double r = (s->a_terra ? pv_rif : 1) * (s->p->k_l * (l[j] - s->l_ref[j]) / s->p->L0[j] + s->p->k_v * (v[j] - s->v_ref[j]) / s->p->L0[j]);
    s->riflesso[j] = limita(r, 0.0, 1.0);
  }
  return s->riflesso;
}

// ---------------------------------------------------------------------------------------------
// dinamica di attivazione (cmc.py)

static void attivazioni_raggiungibili(const JoiMotore* s, const double* act, double* amin, double* amax) {
  const mjModel* m = s->m;
  double h = 0.5 * s->p->dt;
  for (int j = 0; j < s->p->nmus; j++) {
    int a = s->p->mus[j];
    double ta = m->actuator_dynprm[a * mjNDYN + 0] * (0.5 + 1.5 * act[j]);
    double td = m->actuator_dynprm[a * mjNDYN + 1] / (0.5 + 1.5 * act[j]);
    amin[j] = act[j] * exp(-h / td);
    amax[j] = 1 - (1 - act[j]) * exp(-h / ta);
  }
}

static double eccitazione_muscolo(const JoiMotore* s, int j, double act, double a_obj) {
  const mjModel* m = s->m;
  int a = s->p->mus[j];
  double tau = a_obj > act ? m->actuator_dynprm[a * mjNDYN + 0] * (0.5 + 1.5 * act)
                           : m->actuator_dynprm[a * mjNDYN + 1] / (0.5 + 1.5 * act);
  double e = exp(-0.5 * s->p->dt / (tau > 1e-4 ? tau : 1e-4));
  return limita((a_obj - act * e) / (1 - e), 0.0, 1.0);
}

// ---------------------------------------------------------------------------------------------
// il risolutore duale (cmc_veloce.risolvi_duale)

// Lo zero di φ'(a) = dphi0 + reg·a + Σ cd_j (x_j(0) − x_j(a)): φ' è lineare a tratti e crescente, quindi Newton con l'intervallo che si
// stringe arriva al punto esatto in pochi giri (Joi 6.9.7; prima si ordinavano tutti i punti di rottura).
static double passo_esatto(JoiMotore* s, const double* restrict c0, const double* restrict cd, const double* restrict lo,
                           const double* restrict hi, double dphi0, double curv_reg, double a_max) {
  int nx = s->p->nx;
  const double *restrict iW = s->iW2, *restrict x0 = s->xq;
  double giu = 0, su = INFINITY, a = 1;
  if (!(dphi0 < 0)) return 0;
  for (int giro = 0; giro < 60; giro++) {
    double val = dphi0 + curv_reg * a, pend = curv_reg;
    v2 V = due(0), D = due(0), A = due(a); int j = 0;
    for (; j + 2 <= nx; j += 2) {
      v2 q = carica2(cd + j), w = carica2(iW + j), x = -(carica2(c0 + j) + A * q) * w, l = carica2(lo + j), h = carica2(hi + j);
      __typeof__(x < l) sotto = x < l, sopra = x > h;
      v2 xx = (v2)((sotto & (__typeof__(sotto))l) | (sopra & (__typeof__(sotto))h) | (~(sotto | sopra) & (__typeof__(sotto))x));
      V += q * (carica2(x0 + j) - xx); D += (v2)(~(sotto | sopra) & (__typeof__(sotto))(q * q * w));
    }
    for (; j < nx; j++) { double x = -(c0[j] + a * cd[j]) * iW[j]; if (x < lo[j]) x = lo[j]; else if (x > hi[j]) x = hi[j]; else pend += cd[j] * cd[j] * iW[j]; val += cd[j] * (x0[j] - x); }
    val += V[0] + V[1]; pend += D[0] + D[1];
    if (val > 0) su = a; else giu = a;
    double n = pend > 0 ? a - val / pend : (val > 0 ? giu : 2 * a);
    if (!(n > giu && n < su)) { if (fabs(n - a) <= 1e-14 * a) break; n = isfinite(su) ? 0.5 * (giu + su) : 2 * a; }
    if (fabs(n - a) <= 1e-13 * a) { a = n; break; }
    a = n;
    if (a > a_max && val < 0) return a_max;
  }
  return a < a_max ? a : a_max;
}

// aggiorna Hf = Σ_{j libere} g_j g_jᵀ / 2W_j aggiungendo o togliendo la colonna j
static void aggiorna_H(double* restrict Hf, const double* restrict g, double segno_su_W2, int K) {
  for (int a = 0; a < K; a++) {          // basta il triangolo inferiore: Cholesky legge solo quello
    double ga = g[a] * segno_su_W2;
    if (ga != 0) axpy(Hf + a * K, ga, g, a + 1);
  }
}
// quattro colonne insieme
static void aggiorna_H4(double* restrict Hf, const double* const g[4], const double segno[4], int K) {
  for (int a = 0; a < K; a++) {
    double c[4] = {g[0][a] * segno[0], g[1][a] * segno[1], g[2][a] * segno[2], g[3][a] * segno[3]};
    axpy4(Hf + a * K, c, g[0], g[1], g[2], g[3], a + 1);
  }
}

// G è memorizzata per colonne: GT[j*K + ...] = colonna j di G = [A; D_c]
static int risolvi_duale(JoiMotore* s, int k, int nc, const double* y, const double* fcm,
                         double* x_out, double tol_rel, int iters, double* scarto_out) {
  const JoiParametri* p = s->p;
  int nx = p->nx, K = k + nc;
  double w = p->w_trk, ws = p->w_scarto;
  double *GT = s->GT, *r = s->r, *reg = s->reg, *z = s->z, *c = s->c, *x = s->xq, *Gx = s->Gx;
  double *grad = s->grad, *d = s->dir, *Hf = s->Hf, *HL = s->HL, *cd = s->cd;
  const double *W = p->W, *lo = s->lo, *hi = s->hi;
  for (int i = 0; i < k; i++) { r[i] = y[i]; reg[i] = 1 / (2 * w); }
  for (int i = 0; i < nc; i++) { r[k + i] = -fcm[i]; reg[k + i] = 1 / (2 * ws); }
  memset(z, 0, sizeof(double) * K);
  if (s->lam_valido) {
    memcpy(z, s->lam, sizeof(double) * k);
    // Joi 6.9.7: anche le forze di contatto partono da quelle di 10 ms fa, se il contatto è lo stesso
    if (!getenv("JOI_FREDDO")) for (int i = 0, da = 0; i < nc; i++) for (int t = 0; t < s->nc_prec; t++) { int q = (da + t) % s->nc_prec; if (s->chiave_prec[q] == s->chiave[i]) { z[k + i] = s->z_prec[q]; da = q + 1; break; } }
  }
  for (int j = 0; j < nx; j++) c[j] = dot(GT + j * K, z, K);
  int it, H_pronta = 0;
  double scarto = INFINITY, J_min = INFINITY;                   // la migliore risposta trovata finora, non l'ultima
  for (it = 0; it < iters; it++) {
    memset(Gx, 0, sizeof(double) * K);
    double xWx = 0, cx = 0;
    Somma gx = somma_apri(Gx, K);
    for (int j = 0; j < nx; j++) {
      x[j] = limita(-c[j] * s->iW2[j], lo[j], hi[j]);
      if (x[j] != 0) somma_piu(&gx, x[j], GT + j * K);
      xWx += x[j] * W[j] * x[j]; cx += c[j] * x[j];
    }
    somma_chiudi(&gx);
    double ee = 0, vv = 0, zr = 0, zrz = 0;
    for (int i = 0; i < K; i++) {
      grad[i] = -(Gx[i] - r[i] - reg[i] * z[i]);
      zr += z[i] * r[i]; zrz += z[i] * reg[i] * z[i];
    }
    for (int i = 0; i < k; i++) { double t = Gx[i] - r[i]; ee += t * t; }
    for (int i = k; i < K; i++) { double t = r[i] - Gx[i]; if (t > 0) vv += t * t; }   // −f_c − D_c x
    double J = xWx + w * ee + ws * vv;
    double phi = -(xWx + cx - zr - 0.5 * zrz);
    if (J < J_min) {
      J_min = J; memcpy(s->x_min, x, sizeof(double) * nx);
#ifdef JOI_DIAGNOSI
      joi_diag[0] = J; joi_diag[1] = xWx; joi_diag[2] = w * ee; joi_diag[3] = ws * vv;
#endif
    }
    scarto = (J_min + phi) / (J_min > 1e-12 ? J_min : 1e-12);
    if (scarto <= tol_rel) break;
    // attivazioni libere e matrice di Newton, aggiornata in modo incrementale
    for (int j = 0; j < nx; j++) s->libero[j] = x[j] > lo[j] && x[j] < hi[j];
#ifdef JOI_TEMPI
    { int nf = 0, ch = 0; for (int j = 0; j < nx; j++) { nf += s->libero[j]; ch += s->libero[j] != s->libero_prec[j]; }
      joi_n[3] += 1; joi_n[4] += nf; if (H_pronta) joi_n[5] += ch; }
#endif
    // H_A (k × k) per le accelerazioni; le righe dei contatti si calcolano solo quando servono
    if (!H_pronta) {
      memset(Hf, 0, sizeof(double) * k * k);
      const double* g4[4]; double s4[4]; int n4 = 0;
      for (int j = 0; j < nx; j++) if (s->libero[j]) { g4[n4] = GT + j * K; s4[n4++] = s->iW2[j]; if (n4 == 4) { aggiorna_H4(Hf, g4, s4, k); n4 = 0; } }
      for (int i = 0; i < n4; i++) aggiorna_H(Hf, g4[i], s4[i], k);
      for (int i = 0; i < nc; i++) s->riga_ok[i] = 0;
      H_pronta = 1;
    } else {
      const double* g4[4]; double s4[4]; int n4 = 0;
      for (int j = 0; j < nx; j++) {
        if (s->libero[j] == s->libero_prec[j]) continue;
        const double* g = GT + j * K;
        double sg = (s->libero[j] ? 1.0 : -1.0) * s->iW2[j];
        g4[n4] = g; s4[n4++] = sg; if (n4 == 4) { aggiorna_H4(Hf, g4, s4, k); n4 = 0; }
        for (int i = 0; i < nc; i++) if (s->riga_ok[i] && g[k + i] != 0) axpy(s->Hr + i * K, sg * g[k + i], g, K);
      }
      for (int i = 0; i < n4; i++) aggiorna_H(Hf, g4[i], s4[i], k);
    }
    memcpy(s->libero_prec, s->libero, sizeof(int) * nx);
    for (int i = 0; i < K; i++) s->Lm[i] = 1;
    for (int i = k; i < K; i++) s->Lm[i] = !(z[i] >= -1e-12 && grad[i] < 0);
    int nLp = 0;                                  // righe di HL già fattorizzate e ancora valide
    for (int giro = 0; giro < 10; giro++) {
      int nL = 0;
      for (int i = 0; i < K; i++) if (s->Lm[i]) s->Lidx[nL++] = i;
      int da = 0;
      if (giro > 0) { while (da < nL && da < nLp && s->Lidx[da] == s->Lprec[da]) da++; }
#ifdef JOI_TEMPI
      joi_n[0] += 1; joi_n[1] += nL; joi_n[2] += K;
#endif
      for (int a = da; a < nL; a++) {
        int ia = s->Lidx[a];
        if (ia >= k && !s->riga_ok[ia - k]) {     // riga del contatto: Σ_{j libere} g_j[ia] g_j / 2W_j
          double* h = s->Hr + (ia - k) * K;
          memset(h, 0, sizeof(double) * K);
          Somma hh = somma_apri(h, K);
          for (int j = 0; j < nx; j++) {
            if (!s->libero[j]) continue;
            double gi = GT[j * K + ia];
            if (gi != 0) somma_piu(&hh, gi * s->iW2[j], GT + j * K);
          }
          somma_chiudi(&hh);
          s->riga_ok[ia - k] = 1;
        }
        double* riga = HL + a * K;
        if (ia < k) for (int b = 0; b <= a; b++) riga[b] = Hf[ia * k + s->Lidx[b]];
        else { const double* h = s->Hr + (ia - k) * K; for (int b = 0; b <= a; b++) riga[b] = h[s->Lidx[b]]; }
        riga[a] += reg[ia];
      }
      memset(d, 0, sizeof(double) * K);
      if (cholesky_da(HL, nL, K, da)) {
        for (int a = 0; a < nL; a++) s->dL[a] = grad[s->Lidx[a]];
        cholesky_risolvi_ld(HL, nL, K, s->dL);
        for (int a = 0; a < nL; a++) d[s->Lidx[a]] = -s->dL[a];
        nLp = nL;
      } else {
        for (int a = 0; a < nL; a++) d[s->Lidx[a]] = -grad[s->Lidx[a]];
        nLp = 0;
      }
      memcpy(s->Lprec, s->Lidx, sizeof(int) * nL);
      int blocca = 0;
      for (int i = k; i < K; i++)
        if (s->Lm[i] && z[i] >= -1e-12 && d[i] > 0) { s->Lm[i] = 0; blocca = 1; }
      if (!blocca) break;
    }
    double a_max = INFINITY;
    for (int i = k; i < K; i++) {
      if (z[i] >= -1e-12 && d[i] > 0) d[i] = 0;
      if (d[i] > 0) { double t = -z[i] / d[i]; if (t < a_max) a_max = t; }
    }
    for (int j = 0; j < nx; j++) cd[j] = dot(GT + j * K, d, K);
    double gd = dot(grad, d, K), drd = 0;
    for (int i = 0; i < K; i++) drd += d[i] * reg[i] * d[i];
    double a = passo_esatto(s, c, cd, lo, hi, gd, drd, a_max);
    if (!isfinite(a) || a <= 0) break;
    for (int i = 0; i < K; i++) z[i] += a * d[i];
    for (int i = k; i < K; i++) if (z[i] > 0) z[i] = 0;
    axpy(c, a, cd, nx);
  }
  memcpy(x_out, s->x_min, sizeof(double) * nx);
  memcpy(s->lam, z, sizeof(double) * k);
  memcpy(s->z_prec, z + k, sizeof(double) * nc); memcpy(s->chiave_prec, s->chiave, sizeof(long) * nc); s->nc_prec = nc;
  s->lam_valido = 1;
  *scarto_out = scarto;
  return it + 1;
}

// Lo stesso problema risolto dal lato delle attivazioni (Joi 6.9.7). Parte dalle attivazioni di 10 ms fa e alterna due mosse che fanno solo scendere il costo:
// un'attivazione per volta (decide chi è al limite e chi è libero) e un passo di Newton su tutte quelle libere insieme (vicinanza esatta).
// Se il tempo finisce la risposta è comunque la migliore trovata, mai una a metà. Il minimo è unico: a regime è lo stesso di prima.
static int risolvi_misto(JoiMotore* s, int k, int nc, const double* y, const double* fcm, double* x, double tol_rel, int iters, double* scarto_out) {
  const JoiParametri* p = s->p;
  int nx = p->nx, K = k + nc;
  double w2 = 2 * p->w_trk, ws2 = 2 * p->w_scarto, *GT = s->GT, *e = s->Gx, *z = s->z, *d = s->xq, *Hf = s->Hf, *HL = s->HL, *t = s->dL, *Gd = s->dir, *u = s->grad, *hk = s->c;
  const double *W = p->W, *lo = s->lo, *hi = s->hi, *iW = s->iW2;
  int H_pronta = 0, it; double prima = INFINITY, scarto = 1;
  for (int j = 0; j < nx; j++) { x[j] = limita(s->x_prec[j], lo[j], hi[j]); hk[j] = 2 * W[j] + w2 * dot(GT + j * K, GT + j * K, k); }
  // e = G x − bersaglio  (contatti: forza prevista, che non deve essere negativa)
  for (int i = 0; i < k; i++) e[i] = -y[i]; for (int i = 0; i < nc; i++) e[k + i] = fcm[i];
  { Somma g = somma_apri(e, K); for (int j = 0; j < nx; j++) if (x[j] != 0) somma_piu(&g, x[j], GT + j * K); somma_chiudi(&g); }
  for (it = 0; it < iters; it++) {
    for (int giro = 0; giro < 2; giro++)
      for (int jj = 0; jj < nx; jj++) {
        int j = (it + giro) & 1 ? nx - 1 - jj : jj; const double* g = GT + j * K;
        double gr = 2 * W[j] * x[j] + w2 * dot(g, e, k), h = hk[j], gc = 0, hc = 0;
        for (int i = k; i < K; i++) { double b = e[i] < 0 ? 1 : 0; gc += b * g[i] * e[i]; hc += b * g[i] * g[i]; }
        gr += ws2 * gc; h += ws2 * hc;
        if ((x[j] <= lo[j] && gr >= 0) || (x[j] >= hi[j] && gr <= 0)) continue;
        double q = limita(x[j] - gr / h, lo[j], hi[j]) - x[j];
        if (fabs(q) < 1e-9) continue;
        for (int prova = 0; prova < 10; prova++) {              // spostandosi può violare altri contatti: il costo vero deve scendere
          double dc = q * (2 * W[j] * x[j] + w2 * dot(g, e, k)) + 0.5 * q * q * hk[j], db = 0;
          for (int i = k; i < K; i++) { double a = e[i] < 0 ? e[i] : 0, b = e[i] + q * g[i]; b = b < 0 ? b : 0; db += b * b - a * a; }
          if (dc + 0.5 * ws2 * db <= 0) break;
          q *= prova < 9 ? 0.4 : 0;
        }
        if (q != 0) { x[j] += q; axpy(e, q, g, K); }
      }
    double J = 0;
    for (int j = 0; j < nx; j++) J += W[j] * x[j] * x[j];
    for (int i = 0; i < k; i++) { z[i] = w2 * e[i]; J += 0.5 * w2 * e[i] * e[i]; }
    for (int i = k; i < K; i++) { z[i] = e[i] < 0 ? ws2 * e[i] : 0; if (e[i] < 0) J += 0.5 * ws2 * e[i] * e[i]; }
    scarto = (prima - J) / (J > 1e-12 ? J : 1e-12);             // quanto è sceso nell'ultimo giro
    prima = J;
#ifdef JOI_DIAGNOSI
    joi_diag[0] = J; joi_diag[1] = 0; for (int j = 0; j < nx; j++) joi_diag[1] += W[j] * x[j] * x[j]; joi_diag[2] = J - joi_diag[1]; joi_diag[3] = 0;
#endif
    if (scarto <= tol_rel) break;
    for (int j = 0; j < nx; j++) { double g = 2 * W[j] * x[j] + dot(GT + j * K, z, K); d[j] = g; s->libero[j] = !((x[j] <= lo[j] && g > 0) || (x[j] >= hi[j] && g < 0)); }
    // matrice ridotta alle righe: R + Σ_{libere} g gᵀ/2W; tutte le righe, poi se ne prendono solo quelle attive
    const double* g4[4]; double s4[4]; int n4 = 0;
    if (!H_pronta) {
      memset(Hf, 0, sizeof(double) * k * k); for (int i = 0; i < nc; i++) s->riga_ok[i] = 0;
      for (int j = 0; j < nx; j++) if (s->libero[j]) { g4[n4] = GT + j * K; s4[n4++] = iW[j]; if (n4 == 4) { aggiorna_H4(Hf, g4, s4, k); n4 = 0; } }
    } else for (int j = 0; j < nx; j++) {
      if (s->libero[j] == s->libero_prec[j]) continue;
      const double* g = GT + j * K; double sg = (s->libero[j] ? 1.0 : -1.0) * iW[j];
      g4[n4] = g; s4[n4++] = sg; if (n4 == 4) { aggiorna_H4(Hf, g4, s4, k); n4 = 0; }
      for (int i = 0; i < nc; i++) if (s->riga_ok[i] && g[k + i] != 0) axpy(s->Hr + i * K, sg * g[k + i], g, K);
    }
    for (int i = 0; i < n4; i++) aggiorna_H(Hf, g4[i], s4[i], k);
    H_pronta = 1; memcpy(s->libero_prec, s->libero, sizeof(int) * nx);
    int nL = 0; for (int i = 0; i < K; i++) if (i < k || z[i] < 0) s->Lidx[nL++] = i;
    for (int a = 0; a < nL; a++) {
      int ia = s->Lidx[a]; double* riga = HL + a * K;
      if (ia < k) for (int b = 0; b <= a; b++) riga[b] = Hf[ia * k + s->Lidx[b]];
      else {
        double* h = s->Hr + (ia - k) * K;
        if (!s->riga_ok[ia - k]) {
          memset(h, 0, sizeof(double) * K); Somma hh = somma_apri(h, K);
          for (int j = 0; j < nx; j++) if (s->libero[j]) { double gi = GT[j * K + ia]; if (gi != 0) somma_piu(&hh, gi * iW[j], GT + j * K); }
          somma_chiudi(&hh); s->riga_ok[ia - k] = 1;
        }
        for (int b = 0; b <= a; b++) riga[b] = h[s->Lidx[b]];
      }
      riga[a] += 1 / (ia < k ? w2 : ws2);
    }
    if (!cholesky_da(HL, nL, K, 0)) continue;
    // d = −D g + D Bᵀ (R + B D Bᵀ)⁻¹ B D g   con D = 1/2W, sulle attivazioni libere
    memset(Gd, 0, sizeof(double) * K);
    { Somma q = somma_apri(Gd, K); for (int j = 0; j < nx; j++) if (s->libero[j]) somma_piu(&q, d[j] * iW[j], GT + j * K); somma_chiudi(&q); }
    for (int a = 0; a < nL; a++) t[a] = Gd[s->Lidx[a]];
    cholesky_risolvi_ld(HL, nL, K, t);
    memset(u, 0, sizeof(double) * K); for (int a = 0; a < nL; a++) u[s->Lidx[a]] = t[a];
    for (int j = 0; j < nx; j++) d[j] = s->libero[j] ? iW[j] * (dot(GT + j * K, u, K) - d[j]) : 0;
    // passo intero, se il costo scende; altrimenti metà, un quarto…  (le attivazioni si fermano al loro limite)
    double passo = 1; double* xn = s->Lm_x;
    for (int prova = 0; prova < 7; prova++, passo *= 0.5) {
      memcpy(u, e, sizeof(double) * K); double Jn = 0;
      { Somma q = somma_apri(u, K); for (int j = 0; j < nx; j++) { double v = limita(x[j] + passo * d[j], lo[j], hi[j]); xn[j] = v; Jn += W[j] * v * v; if (v != x[j]) somma_piu(&q, v - x[j], GT + j * K); } somma_chiudi(&q); }
      for (int i = 0; i < k; i++) Jn += 0.5 * w2 * u[i] * u[i]; for (int i = k; i < K; i++) if (u[i] < 0) Jn += 0.5 * ws2 * u[i] * u[i];
      if (Jn < J) { memcpy(x, xn, sizeof(double) * nx); memcpy(e, u, sizeof(double) * K); break; }
    }
  }
  memcpy(s->x_prec, x, sizeof(double) * nx);
  *scarto_out = scarto;
  return it + 1;
}

static double costo_di(const JoiMotore* s, int k, int nc, const double* y, const double* fcm, const double* x, double* e) {
  const JoiParametri* p = s->p; int K = k + nc; double J = 0;
  for (int i = 0; i < k; i++) e[i] = -y[i]; for (int i = 0; i < nc; i++) e[k + i] = fcm[i];
  Somma g = somma_apri(e, K); for (int j = 0; j < p->nx; j++) { J += p->W[j] * x[j] * x[j]; if (x[j] != 0) somma_piu(&g, x[j], s->GT + j * K); } somma_chiudi(&g);
  for (int i = 0; i < k; i++) J += p->w_trk * e[i] * e[i]; for (int i = k; i < K; i++) if (e[i] < 0) J += p->w_scarto * e[i] * e[i];
  return J;
}
// Prima il duale, rapido quando il problema somiglia a quello di 10 ms fa. Se non arriva (un piede che tocca terra, una spinta) si riparte dalla migliore
// risposta che c'è (la sua o le attivazioni di prima) e la si migliora con il risolutore misto: il risultato è sempre utilizzabile e il tempo è limitato.
static int risolvi(JoiMotore* s, int k, int nc, const double* y, const double* fcm, double* x, int giri_duale, int giri_misto, double tol, double* scarto) {
  int nx = s->p->nx, it = risolvi_duale(s, k, nc, y, fcm, x, tol, giri_duale, scarto);
  if (*scarto > 10 * tol && giri_misto > 0) {
    double* prec = s->Lm_x; for (int j = 0; j < nx; j++) prec[j] = limita(s->x_prec[j], s->lo[j], s->hi[j]);
    if (costo_di(s, k, nc, y, fcm, x, s->Gx) < costo_di(s, k, nc, y, fcm, prec, s->Gx)) memcpy(s->x_prec, x, sizeof(double) * nx);
    double q; it += risolvi_misto(s, k, nc, y, fcm, x, 3e-3, giri_misto, &q); s->lam_valido = 0; s->non_finiti++;
  }
  memcpy(s->x_prec, x, sizeof(double) * nx);
  return it;
}

// ---------------------------------------------------------------------------------------------
// il passo del maestro (CMCVeloce.passo): restituisce in ctrl le eccitazioni volute (nu)

// X ← M⁻¹ X con X a righe per articolazione (nv × n): M = LᵀDL sparsa, tutte le colonne insieme
static void risolvi_M(const JoiMotore* s, const mjModel* m, const mjData* d, double* X, int n, const unsigned char* solo) {     // solo: le articolazioni da calcolare (con tutte quelle a monte)
  int nv = m->nv;
  for (int c = 0; c < n; c += JOI_FETTA) {
    int l = n - c < JOI_FETTA ? n - c : JOI_FETTA; double* Z = X + c;
    for (int j = nv - 1; j >= 0; j--) {               // x_j ← x_j − Σ L_ij x_i, su tutte le articolazioni i a valle
      if (solo && !solo[j]) continue;
      Somma z = somma_apri(Z + (size_t)j * n, l);
      for (int t = s->giu_adr[j]; t < s->giu_adr[j + 1]; t++) { int i = s->giu_i[t]; double v = d->qLD[s->giu_q[t]]; if (v != 0 && (!solo || solo[i])) somma_piu(&z, -v, Z + (size_t)i * n); }
      somma_chiudi(&z);
    }
    for (int i = 0; i < nv; i++) {
      if (solo && !solo[i]) continue;
      int a = m->M_rowadr[i], q = m->M_rownnz[i] - 1; double *xi = Z + (size_t)i * n, w = d->qLDiagInv[i];
      for (int k = 0; k < l; k++) xi[k] *= w;
      Somma z = somma_apri(xi, l);
      for (int t = 0; t < q; t++) if (d->qLD[a + t] != 0) somma_piu(&z, -d->qLD[a + t], Z + (size_t)m->M_colind[a + t] * n);
      somma_chiudi(&z);
    }
  }
}

// La presa dei piedi (Joi 6.9.8).  Il cono d'attrito a piramide dà a ogni direzione solo l'attrito che il risolutore le ha assegnato: sotto una spinta
// di lato costante un piede scivola piano anche molto sotto il limite.  Rialzandosi (e sui terreni) la fisica usa il cono ellittico, quello vero, e toglie
// lo scivolamento che resta; il calcolo dei muscoli continua a ragionare sugli spigoli della piramide.
int pv_presa = 5, pv_presa_m = 1; extern _Thread_local double joi_piramide, joi_duro; double pv_cede = 2, pv_duro = .25, pv_duro_t = 1;
static int presa(const JoiMotore* s) { return s->a_terra ? 5 : jt_attivo ? pv_presa : 0; }
static void suolo_vero(const JoiMotore* s, int si) { mjOption* o = &((mjModel*)s->m)->opt; int g = presa(s); o->noslip_tolerance = 1e-6; o->noslip_iterations = si ? g : pv_presa_m ? g : 0; o->cone = si && g ? mjCONE_ELLIPTIC : mjCONE_PYRAMIDAL; o->impratio = si && g ? 10 : 1; joi_piramide = !si && g ? pv_cede : 0; joi_duro = s->a_terra ? pv_duro_t : pv_duro; }      // il modello interno (piramidale) cede sotto il peso come la fisica (ellittica), con qualunque attrito
// di quale piede è il contatto della riga i (0 destro, 1 sinistro, -1 nessuno dei due)
static int piede_di(const JoiMotore* s, const mjData* d, int i) {
  if (d->efc_type[i] != mjCNSTR_CONTACT_PYRAMIDAL && (d->efc_type[i] != mjCNSTR_CONTACT_ELLIPTIC || i != d->contact[d->efc_id[i]].efc_address)) return -1;
  const mjContact* t = d->contact + d->efc_id[i];
  for (int g = 0; g < 2; g++) for (int q = 0; q < 4; q++) if (t->geom[g] >= 0 && s->m->geom_bodyid[t->geom[g]] == s->piede[q]) return q / 2;
  return -1;
}
// di quale arto (gamba destra, sinistra, braccio destro, sinistro) è un contatto col suolo: serve solo a chi vola
static int gamba_di(const JoiMotore* s, const mjContact* t) {
  const mjModel* m = s->m; if (t->geom[0] < 0 || t->geom[1] < 0) return -1; int a = m->geom_bodyid[t->geom[0]], b = m->geom_bodyid[t->geom[1]]; if (a && b) return -1;
  for (int u = a ? a : b; u > 0; u = m->body_parentid[u]) for (int l = 0; l < 4; l++) if (u == s->coscia[l]) return l;
  return -1;
}
void joi_carico(const JoiMotore* s, double c[2]) {
  const mjData* d = s->d; c[0] = c[1] = 0;
  for (int i = 0; i < d->nefc; i++) { int l = piede_di(s, d, i); if (l >= 0) c[l] += d->efc_force[i]; }
}
void joi_guida(JoiMotore* s, JoiGuida g, void* ctx) { s->guida = g; s->ctx = ctx; if (!g) memset(&s->ob, 0, sizeof(s->ob)); }

static int vincolo_attivo(const mjData* d, int i) {
  int t = d->efc_type[i];
  if (joi_stato_vecchio) return d->efc_state[i] != mjCNSTRSTATE_SATISFIED;
  return t == mjCNSTR_CONTACT_PYRAMIDAL || t == mjCNSTR_CONTACT_FRICTIONLESS || t == mjCNSTR_LIMIT_JOINT || t == mjCNSTR_LIMIT_TENDON
         ? d->efc_force[i] > 0 : d->efc_state[i] != mjCNSTRSTATE_SATISFIED;
}

// le forze volute, riga per riga, come combinazioni degli spigoli dei coni di contatto attivi
static int righe_forza(const JoiMotore* s, const mjData* d, int nc, double coeff[][256], double* voluta, double* peso) {
  const JoiObiettivi* o = &s->ob; const double* com = d->subtree_com; int n = 0, id[JOI_RIGHE_F];
  for (int r = 0; r < 3; r++) if (o->w_forza[r] > 0) { voluta[n] = o->forza[r]; peso[n] = o->w_forza[r]; id[n++] = r; }
  for (int r = 0; r < 3; r++) if (o->w_momento[r] > 0) { voluta[n] = o->momento[r]; peso[n] = o->w_momento[r]; id[n++] = 3 + r; }
  if (o->w_carico > 0) for (int r = 0; r < 2; r++) { voluta[n] = o->carico[r]; peso[n] = o->w_carico; id[n++] = 6 + r; }
  else for (int r = 0; r < 4; r++) if (o->vuoto[r] > 0) { voluta[n] = o->porta[r]; peso[n] = o->vuoto[r]; id[n++] = 12 + r; }
  if (o->w_pressione > 0) for (int r = 0; r < 4; r++) { voluta[n] = 0; peso[n] = o->w_pressione; id[n++] = 8 + r; }
  if (!n) return 0;
  // Il centro di pressione si può chiedere solo dentro l'appoggio che c'è: se il piede tocca con la sola punta, il punto voluto va sulla punta.
  double pr[4] = {o->pressione[0], o->pressione[1], o->pressione[2], o->pressione[3]};
  if (o->w_pressione > 0) for (int l = 0; l < 2; l++) {
    double P[64][2], x[2] = {0, 0}, *t = pr + 2 * l; int np = 0;
    for (int u = 0; u < nc && np < 64; u++) { int i = s->att[s->uni[u]]; if (piede_di(s, d, i) != l) continue; const mjContact* c = d->contact + d->efc_id[i];
      if (np && P[np - 1][0] == c->pos[0] && P[np - 1][1] == c->pos[1]) continue;
      P[np][0] = c->pos[0]; P[np++][1] = c->pos[1]; }
    if (!np) continue;
    for (int a = 0; a < np; a++) { x[0] += P[a][0] / np; x[1] += P[a][1] / np; }
    for (int g = 0; g < 40; g++) {                  // il punto dell'appoggio più vicino a quello chiesto (Frank–Wolfe)
      double gx = x[0] - t[0], gy = x[1] - t[1], m = INFINITY; int q = 0;
      for (int a = 0; a < np; a++) { double v = gx * P[a][0] + gy * P[a][1]; if (v < m) { m = v; q = a; } }
      double dx = P[q][0] - x[0], dy = P[q][1] - x[1], n2 = dx * dx + dy * dy, r = -(gx * dx + gy * dy);
      if (n2 < 1e-14 || r < 1e-10) break;
      r = limita(r / n2, 0, 1); x[0] += r * dx; x[1] += r * dy;
    }
    t[0] = x[0]; t[1] = x[1];
  }
  for (int u = 0; u < nc; u++) {
    int i = s->att[s->uni[u]]; double w[16] = {0};
    if (d->efc_type[i] == mjCNSTR_CONTACT_PYRAMIDAL) {
      const mjContact* t = d->contact + d->efc_id[i]; int e = i - t->efc_address, a = e / 2, l = piede_di(s, d, i);
      double sg = s->m->geom_bodyid[t->geom[0]] == 0 ? 1 : -1, mu = a < 2 ? (e % 2 ? -t->friction[a] : t->friction[a]) : 0, r[3];
      for (int x = 0; x < 3; x++) { w[x] = sg * (t->frame[x] + (a < 2 ? mu * t->frame[3 + 3 * a + x] : 0)); r[x] = t->pos[x] - com[x]; }
      if (s->m->geom_bodyid[t->geom[0]] && s->m->geom_bodyid[t->geom[1]]) w[0] = w[1] = w[2] = 0;       // due parti del corpo: la spinta totale è zero
      w[3] = r[1] * w[2] - r[2] * w[1]; w[4] = r[2] * w[0] - r[0] * w[2]; w[5] = r[0] * w[1] - r[1] * w[0];
      if (o->vuoto[0] > 0 || o->vuoto[1] > 0 || o->vuoto[2] > 0 || o->vuoto[3] > 0) { int v = gamba_di(s, t); if (v >= 0) w[12 + v] = w[2]; }
      if (l >= 0) { w[6 + l] = w[2]; for (int x = 0; x < 2; x++) w[8 + 2 * l + x] = w[2] * (t->pos[x] - pr[2 * l + x]) - (t->pos[2] - o->quota[l]) * w[x]; }
    }
    for (int r = 0; r < n; r++) coeff[r][u] = w[id[r]];
  }
  return n;
}

// Lavora sul corpo stesso (Joi 6.9.7): posizioni, velocità e vincoli calcolati qui valgono anche per il primo passo di fisica.
static void maestro_passo(JoiMotore* s, mjData* d, const double* q_rif, const double* qd_rif,
                          const double* qdd_rif, double* ctrl) {
  const mjModel* m = s->m;
  const JoiParametri* p = s->p;
  mjData* dl = d;
  int nv = m->nv, nx = p->nx, nm = p->nmus, ntrk = p->ntrk, sparsa = mj_isSparse(m);
  CRONO_INIZIO;
  suolo_vero(s, 0); mj_forward(m, dl); suolo_vero(s, 1);
  CRONO(0);
  // accelerazioni volute
  mj_differentiatePos(m, s->e, 1.0, dl->qpos, q_rif);
  for (int i = 0; i < nv; i++) s->qddst[i] = qdd_rif[i] + p->kv * (s->a_terra ? pv_kv : 1) * (qd_rif[i] - dl->qvel[i]) + p->kp * (s->a_terra ? pv_kp : 1) * s->e[i];
  // sensibilità: S = M⁻¹ − M⁻¹Jᵀ H⁻¹ J M⁻¹ (vincoli attivi), solo le righe inseguite
  int na = 0, nc = 0;
  // Joi 6.9.7: con le «isole» di MuJoCo 3.17 efc_state può dire «staccato» a un punto d'appoggio che porta peso: per i vincoli che possono
  // solo spingere (contatti, fine corsa) conta la forza vera.
  for (int i = 0; i < dl->nefc; i++) if (vincolo_attivo(dl, i)) na++;
  prepara_spazio(s, na);
  na = 0;
  for (int i = 0; i < dl->nefc; i++) if (vincolo_attivo(dl, i)) s->att[na++] = i;
  for (int a = 0; a < na; a++) {
    int t = dl->efc_type[s->att[a]];
    if (t == mjCNSTR_CONTACT_PYRAMIDAL || t == mjCNSTR_CONTACT_FRICTIONLESS || t == mjCNSTR_LIMIT_JOINT) s->uni[nc++] = a;
  }
  int primo_uni = nc ? s->uni[0] : na, ncp[3] = {nc, 0, 0};
  {                                                  // prima i contatti e i fine corsa del corpo, poi i fine corsa delle dita di ogni mano
    int k_ = 0, *o = (int*)s->tmp; memcpy(o, s->uni, sizeof(int) * nc); memset(ncp, 0, sizeof ncp);
    for (int c = 0; c < 3; c++) for (int u = 0; u < nc; u++) { int i = s->att[o[u]], q = dl->efc_type[i] == mjCNSTR_LIMIT_JOINT ? dito(m, m->jnt_dofadr[dl->efc_id[i]]) : 0; if (q == c) { s->uni[k_++] = o[u]; ncp[c]++; } }
  }
  for (int u = 0; u < nc; u++) {                    // chi è ogni vincolo: geometrie, quale dei loro contatti, quale spigolo del cono
    int i = s->att[s->uni[u]], c = dl->efc_id[i];
    if (dl->efc_type[i] == mjCNSTR_LIMIT_JOINT) { s->chiave[u] = -1 - c; continue; }
    const mjContact* t = dl->contact + c; int quale = 0;
    for (int b = c - 1; b >= 0 && dl->contact[b].geom[0] == t->geom[0] && dl->contact[b].geom[1] == t->geom[1]; b--) quale++;
    s->chiave[u] = (((long)t->geom[0] * 2048 + t->geom[1]) * 16 + quale) * 16 + (i - t->efc_address);
  }
  // R = M⁻¹ [ I inseguite | Jᵀ ], a righe per articolazione: (nv × (ntrk + na)).  Le colonne delle dita stanno a parte (Rd), solo dove servono
  int nr = s->nP + na, nd = ntrk - s->nP;
  double *R = s->R, *Rd = s->R + (size_t)nv * nr;
  memset(R, 0, sizeof(double) * (size_t)nv * (nr + nd));
  for (int rr = 0; rr < s->nP; rr++) R[(size_t)p->trk[rr] * nr + rr] = 1;
  for (int rr = s->nP; rr < ntrk; rr++) Rd[(size_t)p->trk[rr] * nd + rr - s->nP] = 1;
  for (int a = 0; a < na; a++) {
    int i = s->att[a];
    if (sparsa) for (int t = 0; t < dl->efc_J_rownnz[i]; t++) R[(size_t)dl->efc_J_colind[dl->efc_J_rowadr[i] + t] * nr + s->nP + a] = dl->efc_J[dl->efc_J_rowadr[i] + t];
    else for (int t = 0; t < nv; t++) R[(size_t)t * nr + s->nP + a] = dl->efc_J[(size_t)i * nv + t];
  }
  risolvi_M(s, m, dl, R, nr, NULL); if (nd) risolvi_M(s, m, dl, Rd, nd, s->mani);
  // H = J M⁻¹ Jᵀ + R (triangolo inferiore), con le righe di J sparse
  double* Hc = s->Hc;
  for (int a = 0; a < na; a++) {
    int i = s->att[a]; double* h = Hc + (size_t)a * na;
    memset(h, 0, sizeof(double) * na);
    Somma hh = somma_apri(h, a + 1);
    if (sparsa) for (int t = 0; t < dl->efc_J_rownnz[i]; t++) somma_piu(&hh, dl->efc_J[dl->efc_J_rowadr[i] + t], R + (size_t)dl->efc_J_colind[dl->efc_J_rowadr[i] + t] * nr + s->nP);
    else for (int t = 0; t < nv; t++) { double v = dl->efc_J[(size_t)i * nv + t]; if (v != 0) somma_piu(&hh, v, R + (size_t)t * nr + s->nP); }
    somma_chiudi(&hh);
    h[a] += dl->efc_R[i];
  }
  CRONO(1);
  int ok_h = na == 0 || cholesky_da(Hc, na, na, 0);
  // Y = L⁻¹ X (righe per vincolo), poi  L⁻ᵀ Y  solo per i vincoli unilaterali, che MuJoCo mette in fondo
  double* Y = s->X;
  for (int i = 0; i < nv; i++) { const double* r = R + (size_t)i * nr + s->nP; for (int a = 0; a < na; a++) Y[(size_t)a * nv + i] = r[a]; }
  if (ok_h) triangolo_giu(Hc, na, na, Y, nv);
  // muscoli: guadagno e bias lineari nell'attivazione
  for (int j = 0; j < nm; j++) {
    int a = p->mus[j];
    s->gm[j] = mju_muscleGain(dl->actuator_length[a], dl->actuator_velocity[a], m->actuator_lengthrange + 2 * a,
                              m->actuator_acc0[a], m->actuator_gainprm + a * mjNGAIN);
    s->bm[j] = mju_muscleBias(dl->actuator_length[a], m->actuator_lengthrange + 2 * a, m->actuator_acc0[a],
                              m->actuator_biasprm + a * mjNBIAS);
  }
  // dtau = Rm b − qfrc_actuator
  for (int i = 0; i < nv; i++) s->dtau[i] = -dl->qfrc_actuator[i];
  for (int j = 0; j < nm; j++) {
    int a = p->mus[j], adr = dl->moment_rowadr[a];
    for (int t = 0; t < dl->moment_rownnz[a]; t++) s->dtau[dl->moment_colind[adr + t]] += dl->actuator_moment[adr + t] * s->bm[j];
  }
  // limiti: attivazioni raggiungibili in 5 ms, residui e riserve in [-1, 1]
  for (int j = 0; j < nm; j++) s->tmp[j] = dl->act[s->actadr[j]];
  attivazioni_raggiungibili(s, s->tmp, s->lo, s->hi);
  if (s->tetto) for (int j = 0; j < nm; j++) { if (s->hi[j] > s->tetto[j]) s->hi[j] = s->tetto[j]; if (s->hi[j] < s->lo[j]) s->hi[j] = s->lo[j]; }
  for (int j = nm; j < nx; j++) { s->lo[j] = -1; s->hi[j] = 1; }
#ifdef JOI_DIAGNOSI
  if (joi_largo) for (int j = 0; j < nm; j++) { s->lo[j] = 0; s->hi[j] = 1; }
#endif
  double *x = s->x, scarto = 0; int it = 0;
  // ogni parte per conto suo: prima le mani (il resto del corpo come 10 ms fa), poi il corpo con quello che fanno le mani
  double* coppia = s->dtau;                          // dtau + Σ_j braccio_j guadagno_j x_j, con le x più recenti di ognuno
#define COPPIA(j, v) do { int a_ = s->xatt[j], adr_ = dl->moment_rowadr[a_]; double f_ = (v) * ((j) < nm ? s->gm[j] : 1.0); if (f_ != 0) for (int t_ = 0; t_ < dl->moment_rownnz[a_]; t_++) coppia[dl->moment_colind[adr_ + t_]] += dl->actuator_moment[adr_ + t_] * f_; } while (0)
  for (int j = 0; j < nx; j++) x[j] = limita(j < nm ? dl->act[s->actadr[j]] : x[j], s->lo[j], s->hi[j]);
  for (int j = 0; j < nx; j++) COPPIA(j, x[j]);
  // effetto di tutte le coppie di adesso sulle accelerazioni, S coppia: per le dita basta questo, senza scrivere tutta S
  double* sc_ = s->Sc; memcpy(s->coppia0, coppia, sizeof(double) * nv); mj_solveM(m, dl, sc_, coppia, 1);
  for (int a = 0; a < na; a++) { const double* h = Y + (size_t)a * nv; double t = dot(h, coppia, nv); if (t != 0) axpy(sc_, -t, h, nv); }
  // pesi d'inerzia delle righe
  for (int rr = 0; rr < ntrk; rr++) { int i = p->trk[rr]; s->wq[rr] = sqrt(dl->M[m->M_rowadr[i] + m->M_rownnz[i] - 1]); }
  double med = mediana(s->wq, ntrk, s->tmp);
  for (int rr = 0; rr < ntrk; rr++) {
    if (s->wq[rr] < 0.1 * med) s->wq[rr] = 0.1 * med;
    if (p->trk[rr] < 6) s->wq[rr] *= p->w_base;
    if (s->ob.peso) s->wq[rr] *= s->ob.peso[p->trk[rr]];
  }
  // SD (nv × K): [ (Minv[trk] − Σ_a Y[a][trk] Y[a]) wq | −(L⁻ᵀ Y)[uni] ], a blocchi: corpo [inseguite | forze del PMC | contatti], mano destra [inseguite | fine corsa], mano sinistra
  // Joi 6.9.7: righe per le forze volute dal PMC, combinazioni delle forze di contatto:  riga r = Σ_u coeff[r][u] f_u
  double coeff[JOI_RIGHE_F][256], voluta[JOI_RIGHE_F], peso_f[JOI_RIGHE_F]; int nf = ncp[0] && ncp[0] <= 256 ? righe_forza(s, dl, ncp[0], coeff, voluta, peso_f) : 0;
  int nP = s->nP, kk[3] = {nP + nf, s->nM[0], s->nM[1]}, KK[3], col[3], K = 0, trk0[3] = {0, nP, nP + s->nM[0]}, uni0[3] = {0, ncp[0], ncp[0] + ncp[1]};
  for (int c = 0; c < 3; c++) { KK[c] = kk[c] + ncp[c]; col[c] = K; K += KK[c]; prepara_spazio(s->parte[c], ncp[c]); }
  double* SD = s->SD;
  // Yt: righe di Y alle articolazioni inseguite, raccolte in un blocco contiguo (na × ntrk)
  double* Yt = s->GT;
  for (int a = 0; a < na; a++) for (int rr = 0; rr < ntrk; rr++) Yt[(size_t)a * ntrk + rr] = Y[(size_t)a * nv + p->trk[rr]];
  double *riga_ = s->tmp, *Yi = s->HL; trasponi(Y, na, nv, Yi);
  for (int i = 0; i < nv; i++) {
    double* sd = SD + (size_t)i * K;
    memcpy(riga_, R + (size_t)i * nr, sizeof(double) * nP);
    int fin = s->tocca[1][i] ? ntrk : s->tocca[0][i] ? nP + s->nM[0] : nP;      // le righe delle dita solo dove le loro muscolature arrivano
    if (fin > nP) memcpy(riga_ + nP, Rd + (size_t)i * nd, sizeof(double) * nd);
    Somma q = somma_apri(riga_, fin);
    const double* yi = Yi + (size_t)i * na; for (int a = 0; a < na; a++) if (yi[a] != 0) somma_piu(&q, -yi[a], Yt + (size_t)a * ntrk);
    somma_chiudi(&q);
    for (int rr = 0; rr < nP; rr++) sd[rr] = riga_[rr] * s->wq[rr];
    for (int c = 1; c < 3; c++) if (s->tocca[c - 1][i]) for (int rr = 0; rr < s->nM[c - 1]; rr++) sd[col[c] + rr] = riga_[trk0[c] + rr] * s->wq[trk0[c] + rr];
  }
  if (nc) {
    if (ok_h) triangolo_su(Hc, na, na, Y, nv, primo_uni);
    for (int c = 0; c < 3; c++) for (int u = 0; u < ncp[c]; u++) {
      int g = uni0[c] + u; s->f0[g] = dl->efc_force[s->att[s->uni[g]]];
      const double* h = Y + (size_t)s->uni[g] * nv;
      for (int i = 0; i < nv; i++) SD[(size_t)i * K + col[c] + kk[c] + u] = -h[i];
    }
    if (nf) for (int i = 0; i < nv; i++) { double* sd = SD + (size_t)i * K; for (int r = 0; r < nf; r++) sd[nP + r] = peso_f[r] * dot(coeff[r], sd + kk[0], ncp[0]); }
  }
  CRONO(2);
  for (int ord = 0; ord < 3; ord++) {
    int c = (ord + 1) % 3, *qu = s->quali[c], n = s->parte[c]->p->nx, Kc = KK[c]; JoiMotore* z = s->parte[c]; if (!z->x_prec) continue;
    for (int i = 0; i < n; i++) { int j = qu[i]; COPPIA(j, -x[j]); z->lo[i] = s->lo[j]; z->hi[i] = s->hi[j];
      // G per colonne: [A[:, j]; D_c[:, j]], con B sparsa (bracci di leva; quelli nulli sono zero esatto)
      double* g = z->GT + (size_t)i * Kc; memset(g, 0, sizeof(double) * Kc); int a = s->xatt[j], adr = dl->moment_rowadr[a]; double scala = j < nm ? s->gm[j] : 1.0; Somma q = somma_apri(g, Kc);
      for (int t = 0; t < dl->moment_rownnz[a]; t++) { double v = dl->actuator_moment[adr + t] * scala; if (v != 0) somma_piu(&q, v, SD + (size_t)dl->moment_colind[adr + t] * K + col[c]); } somma_chiudi(&q); }
    // y = (q̈* − q̈0 − S coppia) wq;   f_c = f0 + Df coppia
    double* t6 = s->tmp;
    if (!c) { memset(t6, 0, sizeof(double) * Kc); Somma q = somma_apri(t6, Kc); for (int i = 0; i < nv; i++) if (coppia[i] != 0) somma_piu(&q, coppia[i], SD + (size_t)i * K); somma_chiudi(&q); }
    else {                                           // tutto il corpo meno questa mano
      for (int i = 0; i < s->nM[c - 1]; i++) t6[i] = sc_[p->trk[trk0[c] + i]] * s->wq[trk0[c] + i];
      for (int u = 0; u < ncp[c]; u++) t6[kk[c] + u] = -dot(Y + (size_t)s->uni[uni0[c] + u] * nv, s->coppia0, nv);
      for (int i = 0; i < n; i++) if (x[qu[i]] != 0) axpy(t6, -x[qu[i]], z->GT + (size_t)i * Kc, Kc);
    }
    for (int i = 0; i < (c ? s->nM[c - 1] : nP); i++) { int rr = trk0[c] + i; z->y[i] = (s->qddst[p->trk[rr]] - dl->qacc[p->trk[rr]]) * s->wq[rr] - t6[i]; }
    for (int u = 0; u < ncp[c]; u++) { z->fcm[u] = s->f0[uni0[c] + u] + t6[kk[c] + u]; z->chiave[u] = s->chiave[uni0[c] + u]; }
    if (!c) for (int r = 0; r < nf; r++) z->y[nP + r] = (voluta[r] - dot(coeff[r], z->fcm, ncp[0])) * peso_f[r];
    if (!c) CRONO(3);
#ifdef JOI_DIAGNOSI
    double sc; int giri = risolvi(z, kk[c], ncp[c], z->y, z->fcm, z->x, joi_giri, joi_misto, joi_tol, &sc);
    for (int i = 0; i < kk[c]; i++) { double t = 0; for (int j = 0; j < n; j++) t += z->GT[(size_t)j * Kc + i] * z->x[j]; double man = t - z->y[i]; if (!c && i >= nP) { joi_forza[i - nP] = voluta[i - nP]; joi_forza[12 + i - nP] = voluta[i - nP] + man / peso_f[i - nP]; } else { int rr = trk0[c] + i; joi_voluta[rr] = s->qddst[p->trk[rr]]; joi_wq[rr] = s->wq[rr]; joi_prevista[rr] = joi_voluta[rr] + man / s->wq[rr]; } }
    if (!c) { joi_diag[4] = giri; joi_diag[5] = sc; }
#else
    double sc; int giri = risolvi(z, kk[c], ncp[c], z->y, z->fcm, z->x, c ? 12 : s->a_terra ? pv_giri : jt_attivo ? 80 : 60, c ? 2 : s->a_terra ? pv_misto : jt_attivo ? 20 : 6, c || !s->a_terra ? 1e-4 : pv_tol, &sc);      // su un terreno i casi difficili sono la regola
#endif
    if (!c) { it = giri; scarto = sc; s->non_finiti = z->non_finiti; }
    for (int i = 0; i < n; i++) { x[qu[i]] = z->x[i]; COPPIA(qu[i], z->x[i]); }
  }
#undef COPPIA
  CRONO(4);
  s->passi_qp++; s->iterazioni_qp += it;
  if (scarto > s->scarto_max) s->scarto_max = scarto;
  memset(ctrl, 0, sizeof(double) * m->nu);
  for (int j = 0; j < nm; j++) {
    ctrl[p->mus[j]] = eccitazione_muscolo(s, j, dl->act[s->actadr[j]], x[j]);
    s->ultimo_a[j] = x[j];
  }
  for (int j = nm; j < nx; j++) ctrl[s->xatt[j]] = x[j];
}

// come cmc.inizializza: attivazioni iniziali coerenti con lo stato
static void inizializza(JoiMotore* s, const JoiEpisodio* e, double* ctrl) {
  const mjModel* m = s->m;
  mjData* d = s->d;
  double *q = NUOVO(double, m->nq), *qd = NUOVO(double, m->nv), *qdd = NUOVO(double, m->nv);
  joi_riferimento(e, 0.0, q, qd, qdd);
  for (int it = 0; it < 6; it++) {
    maestro_passo(s, d, q, qd, qdd, ctrl);
    for (int j = 0; j < s->p->nmus; j++) d->act[s->actadr[j]] = s->ultimo_a[j];
    memcpy(d->ctrl, ctrl, sizeof(double) * m->nu);
    for (int j = 0; j < s->p->nmus; j++) d->ctrl[s->p->mus[j]] = s->ultimo_a[j];
  }
  mj_forward(m, d);
  free(q); free(qd); free(qdd);
}

// un episodio a passi di 10 ms: joi_avvia, poi joi_passo finché restituisce 0, poi joi_esito.
// joi_prova è esattamente questa sequenza (stesse operazioni nello stesso ordine).
int joi_avvia(JoiMotore* s, const JoiEpisodio* e) {
  const mjModel* m = s->m;
  mjData* d = s->d;
  int nv = m->nv;
  if (!s->rq) {
    s->rq = NUOVO(double, m->nq); s->rqd = NUOVO(double, nv); s->rqdd = NUOVO(double, nv);
    s->rctrl = NUOVO(double, m->nu); s->ru = NUOVO(double, s->p->nmus); s->rerr = NUOVO(double, nv);
  }
  s->ep = e; s->caduta = 0; s->a_terra = 0; s->somma_err2 = 0; s->passi = 0;
  memset(s->rctrl, 0, sizeof(double) * m->nu);
  mj_resetData(m, d);
  joi_riferimento(e, 0.0, s->rq, s->rqd, NULL);
  memcpy(d->qpos, s->rq, sizeof(double) * m->nq);
  memcpy(d->qvel, s->rqd, sizeof(double) * nv);
  mj_forward(m, d);
  for (int c = 0; c < 3; c++) { JoiMotore* z = s->parte[c]; z->lam_valido = 0; z->nc_prec = 0; memset(z->x_prec, 0, sizeof(double) * z->p->nx); }
  memset(s->x, 0, sizeof(double) * s->p->nx); s->passi_qp = 0; s->iterazioni_qp = 0; s->scarto_max = 0; s->ha_rif = 0;
  s->t_maestro = s->t_riflessi = s->t_fisica = 0;
  inizializza(s, e, s->rctrl);
  riflessi_azzera(s); riflessi_osserva(s, d);
  s->t_inizio = joi_orologio();
  return 1;
}

int joi_passo(JoiMotore* s) {
  const mjModel* m = s->m;
  const JoiParametri* p = s->p;
  const JoiEpisodio* e = s->ep;
  mjData* d = s->d;
  int nm = p->nmus;
  double *q = s->rq, *qd = s->rqd, *qdd = s->rqdd, *ctrl = s->rctrl, *u = s->ru, *err = s->rerr;
  const double fine = e->durata > 0 ? e->durata : p->durata;
  if (s->caduta || !(d->time < fine - 1e-9)) return 0;
  // comando: riflesso del momento, poi il maestro
  double t0 = joi_orologio();
  if (s->guida) s->guida(s->ctx, d->time, q, qd, NULL, NULL); else joi_riferimento(e, d->time, q, qd, NULL);
  riflessi_riferimento(s, q, qd);
  const double* r0 = riflessi_eccitazione(s);
  for (int j = 0; j < nm; j++) u[j] = r0[j];          // il riflesso del momento, da togliere
  double t1 = joi_orologio();
  s->t_riflessi += t1 - t0;
  if (s->guida) s->guida(s->ctx, d->time + p->dt, q, qd, qdd, &s->ob); else joi_riferimento(e, d->time + p->dt, q, qd, qdd);
  maestro_passo(s, d, q, qd, qdd, ctrl);
  for (int j = 0; j < nm; j++) u[j] = limita(ctrl[p->mus[j]] - u[j], 0.0, 1.0);
  double t2 = joi_orologio();
  s->t_maestro += t2 - t1;
  // 10 ms di fisica: il midollo aggiunge il riflesso ad ogni passo
  memset(d->ctrl, 0, sizeof(double) * m->nu);
  for (int k = 0; k < p->passi_fisica; k++) {
    if (e->spinta) {
      int attiva = e->t0 <= d->time && d->time < e->t0 + e->dur;
      for (int c = 0; c < 3; c++) d->xfrc_applied[6 * p->torso + c] = attiva ? e->f[c] : 0.0;
    }
    const double* rf = riflessi_eccitazione(s);
    for (int j = 0; j < nm; j++) d->ctrl[p->mus[j]] = limita(u[j] + rf[j], 0.0, s->tetto ? s->tetto[j] : 1.0);
    if (k == 0 && !presa(s)) { mj_forwardSkip(m, d, mjSTAGE_VEL, 1); mj_checkAcc(m, d); mj_Euler(m, d); }     // Joi 6.9.7: posizioni e velocità sono quelle appena usate dal maestro
    else mj_step(m, d);
    riflessi_osserva(s, d);
  }
  s->t_fisica += joi_orologio() - t2;
  s->passi++;
  if (!s->guida) joi_riferimento(e, d->time, q, NULL, NULL);      // con la guida q è già quello di adesso
  mj_differentiatePos(m, err, 1.0, d->qpos, q);
  double se = 0;
  for (int rr = 6; rr < p->ntrk; rr++) se += err[p->trk[rr]] * err[p->trk[rr]];
  s->somma_err2 += se / (p->ntrk - 6);
  int nan = 0;
  for (int i = 0; i < m->nq; i++) if (isnan(d->qpos[i])) nan = 1;
  if (!s->a_terra && d->xpos[3 * p->pelvi + 2] - (jt_attivo ? jt_media(d->xpos[3 * p->pelvi], d->xpos[3 * p->pelvi + 1], .3, NULL) : 0) < p->h_caduta || nan) { s->caduta = 1; return 0; }
  return d->time < fine - 1e-9;
}

JoiEsito joi_esito(const JoiMotore* s) {
  JoiEsito r;
  memset(&r, 0, sizeof(r));
  int passi = s->passi > 0 ? s->passi : 1;
  double parete = joi_orologio() - s->t_inizio;
  r.caduta = s->caduta;
  r.durata = s->d->time;
  r.errore_rms_gradi = sqrt(s->somma_err2 / passi) * 180.0 / M_PI;
  r.ms_maestro = 1e3 * s->t_maestro / passi;
  r.ms_riflessi = 1e3 * s->t_riflessi / passi;
  r.ms_fisica = 1e3 * s->t_fisica / passi;
  r.ms_totale = 1e3 * parete / passi;
  r.tempo_reale = 10.0 / r.ms_totale;
  r.iterazioni_medie = (double)s->iterazioni_qp / (s->passi_qp ? s->passi_qp : 1);
  r.scarto_max = s->scarto_max;
  r.passi = s->passi;
  return r;
}

mjData* joi_dati(JoiMotore* s) { return s->d; }
// --- Joi 6.9.8: istantanee (servono a provare un movimento prima di farlo, e a tornare indietro)
typedef struct { char* b; size_t n; int verso; } Nastro;      // verso: 0 conta, 1 scrive, 2 legge
static void nastro(Nastro* t, void* v, size_t n) { if (t->verso == 1) memcpy(t->b + t->n, v, n); else if (t->verso == 2) memcpy(v, t->b + t->n, n); t->n += n; }
static void memoria(JoiMotore* s, Nastro* t) {
  const mjModel* m = s->m; const JoiParametri* p = s->p; int nm = p->nmus; const int sig = mjSTATE_INTEGRATION;
  int ns = mj_stateSize(m, sig); if (t->verso == 1) mj_getState(m, s->d, (mjtNum*)(t->b + t->n), sig); else if (t->verso == 2) mj_setState(m, s->d, (const mjtNum*)(t->b + t->n), sig); t->n += sizeof(mjtNum) * ns;
#define NA(v, n) nastro(t, v, sizeof(*(v)) * (size_t)(n))
  NA(s->coda_l, s->coda_cap * nm); NA(s->coda_v, s->coda_cap * nm); NA(&s->coda_n, 1); NA(&s->coda_testa, 1); NA(s->l_ref, nm); NA(s->v_ref, nm); NA(s->riflesso, nm); NA(&s->ha_rif, 1);
  NA(s->x, p->nx); NA(s->ultimo_a, nm); NA(s->rctrl, m->nu); NA(s->ru, nm); NA(s->rq, m->nq); NA(s->rqd, m->nv); NA(s->rqdd, m->nv); NA(&s->caduta, 1); NA(&s->a_terra, 1); NA(&s->ob, 1); NA(&s->passi, 1);
  for (int c = 0; c < 3; c++) { JoiMotore* z = s->parte[c]; int n = z->p->nx, K = 400; if (z->cap_K < K) prepara_spazio(z, K); if (t->verso == 1) for (int i = z->nc_prec; i < K; i++) { z->z_prec[i] = 0; z->chiave_prec[i] = 0; }
    NA(&z->lam_valido, 1); NA(&z->nc_prec, 1); NA(&z->primale, 1); NA(z->lam, z->p->ntrk + JOI_RIGHE_F); NA(z->x_prec, n); NA(z->Lm_x, n); NA(z->x, n); NA(z->libero, n); NA(z->libero_prec, n); NA(z->z_prec, K); NA(z->chiave_prec, K); }
#undef NA
}
void joi_ripristina(JoiMotore* s, const void* b) { Nastro t = {(char*)b, 0, 2}; memoria(s, &t); suolo_vero(s, 1); mj_forward(s->m, s->d); mj_setState(s->m, s->d, (const mjtNum*)b, mjSTATE_INTEGRATION); }
size_t joi_istantanea(JoiMotore* s, void* b) { Nastro t = {(char*)b, 0, b ? 1 : 0}; memoria(s, &t); if (b) joi_ripristina(s, b); return t.n; }
void joi_riparti(JoiMotore* s, const double* qpos, const double* qvel, const double* act) {
  const mjModel* m = s->m; mjData* d = s->d; double t_ = d->time; mj_resetData(m, d); d->time = t_; memcpy(d->qpos, qpos, sizeof(double) * m->nq); memcpy(d->qvel, qvel, sizeof(double) * m->nv); memcpy(d->act, act, sizeof(double) * m->na); mj_forward(m, d);
  const int nm = s->p->nmus;
#define ZE(v, n) memset(v, 0, sizeof(*(v)) * (size_t)(n))
  for (int c = 0; c < 3; c++) { JoiMotore* z = s->parte[c]; int n = z->p->nx; z->lam_valido = z->nc_prec = z->primale = 0; ZE(z->lam, z->p->ntrk + JOI_RIGHE_F); ZE(z->x_prec, n); ZE(z->Lm_x, n); ZE(z->x, n); ZE(z->libero, n); ZE(z->libero_prec, n); }
  ZE(s->x, s->p->nx); ZE(s->ultimo_a, nm); ZE(s->rctrl, m->nu); ZE(s->ru, nm); ZE(s->rq, m->nq); ZE(s->rqd, m->nv); ZE(s->rqdd, m->nv); ZE(s->l_ref, nm); ZE(s->v_ref, nm); ZE(s->riflesso, nm); ZE(s->coda_l, s->coda_cap * nm); ZE(s->coda_v, s->coda_cap * nm); ZE(&s->ob, 1); s->passi = 0;
#undef ZE
  s->ha_rif = 0; s->caduta = 0; riflessi_azzera(s); riflessi_osserva(s, d);
}
// l'attrito del simulatore è morbido: sotto una spinta di lato che dura, il piede striscia di centimetri al secondo.  Nel cammino in piano non si vede; da terra e sui pendii sì, e allora si aggiunge il risolutore senza strisciamento (MuJoCo, noslip)
void joi_a_terra(JoiMotore* s, int si) { if (getenv("PV_M")) pv_presa_m = atoi(getenv("PV_M")); if (getenv("DUROT")) pv_duro_t = atof(getenv("DUROT")); s->a_terra = si; suolo_vero(s, 1); if (si) s->caduta = 0; }
void joi_tetto(JoiMotore* s, const double* tetto) { s->tetto = tetto; }

JoiEsito joi_prova(JoiMotore* s, const JoiEpisodio* e) {
  joi_avvia(s, e);
  while (joi_passo(s)) {}
  return joi_esito(s);
}
#ifdef JOI_DIAGNOSI
void joi_motore_limiti(JoiMotore* s, double* lo, double* hi, double* a) { memcpy(lo, s->lo, 8 * s->p->nmus); memcpy(hi, s->hi, 8 * s->p->nmus); memcpy(a, s->ultimo_a, 8 * s->p->nmus); }
#endif
