// Joi MATRIX — il sistema motorio di Joi in C. Vedi joi_motore.h.
//
// Il maestro risolve ogni 10 ms
//     min  xᵀWx + w‖Ax − y‖² + w_s‖max(0, −f_c − D_c x)‖²     con  lo ≤ x ≤ hi
// passando per il duale (77 + n_contatti variabili): x(z) = clip(−Gᵀz / 2W, lo, hi), G = [A; D_c].
// Newton proiettato con ricerca del passo esatta; la matrice di Newton H = Σ_{j libere} g_j g_jᵀ / 2W_j
// si aggiorna solo per le attivazioni che entrano o escono dai limiti.
// Le matrici A e D_c si costruiscono sfruttando la sparsità dei bracci di leva dei muscoli.
#include "joi_motore.h"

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

// ---------------------------------------------------------------------------------------------
// algebra densa minima (row-major)

// Cholesky in loco (triangolare inferiore, righe di passo ld), dalle righe `da` in poi: le righe
// precedenti devono contenere già il fattore. 0 se la matrice non è definita positiva.
static int cholesky_da(double* A, int n, int ld, int da) {
  for (int j = da; j < n; j++) {
    double* Aj = A + j * ld;
    for (int k = 0; k < j; k++) {          // riga j di L: L[j][k] = (A[j][k] − Σ L[j][<k] L[k][<k]) / L[k][k]
      const double* Ak = A + k * ld;
      double t = Aj[k];
      for (int q = 0; q < k; q++) t -= Aj[q] * Ak[q];
      Aj[k] = t / Ak[k];
    }
    double s = Aj[j];
    for (int q = 0; q < j; q++) s -= Aj[q] * Aj[q];
    if (!(s > 0)) return 0;
    Aj[j] = sqrt(s);
  }
  return 1;
}

static int cholesky(double* A, int n) { return cholesky_da(A, n, n, 0); }

// risolve L Lᵀ x = b in loco
static void cholesky_risolvi_ld(const double* L, int n, int ld, double* b) {
  for (int i = 0; i < n; i++) {
    const double* Li = L + i * ld;
    double s = b[i];
    for (int k = 0; k < i; k++) s -= Li[k] * b[k];
    b[i] = s / Li[i];
  }
  for (int i = n - 1; i >= 0; i--) {
    double s = b[i];
    for (int k = i + 1; k < n; k++) s -= L[k * ld + i] * b[k];
    b[i] = s / L[i * ld + i];
  }
}

static double dot(const double* a, const double* b, int n) {
  double s = 0;
  for (int i = 0; i < n; i++) s += a[i] * b[i];
  return s;
}

static void axpy(double* y, double a, const double* x, int n) {
  for (int i = 0; i < n; i++) y[i] += a * x[i];
}

static int confronta_double(const void* a, const void* b) {
  double x = *(const double*)a, y = *(const double*)b;
  return (x > y) - (x < y);
}

static double mediana(const double* v, int n, double* tmp) {
  memcpy(tmp, v, sizeof(double) * n);
  qsort(tmp, (size_t)n, sizeof(double), confronta_double);
  return n % 2 ? tmp[n / 2] : 0.5 * (tmp[n / 2 - 1] + tmp[n / 2]);
}

static double limita(double x, double a, double b) { return x < a ? a : (x > b ? b : x); }

// ---------------------------------------------------------------------------------------------
// il motore

typedef struct { double pos, dl; } Evento;

static int confronta_evento(const void* a, const void* b) {
  double x = ((const Evento*)a)->pos, y = ((const Evento*)b)->pos;
  return (x > y) - (x < y);
}

struct JoiMotore {
  const mjModel* m;
  const JoiParametri* p;
  mjData *d, *dl, *dr;          // corpo, copia per la linearizzazione, posa di riferimento dei riflessi
  int* xatt;                    // attuatore di ogni variabile del maestro (muscoli, residui, riserve)
  int* actadr;                  // indirizzo dell'attivazione di ogni muscolo
  // riflessi
  double *coda_l, *coda_v;      // fusi neuromuscolari negli ultimi n_rit+1 passi
  int coda_cap, coda_n, coda_testa;
  double *l_ref, *v_ref, *riflesso;
  int ha_rif;
  // maestro
  double *lam;                  // duale delle accelerazioni del passo precedente (partenza a caldo)
  int lam_valido;
  double *ultimo_a;
  long passi_qp, iterazioni_qp;
  double scarto_max;
  // spazio di lavoro
  int cap_K;                    // dimensione allocata per i vincoli attivi
  double *Minv, *X, *Hc, *HJM, *StT, *DfT, *f0, *GT, *r, *reg, *z, *c, *cd, *xq, *Gx, *grad, *dir;
  double *Hf, *Hr, *HL, *dL, *W2, *lo, *hi, *wq, *tmp, *dtau, *qddst, *e, *Mf, *gm, *bm;
  int *att, *uni, *libero, *libero_prec, *Lm, *Lidx, *Lprec, *riga_ok;
  int *jnz, *jnz_n;
  Evento* ev;
  double t_maestro, t_riflessi, t_fisica;
  // episodio in corso (joi_avvia / joi_passo)
  const JoiEpisodio* ep;
  double *rq, *rqd, *rqdd, *rctrl, *ru, *rerr, somma_err2, t_inizio;
  int passi, caduta;
  const double* tetto;          // Joi 6.9.5: attivazione massima di ogni muscolo (NULL = nessun limite: motore di sempre)
};

static void prepara_spazio(JoiMotore* s, int K) {
  if (K <= s->cap_K) return;
  const JoiParametri* p = s->p;
  int nv = p->nv, nx = p->nx;
  s->cap_K = K + 64;
  K = s->cap_K;
#define RIALLOCA(v, n) do { free(s->v); s->v = NUOVO(double, (n)); } while (0)
  RIALLOCA(X, K * nv); RIALLOCA(Hc, K * K); RIALLOCA(HJM, K * nv); RIALLOCA(DfT, nv * K);
  RIALLOCA(f0, K); RIALLOCA(GT, nx * (p->ntrk + K)); RIALLOCA(r, p->ntrk + K);
  RIALLOCA(reg, p->ntrk + K); RIALLOCA(z, p->ntrk + K); RIALLOCA(Gx, p->ntrk + K);
  RIALLOCA(grad, p->ntrk + K); RIALLOCA(dir, p->ntrk + K);
  RIALLOCA(Hf, p->ntrk * p->ntrk); RIALLOCA(Hr, K * (p->ntrk + K)); RIALLOCA(HL, (p->ntrk + K) * (p->ntrk + K));
  RIALLOCA(dL, p->ntrk + K);
#undef RIALLOCA
  free(s->att); s->att = NUOVO(int, K);
  free(s->uni); s->uni = NUOVO(int, K);
  free(s->Lm); s->Lm = NUOVO(int, p->ntrk + K);
  free(s->Lidx); s->Lidx = NUOVO(int, p->ntrk + K);
  free(s->Lprec); s->Lprec = NUOVO(int, p->ntrk + K);
  free(s->riga_ok); s->riga_ok = NUOVO(int, K);
  free(s->jnz); s->jnz = NUOVO(int, K * nv);
  free(s->jnz_n); s->jnz_n = NUOVO(int, K);
}

JoiMotore* joi_motore_crea(const mjModel* m, const JoiParametri* p) {
  JoiMotore* s = NUOVO(JoiMotore, 1);
  s->m = m; s->p = p;
  s->d = mj_makeData(m); s->dl = mj_makeData(m); s->dr = mj_makeData(m);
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
  s->lam = NUOVO(double, p->ntrk); s->ultimo_a = NUOVO(double, nm);
  s->Minv = NUOVO(double, p->ntrk * nv); s->StT = NUOVO(double, nv * p->ntrk);
  s->c = NUOVO(double, nx); s->cd = NUOVO(double, nx); s->xq = NUOVO(double, nx);
  s->W2 = NUOVO(double, nx); s->lo = NUOVO(double, nx); s->hi = NUOVO(double, nx);
  s->wq = NUOVO(double, p->ntrk); s->tmp = NUOVO(double, nv > nx ? nv : nx);
  s->dtau = NUOVO(double, nv); s->qddst = NUOVO(double, nv); s->e = NUOVO(double, nv);
  s->Mf = NUOVO(double, nv * nv); s->gm = NUOVO(double, nm); s->bm = NUOVO(double, nm);
  s->libero = NUOVO(int, nx); s->libero_prec = NUOVO(int, nx);
  s->ev = NUOVO(Evento, 2 * nx);
  for (int j = 0; j < nx; j++) s->W2[j] = 2 * p->W[j];
  prepara_spazio(s, 128);
  return s;
}

void joi_motore_libera(JoiMotore* s) {
  mj_deleteData(s->d); mj_deleteData(s->dl); mj_deleteData(s->dr);
  void* v[] = {s->xatt, s->actadr, s->coda_l, s->coda_v, s->l_ref, s->v_ref, s->riflesso, s->lam,
               s->ultimo_a, s->Minv, s->X, s->Hc, s->HJM, s->StT, s->DfT, s->f0, s->GT, s->r, s->reg,
               s->z, s->c, s->cd, s->xq, s->Gx, s->grad, s->dir, s->Hf, s->Hr, s->HL, s->dL, s->W2, s->lo,
               s->hi, s->wq, s->tmp, s->dtau, s->qddst, s->e, s->Mf, s->gm, s->bm, s->att, s->uni,
               s->libero, s->libero_prec, s->Lm, s->Lidx, s->Lprec, s->riga_ok, s->jnz, s->jnz_n, s->ev,
               s->rq, s->rqd, s->rqdd, s->rctrl, s->ru, s->rerr};
  for (size_t i = 0; i < sizeof(v) / sizeof(v[0]); i++) free(v[i]);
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
    double r = s->p->k_l * (l[j] - s->l_ref[j]) / s->p->L0[j] + s->p->k_v * (v[j] - s->v_ref[j]) / s->p->L0[j];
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

static double passo_esatto(JoiMotore* s, const double* c0, const double* cd, const double* lo,
                           const double* hi, double dphi0, double curv_reg, double a_max) {
  int nx = s->p->nx, ne = 0;
  const double* W2 = s->W2;
  double pend0 = curv_reg;
  for (int j = 0; j < nx; j++) {
    if (cd[j] == 0) continue;
    double sj = cd[j] * cd[j] / W2[j];
    if (!(sj > 0)) continue;
    double t1 = (-W2[j] * lo[j] - c0[j]) / cd[j], t2 = (-W2[j] * hi[j] - c0[j]) / cd[j];
    double a1 = t1 < t2 ? t1 : t2, a2 = t1 < t2 ? t2 : t1;
    if (!(a2 > 0)) continue;
    if (a1 <= 0) pend0 += sj;
    else s->ev[ne++] = (Evento){a1, sj};
    s->ev[ne++] = (Evento){a2, -sj};
  }
  qsort(s->ev, (size_t)ne, sizeof(Evento), confronta_evento);
  double pend = pend0, val = dphi0, prec = 0;
  for (int j = 0; j < ne; j++) {                 // φ'(a) è lineare a tratti e crescente
    double v = val + pend * (s->ev[j].pos - prec);
    if (v >= 0) {
      double a = pend > 0 ? prec - val / pend : s->ev[j].pos;
      return a < a_max ? a : a_max;
    }
    val = v; prec = s->ev[j].pos; pend += s->ev[j].dl;
  }
  double a = pend > 0 ? prec - val / pend : a_max;
  return a < a_max ? a : a_max;
}

// aggiorna Hf = Σ_{j libere} g_j g_jᵀ / 2W_j aggiungendo o togliendo la colonna j
static void aggiorna_H(double* restrict Hf, const double* restrict g, double segno_su_W2, int K) {
  for (int a = 0; a < K; a++) {          // basta il triangolo inferiore: Cholesky legge solo quello
    double ga = g[a] * segno_su_W2;
    if (ga == 0) continue;
    double* restrict riga = Hf + a * K;
    for (int b = 0; b <= a; b++) riga[b] += ga * g[b];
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
  const double *W = p->W, *W2 = s->W2, *lo = s->lo, *hi = s->hi;
  for (int i = 0; i < k; i++) { r[i] = y[i]; reg[i] = 1 / (2 * w); }
  for (int i = 0; i < nc; i++) { r[k + i] = -fcm[i]; reg[k + i] = 1 / (2 * ws); }
  memset(z, 0, sizeof(double) * K);
  if (s->lam_valido) memcpy(z, s->lam, sizeof(double) * k);
  for (int j = 0; j < nx; j++) c[j] = dot(GT + j * K, z, K);
  int it, H_pronta = 0;
  double scarto = INFINITY;
  for (it = 0; it < iters; it++) {
    memset(Gx, 0, sizeof(double) * K);
    double xWx = 0, cx = 0;
    for (int j = 0; j < nx; j++) {
      x[j] = limita(-c[j] / W2[j], lo[j], hi[j]);
      if (x[j] != 0) axpy(Gx, x[j], GT + j * K, K);
      xWx += x[j] * W[j] * x[j]; cx += c[j] * x[j];
    }
    double ee = 0, vv = 0, zr = 0, zrz = 0;
    for (int i = 0; i < K; i++) {
      grad[i] = -(Gx[i] - r[i] - reg[i] * z[i]);
      zr += z[i] * r[i]; zrz += z[i] * reg[i] * z[i];
    }
    for (int i = 0; i < k; i++) { double t = Gx[i] - r[i]; ee += t * t; }
    for (int i = k; i < K; i++) { double t = r[i] - Gx[i]; if (t > 0) vv += t * t; }   // −f_c − D_c x
    double J = xWx + w * ee + ws * vv;
    double phi = -(xWx + cx - zr - 0.5 * zrz);
    scarto = (J + phi) / (J > 1e-12 ? J : 1e-12);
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
      for (int j = 0; j < nx; j++) if (s->libero[j]) aggiorna_H(Hf, GT + j * K, 1.0 / W2[j], k);
      for (int i = 0; i < nc; i++) s->riga_ok[i] = 0;
      H_pronta = 1;
    } else {
      for (int j = 0; j < nx; j++) {
        if (s->libero[j] == s->libero_prec[j]) continue;
        const double* g = GT + j * K;
        double sg = (s->libero[j] ? 1.0 : -1.0) / W2[j];
        aggiorna_H(Hf, g, sg, k);
        for (int i = 0; i < nc; i++) if (s->riga_ok[i] && g[k + i] != 0) axpy(s->Hr + i * K, sg * g[k + i], g, K);
      }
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
          for (int j = 0; j < nx; j++) {
            if (!s->libero[j]) continue;
            double gi = GT[j * K + ia];
            if (gi != 0) axpy(h, gi / W2[j], GT + j * K, K);
          }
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
  for (int j = 0; j < nx; j++) x_out[j] = limita(-c[j] / W2[j], lo[j], hi[j]);
  memcpy(s->lam, z, sizeof(double) * k);
  s->lam_valido = 1;
  *scarto_out = scarto;
  return it + 1;
}

// ---------------------------------------------------------------------------------------------
// il passo del maestro (CMCVeloce.passo): restituisce in ctrl le eccitazioni volute (nu)

static void maestro_passo(JoiMotore* s, const mjData* d, const double* q_rif, const double* qd_rif,
                          const double* qdd_rif, double* ctrl) {
  const mjModel* m = s->m;
  const JoiParametri* p = s->p;
  mjData* dl = s->dl;
  int nv = m->nv, nx = p->nx, nm = p->nmus, ntrk = p->ntrk;
  memcpy(dl->qpos, d->qpos, sizeof(double) * m->nq);
  memcpy(dl->qvel, d->qvel, sizeof(double) * nv);
  memcpy(dl->act, d->act, sizeof(double) * m->na);
  memcpy(dl->ctrl, d->ctrl, sizeof(double) * m->nu);
  memcpy(dl->qacc_warmstart, d->qacc_warmstart, sizeof(double) * nv);
  dl->time = d->time;
  CRONO_INIZIO;
  mj_forward(m, dl);
  CRONO(0);
  // accelerazioni volute
  mj_differentiatePos(m, s->e, 1.0, dl->qpos, q_rif);
  for (int i = 0; i < nv; i++) s->qddst[i] = qdd_rif[i] + p->kv * (qd_rif[i] - dl->qvel[i]) + p->kp * s->e[i];
  // sensibilità: S = M⁻¹ − M⁻¹Jᵀ H⁻¹ J M⁻¹ (vincoli attivi), solo le righe inseguite
  memset(s->Mf, 0, sizeof(double) * ntrk * nv);
  for (int rr = 0; rr < ntrk; rr++) s->Mf[rr * nv + p->trk[rr]] = 1;
  mj_solveM(m, dl, s->Minv, s->Mf, ntrk);          // righe inseguite di M⁻¹ (M simmetrica)
  int na = 0, nc = 0;
  for (int i = 0; i < dl->nefc; i++) if (dl->efc_state[i] != mjCNSTRSTATE_SATISFIED) na++;
  CRONO(1);
  prepara_spazio(s, na);
  na = 0;
  for (int i = 0; i < dl->nefc; i++) if (dl->efc_state[i] != mjCNSTRSTATE_SATISFIED) s->att[na++] = i;
  for (int a = 0; a < na; a++) {
    int t = dl->efc_type[s->att[a]];
    if (t == mjCNSTR_CONTACT_PYRAMIDAL || t == mjCNSTR_CONTACT_FRICTIONLESS || t == mjCNSTR_LIMIT_JOINT) s->uni[nc++] = a;
  }
  // X = righe M⁻¹ Jᵀ (una per vincolo, in blocco); H = J M⁻¹ Jᵀ + R con le righe di J sparse
  for (int a = 0; a < na; a++) {
    const double* Ja = dl->efc_J + (size_t)s->att[a] * nv;
    memcpy(s->HJM + a * nv, Ja, sizeof(double) * nv);
    int q = 0;
    for (int i = 0; i < nv; i++) if (Ja[i] != 0) s->jnz[a * nv + q++] = i;
    s->jnz_n[a] = q;
  }
  if (na) mj_solveM(m, dl, s->X, s->HJM, na);
  for (int a = 0; a < na; a++) {
    const double* Ja = dl->efc_J + (size_t)s->att[a] * nv;
    const int* nz = s->jnz + a * nv;
    int q = s->jnz_n[a];
    for (int b = 0; b <= a; b++) {
      const double* Xb = s->X + b * nv;
      double t = 0;
      for (int u = 0; u < q; u++) t += Ja[nz[u]] * Xb[nz[u]];
      s->Hc[a * na + b] = t;
    }
    s->Hc[a * na + a] += dl->efc_R[s->att[a]];
  }
  for (int a = 0; a < na; a++) for (int b = a + 1; b < na; b++) s->Hc[a * na + b] = 0;
  CRONO(1);
  int ok_h = na == 0 || cholesky(s->Hc, na);
  // Y = L⁻¹ X (sostituzione in avanti per righe), poi HJM = L⁻ᵀ Y (all'indietro)
  double* Y = s->X;                        // in loco: X non serve più
  if (ok_h) {
    for (int a = 0; a < na; a++) {
      double* restrict Ya = Y + a * nv;
      for (int b = 0; b < a; b++) {
        double l = s->Hc[a * na + b];
        const double* restrict Yb = Y + b * nv;
        for (int i = 0; i < nv; i++) Ya[i] -= l * Yb[i];
      }
      double il = 1.0 / s->Hc[a * na + a];
      for (int i = 0; i < nv; i++) Ya[i] *= il;
    }
  }
  // StT[i][r] = Minv[trk_r][i] − Σ_a Y[a][trk_r] Y[a][i]
  for (int i = 0; i < nv; i++) for (int rr = 0; rr < ntrk; rr++) s->StT[i * ntrk + rr] = s->Minv[rr * nv + i];
  for (int a = 0; a < na; a++) {
    const double* Ya = Y + a * nv;
    for (int rr = 0; rr < ntrk; rr++) s->tmp[rr] = Ya[p->trk[rr]];
    for (int i = 0; i < nv; i++) {
      double h = Ya[i];
      if (h == 0) continue;
      double* restrict riga = s->StT + i * ntrk;
      for (int rr = 0; rr < ntrk; rr++) riga[rr] -= s->tmp[rr] * h;
    }
  }
  // HJM = L⁻ᵀ Y: servono solo le righe dei vincoli unilaterali, ma la sostituzione le lega tutte
  memcpy(s->HJM, Y, sizeof(double) * na * nv);
  if (ok_h) {
    for (int a = na - 1; a >= 0; a--) {
      double* restrict Ha = s->HJM + a * nv;
      for (int b = a + 1; b < na; b++) {
        double l = s->Hc[b * na + a];
        const double* restrict Hb = s->HJM + b * nv;
        for (int i = 0; i < nv; i++) Ha[i] -= l * Hb[i];
      }
      double il = 1.0 / s->Hc[a * na + a];
      for (int i = 0; i < nv; i++) Ha[i] *= il;
    }
  }
  CRONO(2);
  // DfT (nv × nc) = −HJM[uni]ᵀ, f0
  for (int u = 0; u < nc; u++) {
    s->f0[u] = dl->efc_force[s->att[s->uni[u]]];
    for (int i = 0; i < nv; i++) s->DfT[i * nc + u] = -s->HJM[s->uni[u] * nv + i];
  }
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
  // pesi d'inerzia delle righe
  mj_fullM(m, dl, s->Mf);
  for (int rr = 0; rr < ntrk; rr++) s->wq[rr] = sqrt(s->Mf[p->trk[rr] * nv + p->trk[rr]]);
  double med = mediana(s->wq, ntrk, s->tmp);
  for (int rr = 0; rr < ntrk; rr++) {
    if (s->wq[rr] < 0.1 * med) s->wq[rr] = 0.1 * med;
    if (p->trk[rr] < 6) s->wq[rr] *= p->w_base;
  }
  // G per colonne: GT[j] = [A[:, j]; D_c[:, j]], con B sparsa (bracci di leva)
  int K = ntrk + nc;
  for (int j = 0; j < nx; j++) {
    double* g = s->GT + (size_t)j * K;
    memset(g, 0, sizeof(double) * K);
    int a = s->xatt[j], adr = dl->moment_rowadr[a];
    double scala = j < nm ? s->gm[j] : 1.0;
    for (int t = 0; t < dl->moment_rownnz[a]; t++) {
      int dof = dl->moment_colind[adr + t];
      double v = dl->actuator_moment[adr + t] * scala;
      axpy(g, v, s->StT + dof * ntrk, ntrk);
      if (nc) axpy(g + ntrk, v, s->DfT + dof * nc, nc);
    }
    for (int rr = 0; rr < ntrk; rr++) g[rr] *= s->wq[rr];
  }
  // y = (q̈* − q̈0 − S dtau) wq;   −f_c = −(f0 + Df dtau)
  double* y = NUOVO(double, ntrk);
  double* fcm = NUOVO(double, nc);
  for (int rr = 0; rr < ntrk; rr++) {
    double sd = 0;
    for (int i = 0; i < nv; i++) sd += s->StT[i * ntrk + rr] * s->dtau[i];
    y[rr] = (s->qddst[p->trk[rr]] - dl->qacc[p->trk[rr]] - sd) * s->wq[rr];
  }
  for (int u = 0; u < nc; u++) {
    double t = s->f0[u];
    for (int i = 0; i < nv; i++) t += s->DfT[i * nc + u] * s->dtau[i];
    fcm[u] = t;
  }
  // limiti: attivazioni raggiungibili in 5 ms, residui e riserve in [-1, 1]
  for (int j = 0; j < nm; j++) s->tmp[j] = dl->act[s->actadr[j]];
  attivazioni_raggiungibili(s, s->tmp, s->lo, s->hi);
  if (s->tetto) for (int j = 0; j < nm; j++) { if (s->hi[j] > s->tetto[j]) s->hi[j] = s->tetto[j]; if (s->hi[j] < s->lo[j]) s->hi[j] = s->lo[j]; }
  for (int j = nm; j < nx; j++) { s->lo[j] = -1; s->hi[j] = 1; }
  double* x = NUOVO(double, nx);
  double scarto;
  CRONO(3);
  int it = risolvi_duale(s, ntrk, nc, y, fcm, x, 1e-5, 30, &scarto);
  CRONO(4);
  s->passi_qp++; s->iterazioni_qp += it;
  if (scarto > s->scarto_max) s->scarto_max = scarto;
  memset(ctrl, 0, sizeof(double) * m->nu);
  for (int j = 0; j < nm; j++) {
    ctrl[p->mus[j]] = eccitazione_muscolo(s, j, dl->act[s->actadr[j]], x[j]);
    s->ultimo_a[j] = x[j];
  }
  for (int j = nm; j < nx; j++) ctrl[s->xatt[j]] = x[j];
  free(x); free(y); free(fcm);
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
  s->ep = e; s->caduta = 0; s->somma_err2 = 0; s->passi = 0;
  memset(s->rctrl, 0, sizeof(double) * m->nu);
  mj_resetData(m, d);
  joi_riferimento(e, 0.0, s->rq, s->rqd, NULL);
  memcpy(d->qpos, s->rq, sizeof(double) * m->nq);
  memcpy(d->qvel, s->rqd, sizeof(double) * nv);
  mj_forward(m, d);
  s->lam_valido = 0; s->passi_qp = 0; s->iterazioni_qp = 0; s->scarto_max = 0; s->ha_rif = 0;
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
  joi_riferimento(e, d->time, q, qd, NULL);
  riflessi_riferimento(s, q, qd);
  const double* r0 = riflessi_eccitazione(s);
  for (int j = 0; j < nm; j++) u[j] = r0[j];          // il riflesso del momento, da togliere
  double t1 = joi_orologio();
  s->t_riflessi += t1 - t0;
  joi_riferimento(e, d->time + p->dt, q, qd, qdd);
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
    mj_step(m, d);
    riflessi_osserva(s, d);
  }
  s->t_fisica += joi_orologio() - t2;
  s->passi++;
  joi_riferimento(e, d->time, q, NULL, NULL);
  mj_differentiatePos(m, err, 1.0, d->qpos, q);
  double se = 0;
  for (int rr = 6; rr < p->ntrk; rr++) se += err[p->trk[rr]] * err[p->trk[rr]];
  s->somma_err2 += se / (p->ntrk - 6);
  int nan = 0;
  for (int i = 0; i < m->nq; i++) if (isnan(d->qpos[i])) nan = 1;
  if (d->xpos[3 * p->pelvi + 2] < p->h_caduta || nan) { s->caduta = 1; return 0; }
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
void joi_tetto(JoiMotore* s, const double* tetto) { s->tetto = tetto; }

JoiEsito joi_prova(JoiMotore* s, const JoiEpisodio* e) {
  joi_avvia(s, e);
  while (joi_passo(s)) {}
  return joi_esito(s);
}
