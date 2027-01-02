// Joi 6.9.7 — PMC: vedi joi_pmc.h.  Prototipo e prove in movimento697/.
#include "joi_pmc.h"
#include "joi_tendini.h"
#include "joi_terreno.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
#include <deque>
#include <array>
namespace {
struct V2 { double x = 0, y = 0; };
inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; }
inline V2 operator*(double k, V2 a) { return {k * a.x, k * a.y}; }
inline double lim(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
inline double quint(double s) { s = lim(s, 0, 1); return s * s * s * (10 - 15 * s + 6 * s * s); }
inline V2 gira(double a, V2 v) { double c = cos(a), s = sin(a); return {c * v.x - s * v.y, s * v.x + c * v.y}; }
void Rz(double a, double* R) { double c = cos(a), s = sin(a), M[9] = {c, -s, 0, s, c, 0, 0, 0, 1}; memcpy(R, M, sizeof M); }
inline double angolo(double a) { while (a > M_PI) a -= 2 * M_PI; while (a < -M_PI) a += 2 * M_PI; return a; }
// minimo strappo dallo stato di adesso a xf fermo in T: lo stato fra dt
void jerk(double& x, double& v, double& a, double xf, double T, double dt) {
  if (T < dt) T = dt;
  double D = xf - x - v * T - a * T * T / 2, V = -v - a * T, A = -a, T3 = T * T * T;
  double c3 = (10 * D - 4 * V * T + A * T * T / 2) / T3, c4 = (-15 * D + 7 * V * T - A * T * T) / (T3 * T), c5 = (6 * D - 3 * V * T + A * T * T / 2) / (T3 * T * T), t = dt;
  double x1 = x + v * t + a * t * t / 2 + c3 * t * t * t + c4 * t * t * t * t + c5 * t * t * t * t * t, v1 = v + a * t + 3 * c3 * t * t + 4 * c4 * t * t * t + 5 * c5 * t * t * t * t;
  a = a + 6 * c3 * t + 12 * c4 * t * t + 20 * c5 * t * t * t; x = x1; v = v1;
}
const char* LIBERE[] = {"flex_extension", "lat_bending", "axial_rotation",
  "elv_angle_r", "shoulder_elv_r", "shoulder_rot_r", "elbow_flexion_r", "pro_sup_r", "deviation_r", "flexion_r", "elv_angle_l", "shoulder_elv_l", "shoulder_rot_l", "elbow_flexion_l", "pro_sup_l", "deviation_l", "flexion_l",
  "hip_flexion_r", "hip_adduction_r", "hip_rotation_r", "knee_angle_r", "ankle_angle_r", "subtalar_angle_r", "mtp_angle_r", "hip_flexion_l", "hip_adduction_l", "hip_rotation_l", "knee_angle_l", "ankle_angle_l", "subtalar_angle_l", "mtp_angle_l"};
const int NL = sizeof(LIBERE) / sizeof(*LIBERE), N = 6 + NL;
// tarati insieme ai parametri del cammino con una strategia evolutiva su dodici percorsi (movimento697/strumenti/taraP.py), controllati su altri mai usati
const double AE = 0.09607, AP = 0.1165;              // camminando le braccia si alzano un poco e oscillano su un piano più esterno: l'avambraccio non tocca la coscia
const double KF = 0.4874, KY = 0.04481;             // il piede in volo segue il piano nel mondo vero, non rispetto a un bacino che si è spostato: quota corretta di posto e di direzione
const double ANCA_FERMA = 4;                       // camminando, quanto conta non girare l'anca della gamba d'appoggio: se conta poco il piede ruota in fuori sotto il carico, i talloni si toccano e le gambe si incrociano
#ifdef JOI_PROVE
#define PROVA_(n, v) static double n = getenv(#n) ? atof(getenv(#n)) : v;      // solo nei programmi che cercano i valori
#else
#define PROVA_(n, v) static const double n = v;
#endif
PROVA_(PREME, 0) PROVA_(PRESTO, 0) PROVA_(GIN_ARR, 0.19005) PROVA_(GIN_FINE, 0.22453) PROVA_(SCIOLTO, 0) PROVA_(PENDE, 0.11856) PROVA_(PENDE_S, 2.8295) PROVA_(PRESTO_DA, .4) PROVA_(ANCA_T, 1.7584) PROVA_(SEGUE_Y, 1) PROVA_(TACCO_DA, 9) PROVA_(TACCO_K, 1) PROVA_(FUORI, 0.0) PROVA_(GIN_FERMA, .17) PROVA_(ALTO_T, 0.2966) PROVA_(PIEGA_B, 0.5327) PROVA_(PIEGA_T, 1.934) PROVA_(D_TP, 1.2412) PROVA_(D_TD, 1.4265) PROVA_(D_ALZA, -0.00059646) PROVA_(D_LARGA, 0.0064174) PROVA_(D_KP, 0.13234) PROVA_(D_PREC, 1.4497) PROVA_(D_KD, -0.63659) PROVA_(D_ROT, -0.024402) PROVA_(D_LU, -0.063517) PROVA_(RIP_MIN, .2) PROVA_(SCEGLIE, 1) PROVA_(SCENDE, 0) PROVA_(TRAV_MAX, .26) PROVA_(SALE, 0.38011) PROVA_(TARDI, 0.022765) PROVA_(FUORI_DA, 0.078864)
const double LONTANI = 0.09986;                    // distanza minima fra l'asse del piede che scende e quello a terra, m
// Joi 6.9.8: il suolo sotto un piede: il piano che la suola troverebbe appoggiandosi lì (sui punti più alti), la sua quota sotto il tallone e la rotazione che porta la verticale sulla sua normale
struct Suolo { double z, n[3], T[9], tacco = 0, punta = 0;  double spigoli = 0; };      // tacco: di quanto si alza il tallone (rad) se il pendio sale troppo davanti al piede; punta: 0 appoggio su tutta la suola, 1 sull'avampiede
void inclina(const double* n, double* T) { double x = -n[1], y = n[0], k = 1 / (1 + n[2]), M[9] = {1 - y * y * k, x * y * k, y, x * y * k, 1 - x * x * k, -x, -y, x, n[2]}; memcpy(T, M, sizeof M); }
struct Tratto { double D; V2 a, b; };
struct Passo { double lungo, gira; };
struct Dip { int qa, da, qb, db; double c[5]; };
}  // namespace

#ifdef JOI_DIAGNOSI
#define DBG_ANCA { cin(q.data()); double *hh = k->xpos + 3 * femore[l], *aa = k->xpos + 3 * B(l ? "talus_l" : "talus_r"); static double tp_ = 0; if (getenv("ANCHE") && !dopo && (int)(d->time * 100 + .5) % 10 == 0) printf("  ANCA %d t%.2f modello anca %.3f %.3f %.3f vera %.3f %.3f %.3f  caviglia modello %.3f %.3f %.3f vera %.3f %.3f %.3f gin %.0f\n", l, d->time, h_.x, h_.y, cr[2] + fondo(cx, cy, g_) + anca[l][2], hh[0], hh[1], hh[2], pp[0] + v[0], pp[1] + v[1], pp[2] + v[2], aa[0], aa[1], aa[2], 57.3 * q[adr[17 + 7 * l + 3]]); }
#else
#define DBG_ANCA
#endif
struct JoiPmc {
  const mjModel* m; const JoiParametri* p; JoiMotore* s; mjData* k; int nq, nv;
  double par[JP_NPAR], par0[JP_NPAR]; bool adattati = false; double rip = 0;
  // Joi 6.9.8, la strada pensata (joi_strada.h): come cambiare ogni passo (dove posa il piede, di lato e avanti; logaritmo dei tempi del passo e dell'appoggio; altezza, larghezza, giro), quanti passi può ancora fare in questo tratto, i punti dopo `dove`
  struct Variante { double v[7] = {0}; }; std::vector<Variante> varianti; int iv = 0; Variante ora; int resto = 1 << 30; std::deque<V2> seguito;
  int dof[NL], adr[NL]; double lo[NL], hi[NL], nom[NL], riposo[NL]; std::vector<Dip> dip; std::vector<int> ridotto; std::vector<double> coef;
  int calcn[2], toes[2], mano[2], torso, pelvi;
  double R0[2][9], Rt[2][9], torso0[9], pelvi0[9], ball[2][3], com0[3], piede0[2][3], mano0[2][3], terra, massa; V2 oc, asse[2];
  // stato del piano
  std::vector<double> q, qd, qprec, qdprec, qa, peso, pesi, P, W, Jr, A; std::vector<double> b;
  int riprese = 0; double ci[3], vi[3]; /* il baricentro che si chiede alle articolazioni: quello vero, portato avanti come vogliono le forze */ double pie[2][3], yaw[2], cr[3], vr[3], ar[3], fase_T, tf; int fase, x, sw, passi, primo, atterra; bool tocca[2], toccato, finto = false; std::deque<Passo> coda;
  double arr[3], arr0[3], ya; double vx[5], vv[5], va[5];  /* piede in volo: x, y, z, direzione, inclinazione; velocità; accelerazione */ V2 pr, p0, pf, xr0, xs, xe, pv; double xmax; double meta[JM_N], me[JM_N], mv[JM_N], ma_[JM_N], mT; double com[3], vcom[3], ve[2][3], yv[2], dita[2][2];
  int o_tacco = -1; int femore[2]; double taccho[2] = {0, 0}, puntaa[2] = {0, 0}, scarto_tacco[3] = {0, 0, 0}, anca0[2][3], anca[2][3], cav0[2][3], coscia = .4, stinco = .4, salita = 0, traverso = 0, cro = 0, nst0[3] = {0, 0, 1}, corr[2][3] = {{0}}; int fuori_n = 0, salvati = 0; bool urgente = false, pareggia = false; double cer[3][2], vprec[3], cprec[3]; V2 pchiesta; int fc_prec, lt_prec; bool pc_ok; double cammina_, vcam; bool vai; V2 dove; double vlungo, vgira; bool fermati; JoiObiettivi ob;

  int B(const char* n) const { return mj_name2id(m, mjOBJ_BODY, n); }
  void dipendenti(double* q) const { for (int g = 0; g < 3; g++) for (const Dip& d : dip) { double x = q[d.qb]; q[d.qa] = d.c[0] + x * (d.c[1] + x * (d.c[2] + x * (d.c[3] + x * d.c[4]))); } }
  static void Rx(double a, double* X) { double c = cos(a), s_ = sin(a), M[9] = {1, 0, 0, 0, c, -s_, 0, s_, c}; memcpy(X, M, sizeof M); }
  // con il tallone alzato di a il piede gira sull'avampiede: spostamento del tallone rispetto alla suola tutta appoggiata
  void sposta_tacco(const double* T, double y, double a, int l, double* v) const { v[0] = v[1] = v[2] = 0; if (a == 0) return; double Z[9], TZ[9], X[9], b_[3], c[3]; Rz(y, Z); mju_mulMatMat(TZ, T, Z, 3, 3, 3); Rx(a, X); mju_mulMatVec3(b_, R0[l], ball[l]); mju_mulMatVec3(c, X, b_); mju_sub3(b_, b_, c); mju_mulMatVec3(v, TZ, b_); }
  double gia_ = 0; double tardi() const { return PRESTO * lim(salita / .1, 0, 1) * quint((tf / fase_T - PRESTO_DA) / (1 - PRESTO_DA)); }
  void corpi() { int g = joi_gancio_cinematica; joi_gancio_cinematica = 2; mj_kinematics(m, k); joi_gancio_cinematica = g; }      // solo i corpi: al piano non servono punti e figure
  void cin(const double* q) { mju_copy(k->qpos, q, nq); corpi(); mj_comPos(m, k); }
  // Matrice del momento angolare di tutto il corpo attorno al baricentro (3 × nv), dopo cin(): come mj_angmomMat, ma con le inerzie già sommate dalle foglie alla radice (un conto per articolazione invece di uno per corpo)
  std::vector<double> crb; void giro_mat(double* A) {
    crb.assign(k->cinert, k->cinert + 10 * m->nbody); for (int b = m->nbody - 1; b > 0; b--) { int u = m->body_parentid[b]; if (u > 0) for (int i = 0; i < 10; i++) crb[10 * u + i] += crb[10 * b + i]; }
    for (int j = 0; j < nv; j++) { const double *I = crb.data() + 10 * m->dof_bodyid[j], *v = k->cdof + 6 * j;
      A[j] = I[0] * v[0] + I[3] * v[1] + I[4] * v[2] - I[8] * v[4] + I[7] * v[5]; A[nv + j] = I[3] * v[0] + I[1] * v[1] + I[5] * v[2] + I[8] * v[3] - I[6] * v[5]; A[2 * nv + j] = I[4] * v[0] + I[5] * v[1] + I[2] * v[2] - I[7] * v[3] + I[6] * v[4]; }
  }
  // J (3 × nv) → colonne ridotte, aggiunte al sistema con peso w (scalare) o matrice Wm
  int riga(int r, const double* J, const double* err, double w, const double* Wm) {
    double T[3][N]; memset(T, 0, sizeof T);
    for (int a = 0; a < 3; a++) for (int d = 0; d < nv; d++) if (ridotto[d] >= 0) T[a][ridotto[d]] += J[a * nv + d] * coef[d];
    for (int a = 0; a < 3; a++) { double* o = &A[(size_t)(r + a) * N]; b[r + a] = 0;
      for (int c = 0; c < N; c++) o[c] = Wm ? Wm[3 * a] * T[0][c] + Wm[3 * a + 1] * T[1][c] + Wm[3 * a + 2] * T[2][c] : w * T[a][c];
      b[r + a] = Wm ? Wm[3 * a] * err[0] + Wm[3 * a + 1] * err[1] + Wm[3 * a + 2] * err[2] : w * err[a]; }
    return r + 3;
  }
  static void rot(const double* R, const double* Rt, double* w) {       // vettore di rotazione che porta R su Rt
    double E[9]; mju_mulMatMatT(E, Rt, R, 3, 3, 3); w[0] = (E[7] - E[5]) / 2; w[1] = (E[2] - E[6]) / 2; w[2] = (E[3] - E[1]) / 2;
    double c = (E[0] + E[4] + E[8] - 1) / 2, n = sqrt(w[0] * w[0] + w[1] * w[1] + w[2] * w[2]), g = n > 1e-9 ? atan2(n, c) / n : 1; for (int i = 0; i < 3; i++) w[i] *= g;
  }
  struct Bers { double pos[3], R[9], RtD[9], Wm[9]; bool punta; } bp[2]; double Rtor[9], Rpel[9], mom[3];
  void inversa(double* q, int giri) {
    double fatto[N] = {0}, wl = par[JP_LISCIO] * par[JP_LISCIO];
    for (int g = 0; g < giri; g++) {
      cin(q);
      for (int d = 0; d < nv; d++) { ridotto[d] = -1; coef[d] = 0; }
      for (int i = 0; i < 6; i++) { ridotto[i] = i; coef[i] = 1; } for (int i = 0; i < NL; i++) { ridotto[dof[i]] = 6 + i; coef[dof[i]] = 1; }
      for (int z = 0; z < 3; z++) for (const Dip& d : dip) { double x = q[d.qb]; ridotto[d.da] = ridotto[d.db]; coef[d.da] = (d.c[1] + x * (2 * d.c[2] + x * (3 * d.c[3] + x * 4 * d.c[4]))) * coef[d.db]; }
      int r = 0; double e[3], w3[3];
      for (int l = 0; l < 2; l++) {
        double pt[3], *xp = k->xpos + 3 * calcn[l], *xm = k->xmat + 9 * calcn[l]; mju_copy3(pt, xp); double bersaglio[3]; mju_copy3(bersaglio, bp[l].pos);
        if (bp[l].punta) { double v[3]; mju_mulMatVec3(v, xm, ball[l]); mju_addTo3(pt, v); }
        mj_jac(m, k, P.data(), W.data(), pt, calcn[l]); mju_sub3(e, bersaglio, pt); r = riga(r, P.data(), e, 100, 0);
        rot(xm, bp[l].R, w3); r = riga(r, W.data(), w3, 0, bp[l].Wm);
        mj_jac(m, k, 0, W.data(), k->xpos + 3 * toes[l], toes[l]); rot(k->xmat + 9 * toes[l], bp[l].RtD, w3); r = riga(r, W.data(), w3, par[JP_WDITA], 0);
      }
      mj_jacSubtreeCom(m, k, P.data(), 0); mju_sub3(e, ci, k->subtree_com); { double Wc[9] = {100, 0, 0, 0, 100, 0, 0, 0, par[JP_WZ]}; r = riga(r, P.data(), e, 0, Wc); }
      mj_jac(m, k, 0, W.data(), k->xpos + 3 * torso, torso); rot(k->xmat + 9 * torso, Rtor, w3); r = riga(r, W.data(), w3, par[JP_WTOR], 0);
      mj_jac(m, k, 0, W.data(), k->xpos + 3 * pelvi, pelvi); rot(k->xmat + 9 * pelvi, Rpel, w3); r = riga(r, W.data(), w3, par[JP_WPEL], 0);
      if (par[JP_WL] > 0) {                   // il momento angolare attorno al baricentro cambia poco e torna verso zero, come nel cammino umano: così le forze del piano bastano
        std::vector<double>& M_ = W; giro_mat(M_.data()); double gia[3] = {0}; std::vector<double>& v = P; mju_zero(v.data(), nv); for (int i = 0; i < 6; i++) v[i] = fatto[i]; for (int i = 0; i < NL; i++) v[dof[i]] = fatto[6 + i];
        for (int d = 0; d < nv; d++) if (ridotto[d] >= 6 && coef[d] != 1) v[d] = coef[d] * fatto[ridotto[d]];
        mju_mulMatVec(gia, M_.data(), v.data(), 3, nv); double c = exp(-p->dt / .4); for (int a = 0; a < 3; a++) e[a] = mom[a] * c * p->dt - gia[a]; double wl_ = par[JP_WL], Wl[9] = {wl_, 0, 0, 0, wl_, 0, 0, 0, .3 * wl_}; r = riga(r, M_.data(), e, 0, Wl);
      }
      double H[N * N], h[N], w2 = par[JP_WN] * par[JP_WN], wb = par[JP_WMANI] * par[JP_WMANI];
      for (int i = 0; i < N; i++) { h[i] = 0; for (int j = 0; j <= i; j++) H[i * N + j] = 0; }
      for (int t = 0; t < r; t++) { const double* o = &A[(size_t)t * N]; for (int i = 0; i < N; i++) { double v = o[i]; if (v == 0) continue; h[i] += v * b[t]; for (int j = 0; j <= i; j++) H[i * N + j] += v * o[j]; } }
      for (int i = 0; i < N; i++) { double wi = i < 6 ? 0 : i >= 9 && i < 23 ? wb : w2; H[i * N + i] += 1e-8 + wi + (i >= 3 ? wl : 0); if (i >= 3) h[i] += wl * ((i < 6 ? qd[i] : qd[dof[i - 6]]) * p->dt - fatto[i]);       // e a muoversi come si stava muovendo: niente scatti
        if (i >= 6) h[i] += wi * (nom[i - 6] - q[adr[i - 6]]); for (int j = 0; j < i; j++) H[j * N + i] = H[i * N + j]; }
      // le articolazioni a fine corsa si fermano lì e le altre si riarrangiano: la posa resta coerente (piedi in terra, baricentro al suo posto)
      double dv[N], L_[N * N], b_[N], fisso[N]; bool fermo[N] = {false};
      for (int giro = 0; giro < 6; giro++) {
        memcpy(L_, H, sizeof L_); memcpy(b_, h, sizeof b_);
        for (int c = 6; c < N; c++) if (fermo[c]) { for (int i = 0; i < N; i++) if (!fermo[i]) b_[i] -= H[i * N + c] * fisso[c]; }
        for (int c = 6; c < N; c++) if (fermo[c]) { for (int i = 0; i < N; i++) L_[i * N + c] = L_[c * N + i] = 0; L_[c * N + c] = 1; b_[c] = fisso[c]; }
        mju_cholFactor(L_, N, 1e-12); mju_cholSolve(dv, L_, b_, N); bool altro = false;
        for (int i = 6; i < N; i++) if (!fermo[i]) { double x0 = q[adr[i - 6]], mg = i >= 23 ? par[JP_MARGINE] : .01, a = lo[i - 6] + mg, c = hi[i - 6] - mg; if (x0 + dv[i] < a - 1e-6) { fermo[i] = altro = true; fisso[i] = lim(a - x0, -.1, .1); } else if (x0 + dv[i] > c + 1e-6) { fermo[i] = altro = true; fisso[i] = lim(c - x0, -.1, .1); } }
        if (!altro) break;
      }
      double mx = 0; for (int i = 6; i < N; i++) mx = fmax(mx, fabs(dv[i])); if (mx > .2) for (int i = 0; i < N; i++) dv[i] *= .2 / mx; for (int i = 0; i < N; i++) fatto[i] += dv[i];
      std::vector<double>& v = P; mju_zero(v.data(), nv); for (int i = 0; i < 6; i++) v[i] = dv[i]; for (int i = 0; i < NL; i++) v[dof[i]] = dv[6 + i];
      mj_integratePos(m, q, v.data(), 1.0); for (int i = 0; i < NL; i++) q[adr[i]] = lim(q[adr[i]], lo[i] + .01, hi[i] - .01); dipendenti(q);
    }
  }
  // ---- il suolo
  Suolo sotto(const double* pp, double y) const {      // pp: il tallone (origine di calcn)
    Suolo s; if (!jt_attivo) { s.z = 0; s.n[0] = s.n[1] = 0; s.n[2] = 1; inclina(s.n, s.T); return s; }
    static const double X[3] = {-.034, 0, .034}, Y[4] = {.075, .02, -.045, -.10}; double h[12], a = 0, bx = 0, by = 0, qx = 0, qy = 0, my = 0; V2 c = V2{pp[0], pp[1]} + gira(y, oc); int k_ = 0;
    for (double v : Y) my += v / 4; for (double v : Y) for (double u : X) { V2 r = c + gira(y, V2{u, v}); double z = jt_quota(r.x, r.y, 0); h[k_++] = z; a += z / 12; bx += u * z; by += (v - my) * z; qx += u * u; qy += (v - my) * (v - my); }
    bx /= qx; by /= qy; double su = 0; k_ = 0; for (double v : Y) for (double u : X) su = fmax(su, h[k_++] - a - bx * u - by * (v - my)); a += .5 * su; s.spigoli = su; V2 g_ = gira(y, V2{bx, by}); double k0 = 1 / sqrt(1 + bx * bx + by * by); s.n[0] = -g_.x * k0; s.n[1] = -g_.y * k0; s.n[2] = k0;
    s.z = a - by * my - g_.x * (c.x - pp[0]) - g_.y * (c.y - pp[1]); inclina(s.n, s.T);
    { V2 av_ = gira(y, V2{0, -1}); double su_ = atan(-(s.n[0] * av_.x + s.n[1] * av_.y) / s.n[2]); s.tacco = lim(TACCO_K * (su_ - TACCO_DA), 0, .42); s.punta = lim(s.tacco / .1, 0, 1); } return s;
  }
  // dove mettere il piede: attorno al punto previsto si cerca un posto più piano e senza spigoli, come fa chi guarda dove cammina (Joi 6.9.8)
  void scegli(double* a, double y, int l, const double* altro) const {
    double meglio = 1e9, b[2] = {a[0], a[1]}; V2 o_ = gira(-y, V2{altro[0], altro[1]} - V2{a[0], a[1]}); double lato = l ? 1 : -1;
    for (int i = -4; i <= 4; i++) for (int j = -5; j <= 5; j++) {
      double dx = .02 * i, dy = .02 * j; if (lato * (dx - o_.x) < .13) { if (i) continue; }      // mai addosso all'altro piede
      V2 r = gira(y, V2{dx, dy}); double p[3] = {a[0] + r.x, a[1] + r.y, a[2]}; Suolo u = sotto(p, y); V2 n_ = gira(-y, V2{u.n[0], u.n[1]}); double tl = fabs(atan2(n_.x, u.n[2])), ts = fabs(atan2(n_.y, u.n[2])), c = pow(dx / .06, 2) + pow(dy / .07, 2) + pow(fmax(tl - .10, 0) / .06, 2) + pow(fmax(ts - .17, 0) / .09, 2) + pow(u.spigoli / .010, 2);
      if (c < meglio) { meglio = c; b[0] = p[0]; b[1] = p[1]; } }
    a[0] = b[0]; a[1] = b[1]; }
  double pendio(double px, double py) const { double g_[2]; fondo(px, py, g_); return atan(sqrt(g_[0] * g_[0] + g_[1] * g_[1])); }
  double apertura(double px, double py) const { return FUORI * lim((pendio(px, py) - FUORI_DA) / .17, 0, 1); }      // punte in fuori: caviglia e sottoastragalica si dividono la pendenza
  double aper = 0; V2 cop_[2];
  double alta(const double* pp, double y) const { if (!jt_attivo) return terra; Suolo s = sotto(pp, y); return s.z + (terra - PREME) / s.n[2]; }      // quota del tallone quando la suola è appoggiata
  double fondo(double px, double py, double* g_) const { return jt_attivo ? jt_media(px, py, .3, g_) : (g_[0] = g_[1] = 0); }      // il suolo in media, sotto il baricentro
  double voltato(const double* R) const { if (!jt_attivo) return atan2(R[3], R[0]); double n[3] = {R[2], R[5], R[8]}, T_[9], Z[9]; if (n[2] < -.9) return atan2(R[3], R[0]); inclina(n, T_); mju_mulMatTMat(Z, T_, R, 3, 3, 3); return atan2(Z[3], Z[0]); }
  // ---- il piano dei passi
  V2 centro(const double* pp, double y) const { if (!jt_attivo) return V2{pp[0], pp[1]} + gira(y, oc); Suolo s = sotto(pp, y); V2 r = gira(y, V2{oc.x, oc.y + s.punta * (asse[0].y - oc.y)}); return V2{pp[0] - terra * s.n[0] + s.T[0] * r.x + s.T[1] * r.y, pp[1] - terra * s.n[1] + s.T[3] * r.x + s.T[4] * r.y}; }
  V2 appoggio(int l, const double* pp, double y, double r = 0) const { if (jt_attivo) r *= 1 - .7 * sotto(pp, y).punta; return centro(pp, y) + gira(y, V2{(l ? -1 : 1) * par[JP_DENT], -r * par[JP_ROTOLA]}); }      // r: −1 verso il tallone, 1 verso l'avampiede
  // mezza larghezza vera dell'appoggio: stretta al tallone, larga all'avampiede (z: avanti negativo, dal centro)
  double largo(double z) const { return fmax(.004, lim(.019 + (.115 - z) / .169 * .019, .019, .040) - par[JP_MX]); }
  // due piedi non stanno nello stesso posto: ognuno è un segmento dal tallone alla punta, largo 8 cm; se il piede che arriva ci andrebbe sopra si sposta di lato (girando, le punte si incrociano)
  static double distanza(V2 p, V2 a, V2 b) { V2 d = b - a, w = p - a; double t = lim((w.x * d.x + w.y * d.y) / (d.x * d.x + d.y * d.y), 0, 1); w = w - t * d; return sqrt(w.x * w.x + w.y * w.y); }
  double fra_piedi(const double* a, double ya_, const double* b, double yb, int la) const {      // la: quale piede è a; tallone e punta veri, anche con le punte un po' in fuori
    V2 T[2][2]; for (int k_ = 0; k_ < 2; k_++) { int l = k_ ? 1 - la : la; const double* c = k_ ? b : a; double y = k_ ? yb : ya_; for (int e = 0; e < 2; e++) T[k_][e] = V2{c[0], c[1]} + gira(y, (e ? 1.27 : -.06) * asse[l]); }
    return fmin(fmin(distanza(T[0][0], T[1][0], T[1][1]), distanza(T[0][1], T[1][0], T[1][1])), fmin(distanza(T[1][0], T[0][0], T[0][1]), distanza(T[1][1], T[0][0], T[0][1])));
  }
  void separa(double* a, double ya_, const double* b, double yb, int la) const { double lato = la ? 1 : -1; for (int i = 0; i < 4; i++) { double m_ = LONTANI - fra_piedi(a, ya_, b, yb, la); if (m_ <= 0) break; V2 d = gira(ya_, V2{lato * (m_ + .002), 0}); a[0] += d.x; a[1] += d.y; } }
  double rotta(int l, double y) const { return y - (l ? 1 : -1) * aper; }      // dove va il corpo, quando il piede l è girato a y: su un pendio le punte stanno in fuori
  void arrivo(int st, const double* base, double y, Passo s_, double* a, double& ya_) const {
    double h = rotta(st, y) + s_.gira, lato = st ? -1 : 1; ya_ = h + (st ? -1 : 1) * aper; V2 d = gira(h, V2{lato * par[JP_LARGA], -s_.lungo});
    a[0] = base[0] + d.x; a[1] = base[1] + d.y; a[2] = terra; separa(a, ya_, base, y, 1 - st); a[2] = alta(a, ya_);
  }
  void programma_vai() {                     // i passi che mancano per arrivare a `dove`, dalla posa del piede d'appoggio
    coda.clear(); int st = fase == JF_SPOSTA ? x : fase == JF_PASSO ? 1 - x : primo; double pp[3], y; if (fase == JF_PASSO) { mju_copy3(pp, arr); y = ya; } else { mju_copy3(pp, pie[st]); y = yaw[st]; }
    for (int i = 0; i < 60 && i < resto; i++) {
      double h = rotta(st, y); V2 c = V2{pp[0], pp[1]} + gira(h, oc + V2{(st ? -1 : 1) * par[JP_LARGA] / 2, 0}), d = dove - c; double dist = sqrt(d.x * d.x + d.y * d.y);
      if (dist < (fase == JF_FERMA && riprese > 0 ? riprese > 3 ? 1e9 : .20 : .10)) break;
      double e = angolo(atan2(d.x, -d.y) - h), sul_posto = fmin(vgira, .11);                       // girare sul posto è più difficile che girare camminando (prove: 0,2 rad a passo riescono solo andando avanti di 10 cm)
      double L, g; if (fabs(e) > .35) { bool arco = dist > (jt_attivo ? fmax(.5, 2.6 * fmin(.12, vlungo) * lim(1 + D_LU * rip / .2, .4, 1.5) / vgira) : .5); L = arco ? fmin(.12, vlungo) : 0; g = lim(e, arco ? -vgira : -sul_posto, arco ? vgira : sul_posto); } else { g = lim(e, -.6 * vgira, .6 * vgira); L = fmin(vlungo * (1 - fabs(e)), fmax(dist, .05)); }
      if (jt_attivo) L *= lim(1 + D_LU * rip / .2, .4, 1.5); Passo s_ = {L, g}; coda.push_back(s_);
      double a[3], ny; arrivo(st, pp, y, s_, a, ny); mju_copy3(pp, a); y = ny; st = 1 - st;
    }
    if (!coda.empty()) coda.push_back({0, 0});
    else if (fase == JF_PASSO) { V2 r_ = gira(-rotta(1 - x, ya), V2{arr[0] - pie[x][0], arr[1] - pie[x][1]}); if (fabs(r_.y) > .03) coda.push_back({0, 0}); }      // arrivata con un piede avanti: prima di fermarsi li pareggia
  }
  void misura_piede(const double* q_, int l, double* o) {          // posizione, direzione e inclinazione del piede in una posa
    cin(q_); mju_copy3(o, k->xpos + 3 * calcn[l]); double R[9]; mju_mulMatMatT(R, k->xmat + 9 * calcn[l], R0[l], 3, 3, 3); o[3] = yaw[l] + angolo(voltato(R) - yaw[l]); double Z[9], M[9]; Rz(o[3], Z); if (jt_attivo) { double Z1[9]; mju_mulMatMat(Z1, Ts[l], Z, 3, 3, 3); mju_copy(Z, Z1, 9); } mju_mulMatTMat(M, Z, R, 3, 3, 3); o[4] = atan2(M[7], M[8]);
  }
  double Ts[2][9], nst[2][3];                 // inclinazione voluta di ogni piede adesso
  void stacca() {                            // il volo comincia da come il piede si sta già muovendo
    double a[5], b_[5]; std::vector<double> q1(q); std::vector<double> v(qd); mju_scl(v.data(), v.data(), -1, nv); mj_integratePos(m, q1.data(), v.data(), p->dt); misura_piede(q1.data(), sw, a); misura_piede(q.data(), sw, b_);
    mju_copy3(nst0, nst[sw]); for (int i = 0; i < 5; i++) { vx[i] = b_[i]; vv[i] = lim((b_[i] - a[i]) / p->dt, -1.5, 1.5); va[i] = 0; }
  }
  void adatta() {                            // sui pendii tempi, larghezza e altezza del passo cambiano con la pendenza
    rip += .5 * (pendio(com[0], com[1]) - rip); double r = fmax(rip, jt_attivo == 2 ? RIP_MIN : 0) / .2; par[JP_TP] = par0[JP_TP] + r * D_TP; par[JP_TD] = fmax(par0[JP_TD] + r * D_TD, .08); par[JP_ALZA] = par0[JP_ALZA] + r * D_ALZA; par[JP_LARGA] = par0[JP_LARGA] + r * D_LARGA; par[JP_KPASSO] = fmax(par0[JP_KPASSO] + r * D_KP, 0);
    par[JP_TP] = fmax(par[JP_TP] * exp(ora.v[2]), .45); par[JP_TD] = fmax(par[JP_TD] * exp(ora.v[3]), .08); par[JP_ALZA] += ora.v[4]; par[JP_LARGA] += ora.v[5];
    par[JP_PRECISO] = fmax(par0[JP_PRECISO] + r * D_PREC, .3); par[JP_KD] = fmax(par0[JP_KD] + r * D_KD, 0); par[JP_ROTOLA] = fmax(par0[JP_ROTOLA] + r * D_ROT, 0);
  }
  void prossima() {
    if (fase == JF_PASSO || fase == JF_FERMA) { ora = iv < (int)varianti.size() ? varianti[iv] : Variante(); iv++; }
    if (!seguito.empty() && vai) { V2 d_ = dove - V2{com[0], com[1]}; if (d_.x * d_.x + d_.y * d_.y < .38 * .38) { dove = seguito.front(); seguito.pop_front(); } }
    if (jt_attivo) adatta();
    p0 = fase == JF_FERMA ? pr : pf; tf = 0; if (jt_attivo) aper += lim(apertura(com[0], com[1]) - aper, -.07, .07);
    if (fermati && fase == JF_PASSO) { coda.clear(); coda.push_back({0, 0}); fermati = false; vai = false; }
    if (vai && (fase == JF_FERMA || (fase == JF_PASSO && !coda.empty()))) { programma_vai();      // dopo l'ultimo passo ci si ferma e basta: aggiungerne altri lì sposterebbe di colpo il piano (8 cm in 10 ms); se manca ancora strada, riparte da ferma
      if (coda.empty()) vai = false; }
    switch (fase) {
      case JF_FERMA: if (!coda.empty()) { fase = JF_PRONTA; fase_T = .5; } break;                 // il baricentro parte prima dei piedi
      case JF_PRONTA: fase = JF_SPOSTA; fase_T = par[JP_TD0]; x = primo; break;
      case JF_SPOSTA: { Passo s_ = coda.front(); coda.pop_front(); s_.gira += ora.v[6]; sw = 1 - x; atterra = -1; toccato = false; arrivo(x, pie[x], yaw[x], s_, arr, ya); if (jt_attivo == 2 && SCEGLIE > 0) scegli(arr, ya, sw, pie[x]); if (ora.v[0] != 0 || ora.v[1] != 0) { V2 d_ = gira(ya, V2{ora.v[0], ora.v[1]}); arr[0] += d_.x; arr[1] += d_.y; separa(arr, ya, pie[x], yaw[x], sw); arr[2] = alta(arr, ya); } resto--; mju_copy3(arr0, arr); stacca(); fase = JF_PASSO; fase_T = par[JP_TP]; break; }
      case JF_PASSO: passi++; pie[sw][0] = arr[0]; pie[sw][1] = arr[1]; atterra = sw; sw = -1; if (urgente) { urgente = false; pareggia = true; coda.clear(); fase = JF_CHIUDI; fase_T = .6; primo = 1 - x; x = -1; } else if (!coda.empty()) { fase = JF_SPOSTA; fase_T = par[JP_TD]; x = 1 - x; } else { fase = JF_CHIUDI; fase_T = par[JP_TD0]; primo = 1 - x; x = -1; } break;
      default: if (pareggia) { pareggia = false; coda.push_back({0, 0}); fase = JF_PRONTA; fase_T = .5; atterra = -1; break; }      // dopo un passo di salvataggio: ritrovato l'equilibrio, i piedi tornano vicini
        if (vai) riprese++; fase = JF_FERMA; atterra = -1; fase_T = 1e18; x = -1;       // il baricentro prosegue da dove sta andando
    }
  }
  // Una spinta ha portato il punto divergente fuori dai piedi: nessuna pressione lo riporta indietro, serve un passo. Il piede che parte è quello più scarico, ma se si cade di lato
  // quello dal lato della caduta; dove atterra lo corregge ogni 10 ms la regola di sempre (JP_KPASSO).
  bool salvataggio(double ym, V2 A0, V2 A1) {
    double g_[2], w = sqrt(9.81 / (com[2] - fondo(com[0], com[1], g_))); V2 xi = gira(-ym, V2{com[0] + vcom[0] / w, com[1] + vcom[1] / w}), a = gira(-ym, A0), b = gira(-ym, A1);      // destra a: x negativa
    double yb = .5 * (a.y + b.y), fuori_y = fmax(xi.y - (yb + par[JP_MI]), (yb - par[JP_MA]) - xi.y), lg = largo(xi.y - yb), fuori_x = fmax(a.x - lg - xi.x, xi.x - (b.x + lg));
    if (fmax(fuori_x, fuori_y) < par[JP_SALVA]) { fuori_n = 0; return false; }
    if (++fuori_n < 2) return false; fuori_n = 0;
    double m_ = .5 * (a.x + b.x); if (fuori_x > .0) sw = xi.x < a.x ? 0 : 1; else sw = xi.x > m_ ? 0 : 1;
    vai = false; coda.clear(); coda.push_back({0, 0}); x = 1 - sw; atterra = -1; toccato = false; arrivo(x, pie[x], yaw[x], Passo{0, 0}, arr, ya); mju_copy3(arr0, arr); stacca(); p0 = pf = pr = appoggio(x, pie[x], yaw[x]); fase = JF_PASSO; fase_T = par[JP_TSALVA]; tf = 0; salvati++; urgente = true; mju_zero(meta, JM_N); mT = .6; return true;
  }
  int piano(Tratto* T) const {               // i tratti futuri del punto di pressione voluto: rotola dal tallone all'avampiede, poi passa all'altro piede
    int n = 0; double rest = fmax(fase_T - tf, 0), u = tf / fase_T; V2 med = .5 * (appoggio(0, pie[0], yaw[0]) + appoggio(1, pie[1], yaw[1]));
    if (fase == JF_CHIUDI) { T[n++] = {rest, p0 + u * (med - p0), med}; return n; }
    double pp[2][3], y[2] = {yaw[0], yaw[1]}; mju_copy(pp[0], pie[0], 6); int st = fase == JF_PRONTA ? primo : x; double td = par[JP_TD], tp = par[JP_TP], td0 = par[JP_TD0]; V2 da;
    if (fase == JF_PRONTA) { da = appoggio(st, pp[st], y[st], -1); T[n++] = {rest, p0 + u * (med - p0), med}; T[n++] = {td0, med, da}; }
    else if (fase == JF_SPOSTA) { da = appoggio(x, pp[x], y[x], -1); T[n++] = {rest, p0 + u * (da - p0), da}; }
    else { V2 fine = appoggio(x, pp[x], y[x], coda.empty() ? 0 : 1); T[n++] = {rest, p0 + u * (fine - p0), fine}; int o = sw; mju_copy3(pp[o], arr); y[o] = ya; da = appoggio(o, pp[o], y[o], -1); T[n++] = coda.empty() ? Tratto{td0, fine, .5 * (fine + appoggio(o, pp[o], y[o]))} : Tratto{td, fine, da}; st = o; }
    int c = (int)coda.size();
    for (int i = 0; i < c && i < 4; i++) {                              // quattro passi avanti bastano: e^(−ωt) spegne il resto
      V2 q_ = appoggio(st, pp[st], y[st], i == c - 1 ? 0 : 1); T[n++] = {tp, da, q_}; int o = 1 - st; arrivo(st, pp[st], y[st], coda[i], pp[o], y[o]); da = appoggio(o, pp[o], y[o], -1);
      T[n++] = i == c - 1 ? Tratto{td0, q_, .5 * (q_ + appoggio(o, pp[o], y[o]))} : Tratto{td, q_, da}; st = o;
    }
    return n;
  }
  static V2 divergente(const Tratto* T, int n, double om) {
    V2 xi = T[n - 1].b;
    for (int i = n - 1; i >= 0; i--) { double D = T[i].D; if (D < 1e-9) continue; double e = exp(-om * D), z = ((1 - e * (1 + om * D)) / om) / D; xi = (1 - e) * T[i].a + z * (T[i].b - T[i].a) + e * xi; }
    return xi;
  }
  void passo(double dt) {
    const double g = 9.81; mjData* d = joi_dati(s);
    if (finto) { mju_copy(d->qpos, q.data(), nq); mju_copy(d->qvel, qd.data(), nv); }       // prova del solo piano: il corpo va dove dice il piano
    // il corpo vero, adesso
    mju_copy(k->qpos, d->qpos, nq); mju_copy(k->qvel, d->qvel, nv); corpi(); mj_comPos(m, k); mj_comVel(m, k); mj_subtreeVel(m, k);
    mju_copy3(com, k->subtree_com); mju_copy3(vcom, k->subtree_linvel);
    for (int l = 0; l < 2; l++) { mju_copy3(ve[l], k->xpos + 3 * calcn[l]); double R[9]; mju_mulMatMatT(R, k->xmat + 9 * calcn[l], R0[l], 3, 3, 3); yv[l] = voltato(R); if (jt_attivo && l != sw && taccho[l] > 0) { double v[3], Z[9], TZ[9], b_[3]; (void)v; Rz(yv[l], Z); mju_mulMatMat(TZ, Ts[l], Z, 3, 3, 3); mju_mulMatVec3(b_, R0[l], ball[l]); mju_mulMatVec3(v, TZ, b_); mju_sub3(ve[l], k->xpos + 3 * toes[l], v); } dita[l][0] = k->xpos[3 * toes[l]]; dita[l][1] = k->xpos[3 * toes[l] + 1]; }
    if (tf >= fase_T - 1e-9 || (fase == JF_FERMA && (!coda.empty() || vai) && mT <= dt)) prossima();
    { double c2[2]; if (finto) for (int l = 0; l < 2; l++) c2[l] = l == sw ? 0 : 300; else joi_carico(s, c2); for (int l = 0; l < 2; l++) tocca[l] = c2[l] > 3; }
    double al = dt / par[JP_TR], suol[2] = {terra, terra}; if (jt_attivo) for (int l = 0; l < 2; l++) if (l != sw || toccato) { Suolo s_ = sotto(pie[l], yaw[l]); suol[l] = s_.z + (terra - PREME) / s_.n[2]; mju_copy3(nst[l], s_.n); taccho[l] = s_.tacco; puntaa[l] = s_.punta; }
    for (int l = 0; l < 2; l++) if (l == atterra && !tocca[l]) pie[l][2] = fmax(pie[l][2] - .12 * dt, suol[l] - .025);      // il piede non ha ancora trovato terra: continua a scendere
    else if (l != sw || toccato) { for (int i = 0; i < 2; i++) pie[l][i] += al * (ve[l][i] - pie[l][i]); pie[l][2] += al * (suol[l] - pie[l][2]); yaw[l] += (jt_attivo ? SEGUE_Y : 1) * al * angolo(yv[l] - yaw[l]); }
    // posa voluta
    for (int i = 0; i < JM_N; i++) jerk(me[i], mv[i], ma_[i], meta[i], fmax(mT, .15), dt); if (mT > 0) mT -= dt;
    double ym = yaw[0] + angolo(yaw[1] - yaw[0]) / 2; V2 A0 = centro(pie[0], yaw[0]), A1 = centro(pie[1], yaw[1]);
    // il baricentro
    double gf[2];
    double giu = fase == JF_FERMA || fase == JF_CHIUDI ? me[JM_GIU] : fmax(me[JM_GIU], par[JP_GIU]), om = sqrt(g / (com0[2] - giu));
    if (fase == JF_FERMA) {
      // da ferma: il punto divergente va verso la meta senza mai chiedere una pressione fuori dai piedi
      V2 t = .5 * (A0 + A1) + gira(ym, V2{me[JM_LATO], -me[JM_AVANTI]}), v = om * (xr0 - pr), a = 25. * (t - xr0) - 10. * v; v = v + dt * a; V2 p1 = xr0 - (1 / om) * v, c0 = gira(-ym, A0), c1 = gira(-ym, A1), z = gira(-ym, p1);
      { double pu = jt_attivo ? fmax(puntaa[0], puntaa[1]) : 0; z.y = lim(z.y, fmax(c0.y, c1.y) - par[JP_MA] + .02 + pu * (par[JP_MA] - .04), fmin(c0.y, c1.y) + par[JP_MI] - .01 + pu * (.02 - par[JP_MI])); } double lg = largo(z.y - .5 * (c0.y + c1.y)) - .004; z.x = lim(z.x, c0.x - lg, c1.x + lg); pr = gira(ym, z);
      V2 x1 = xr0 + (om * dt) * (xr0 - pr); double w2 = om * om; for (int i = 0; i < 2; i++) { double c_ = cr[i], x_ = i ? xr0.y : xr0.x, p_ = i ? pr.y : pr.x; vr[i] = om * (x_ - c_); ar[i] = w2 * (c_ - p_); cr[i] += vr[i] * dt; } xs = x1;
    } else {
      Tratto T[16]; int n = piano(T); pr = T[0].a; pf = T[0].b; xr0 = divergente(T, n, om); V2 pm = T[0].a + (fmin(1, dt / 2 / fmax(T[0].D, dt))) * (T[0].b - T[0].a), x1 = xr0 + (om * dt) * (xr0 - pm);
      double w2 = om * om; ar[0] = w2 * (cr[0] - pr.x); ar[1] = w2 * (cr[1] - pr.y); vr[0] = om * (x1.x - cr[0]); vr[1] = om * (x1.y - cr[1]); cr[0] += vr[0] * dt; cr[1] += vr[1] * dt;
    }
    if ((fase == JF_FERMA || fase == JF_PRONTA || fase == JF_CHIUDI) && par[JP_SALVA] > 0 && !finto && salvataggio(ym, A0, A1)) {
      Tratto T[16]; int n = piano(T); pr = T[0].a; pf = T[0].b; double om_ = sqrt(g / (com[2] - fondo(com[0], com[1], gf))); xr0 = divergente(T, n, om_); om = om_; for (int i = 0; i < 2; i++) { cr[i] = com[i]; vr[i] = vcom[i]; ar[i] = om * om * (cr[i] - (i ? pr.y : pr.x)); }
    }
    if (!jt_attivo) jerk(cr[2], vr[2], ar[2], com0[2] - giu, fase == JF_FERMA ? .4 : .8, dt);
    else {                                   // su un pendio il piede più in basso deve arrivare a terra: il bacino scende quanto serve, e lo sa prima che il piede arrivi
      // quota costante come in piano, finché nessuna gamba dovrebbe tendersi troppo: si guarda adesso e a dove sarà il baricentro alla fine della fase (pendolo inverso)
      bool ferma = fase == JF_FERMA, passo_ = fase == JF_PASSO; double g_[2], rest = passo_ || fase == JF_SPOSTA ? fmax(fase_T - tf, 0) : 0, alto = com0[2] - (ferma ? 0 : giu), subito = alto, w_ = om;
      for (int l = 0; l < 2; l++) for (int dopo = 0; dopo < 2; dopo++) { bool va = l == sw && !toccato; if (l == o_tacco || (va && !dopo) || (dopo && rest <= 0)) continue; const double* pp = va ? arr : pie[l]; double y_ = va ? ya : yaw[l], t = dopo ? fmin(rest, .6) : 0, c1 = cosh(w_ * t), s1_ = sinh(w_ * t) / w_, cx = pr.x + (cr[0] - pr.x) * c1 + vr[0] * s1_, cy = pr.y + (cr[1] - pr.y) * c1 + vr[1] * s1_, v[3];
        double gn = ferma ? GIN_FERMA : va || (fase == JF_SPOSTA && l == x) ? GIN_ARR : GIN_FINE, L_ = sqrt(coscia * coscia + stinco * stinco + 2 * coscia * stinco * cos(gn)); Suolo s_ = sotto(pp, y_); double c_[3]; mju_copy3(c_, cav0[l]); if (s_.tacco > 0) { double X[9], b_[3], t_[3]; Rx(s_.tacco, X); mju_mulMatVec3(b_, R0[l], ball[l]); mju_sub3(t_, c_, b_); mju_mulMatVec3(c_, X, t_); mju_addTo3(c_, b_); } V2 a_ = gira(y_, V2{c_[0], c_[1]}); double u_[3] = {a_.x, a_.y, c_[2]}; mju_mulMatVec3(v, s_.T, u_);
        V2 h_ = V2{cx, cy} + gira(ym, V2{anca[l][0], anca[l][1]}); DBG_ANCA double q_ = (pp[0] + v[0] - h_.x) * (pp[0] + v[0] - h_.x) + (pp[1] + v[1] - h_.y) * (pp[1] + v[1] - h_.y); alto = fmin(alto, pp[2] + v[2] + sqrt(fmax(L_ * L_ - q_, .01)) - anca[l][2] - fondo(cx, cy, g_)); if (!dopo) subito = fmin(subito, pp[2] + v[2] + sqrt(fmax(L_ * L_ - q_, .01)) - anca[l][2] - fondo(cx, cy, g_)); }
      jerk(cr[2], vr[2], ar[2], fmax(alto, com0[2] - .35) - (ferma ? me[JM_GIU] : 0), ferma ? .4 : SCENDE > 0 && subito < cr[2] ? ALTO_T : fmax(ALTO_T, SCENDE > 0 ? fmin(rest, .6) : rest), dt);
    }
    if (fase != JF_FERMA) xs = xr0; 
    // punto di pressione che riporta il baricentro vero sul piano
    double omv = sqrt(g / cr[2]); V2 xi = {com[0] + vcom[0] / omv, com[1] + vcom[1] / omv}; xe = xi - xr0; xmax = fmax(xmax, fmax(fabs(xe.x), fabs(xe.y))); V2 pd = pr + (1 + par[JP_KD] / omv) * xe; if (fase == JF_FERMA) xr0 = xs;
    if (par[JP_SEGUE] > 0) {
      double w = par[JP_SEGUE], pc[2] = {pv.x, pv.y}; for (int i = 0; i < 2; i++) { double a = 9.81 / com[2] * (com[i] - pc[i]) + 2 * w * (vcom[i] - vi[i]) + w * w * (com[i] - ci[i]); ci[i] += vi[i] * dt + a * dt * dt / 2; vi[i] += a * dt; }
    } else { ci[0] = cr[0]; ci[1] = cr[1]; }
    double z_ = fondo(cr[0], cr[1], gf), cz = cr[2] + z_, vz = vr[2] + gf[0] * vr[0] + gf[1] * vr[1], az_ = ar[2] + gf[0] * ar[0] + gf[1] * ar[1]; ci[2] = cz; cro = cz;
    double hv = com[2] - fondo(com[0], com[1], gf);          // quanto è alto il baricentro sul suolo
    // il piede che si muove; se il baricentro sta scappando, il passo va a prenderlo
    if (sw >= 0) {
      double u = fmin(1, (tf + dt) / fase_T), rest = fase_T - tf; if (u > (jt_attivo ? .6 : .75) && tocca[sw]) { if (!toccato && jt_attivo) for (int i = 0; i < 3; i++) pie[sw][i] -= scarto_tacco[i]; toccato = true; }
      if (par[JP_KPASSO] > 0 && rest > (urgente ? .08 : .15) && !toccato) { double kk = exp(omv * fmin(rest, .5)); V2 ex = xe; double nn = sqrt(ex.x * ex.x + ex.y * ex.y), sc = urgente ? 1 : nn > .012 ? (nn - .012) / nn : 0; V2 c = gira(-rotta(sw, ya), ((urgente ? 1. : par[JP_KPASSO]) * kk * sc) * ex); if (urgente) { c.x = lim(c.x, -.20, .20); c.y = lim(c.y, -.45, .45); } else { c.x = lim(c.x, -.12, .12); c.y = lim(c.y, -.25, .25); }
        double base[3], yy; double hh = rotta(sw, ya); arrivo(x, pie[x], yaw[x], {0, hh - rotta(x, yaw[x])}, base, yy); V2 rel = gira(-hh, V2{arr0[0], arr0[1]} - V2{pie[x][0], pie[x][1]}) + c; double lato = x ? -1 : 1; if (urgente) rel.x += lato * par[JP_LSALVA]; rel.x = lato * lim(lato * rel.x, .125, urgente ? .42 : .32); V2 a = V2{pie[x][0], pie[x][1]} + gira(hh, rel);
        double sv = urgente ? .5 : .15; arr[0] += sv * (a.x - arr[0]); arr[1] += sv * (a.y - arr[1]); separa(arr, ya, pie[x], yaw[x], sw); }
      double giu_ = terra, su_ = terra, dt_[3] = {0, 0, 0}; if (jt_attivo) { arr[2] = giu_ = alta(arr, ya); su_ = giu_; for (int i = 0; i <= 6; i++) { double t = i / 6., px = vx[0] + t * (arr[0] - vx[0]), py = vx[1] + t * (arr[1] - vx[1]); for (double v : {.5, 1.4}) { V2 q1 = V2{px, py} + gira(ya, v * asse[sw]); su_ = fmax(su_, jt_quota(q1.x, q1.y, 0) + terra); } }
        Suolo s1 = sotto(arr, ya); double t = quint((tf + dt) / (.8 * fase_T)), n[3]; for (int i = 0; i < 3; i++) n[i] = (1 - t) * nst0[i] + t * s1.n[i]; { V2 z = gira(-ya, V2{n[0], n[1]}); z.x = lim(z.x, -TRAV_MAX, TRAV_MAX); z.y = lim(z.y, -.42, .42); z = gira(ya, z); n[0] = z.x; n[1] = z.y; } mju_normalize3(n); mju_copy3(nst[sw], n); /* mai più storto di quanto la caviglia può fare */ taccho[sw] = s1.tacco; puntaa[sw] = s1.punta; sposta_tacco(s1.T, ya, s1.tacco, sw, dt_); }
      if (!toccato) {
        double r9 = .94 * fase_T - tf; if (!jt_attivo || u > TARDI) { jerk(vx[0], vv[0], va[0], arr[0] + dt_[0], r9, dt); jerk(vx[1], vv[1], va[1], arr[1] + dt_[1], r9, dt); jerk(vx[3], vv[3], va[3], ya, r9, dt); } double th = jt_attivo ? PENDE + PENDE_S * fmax(salita, 0) : 0, su_t = 0;
        if (jt_attivo && u < .42) { jerk(vx[4], vv[4], va[4], th, .42 * fase_T - tf + .02, dt); } else jerk(vx[4], vv[4], va[4], jt_attivo ? taccho[sw] : 0, (jt_attivo ? .9 : .7) * fase_T - tf, dt);      // sui pendii il piede in volo pende dalla caviglia, come nel cammino vero: tenerlo parallelo al suolo vorrebbe la caviglia a fine corsa
        if (jt_attivo) su_t = sin(fmax(th, 0)) * mju_norm3(ball[sw]);
        double sale_ = jt_attivo ? SALE * fase_T : .5 * fase_T; if (u < .45) jerk(vx[2], vv[2], va[2], fmax(su_ + par[JP_ALZA] + su_t, vx[2]), jt_attivo ? fmax(sale_ - tf, .08) : sale_ - tf, dt); else jerk(vx[2], vv[2], va[2], giu_ + dt_[2] - par[JP_PRESA], rest, dt);
        for (int i = 0; i < 3; i++) pie[sw][i] = vx[i]; yaw[sw] = vx[3]; mju_copy3(scarto_tacco, dt_);
      }
      else { arr[0] = pie[sw][0]; arr[1] = pie[sw][1]; ya = yaw[sw]; }
      ym = yaw[0] + angolo(yaw[1] - yaw[0]) / 2;
    }
    // la posa di tutto il corpo
    int o = o_tacco = fase == JF_SPOSTA ? 1 - x : -1; double uu = quint((tf + dt) / fase_T); bool alza_tallone = par[JP_TAL] < 30 && (passi > 0 || o >= 0);
    for (int l = 0; l < 2; l++) {
      // il piede in volo segue il piano nel mondo, non solo negli angoli: se il bacino vero è girato o spostato rispetto al piano, la gamba compensa
      { double t[3] = {0, 0, 0}, f = fmin(1, dt / .03); if (l == sw && !toccato && KF > 0) { double m_ = lim(1.3 - (tf / fase_T) * .3, 0, 1); t[0] = lim(KF * (pie[l][0] - ve[l][0]) * m_, -.06, .06); t[1] = lim(KF * (pie[l][1] - ve[l][1]) * m_, -.06, .06); t[2] = lim(KY * angolo(yaw[l] - yv[l]), -.25, .25); } for (int i = 0; i < 3; i++) corr[l][i] += f * (t[i] - corr[l][i]); }
      double Z[9]; Rz(yaw[l] + corr[l][2], Z); if (jt_attivo) { double Z1[9]; inclina(nst[l], Ts[l]); mju_mulMatMat(Z1, Ts[l], Z, 3, 3, 3); mju_copy(Z, Z1, 9); } mju_mulMatMat(bp[l].R, Z, R0[l], 3, 3, 3); mju_mulMatMat(bp[l].RtD, Z, Rt[l], 3, 3, 3); double q_ = 1;
      if (alza_tallone) { if (l == o) q_ = 1 - uu * (1 - gia_); if (l == o) q_ -= gia_; else gia_ = 0; }
      if (jt_attivo && fase == JF_PASSO && l == x && !coda.empty()) { q_ = 1 - tardi(); gia_ = 1 - q_; }      // in salita il tallone d'appoggio si stacca già alla fine del passo, come quando si cammina davvero
      if (jt_attivo && l == sw && !toccato && SCIOLTO > 0) q_ = quint((tf / fase_T - SCIOLTO) / (.9 - SCIOLTO));      // in volo la punta può pendere: il piede torna parallelo al suolo solo per appoggiarsi
      if (l == sw && !toccato) { double c = cos(vx[4]), s_ = sin(vx[4]), X[9] = {1, 0, 0, 0, c, -s_, 0, s_, c}, A1_[9], B1[9]; mju_mulMatMat(A1_, Z, X, 3, 3, 3); mju_mulMatMat(bp[l].R, A1_, R0[l], 3, 3, 3); mju_mulMatMat(B1, A1_, Rt[l], 3, 3, 3); mju_copy(bp[l].RtD, B1, 9); }
      for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) bp[l].Wm[3 * i + j] = (i == j ? 30. : 0.) - (30 - par[JP_TAL]) * (1 - q_) * Z[3 * i] * Z[3 * j];
      bool su_p0 = jt_attivo && fase == JF_PASSO && l == x && q_ < 1, su_p = jt_attivo && taccho[l] > 0 && (l != sw || toccato); bp[l].punta = l == o || su_p || su_p0; mju_copy3(bp[l].pos, pie[l]); bp[l].pos[0] += corr[l][0]; bp[l].pos[1] += corr[l][1]; if (bp[l].punta) { double v[3]; mju_mulMatVec3(v, bp[l].R, ball[l]); mju_addTo3(bp[l].pos, v); }
      if (su_p) { double X[9], A_[9]; Rx(taccho[l], X); mju_mulMatMat(A_, Z, X, 3, 3, 3); mju_mulMatMat(bp[l].R, A_, R0[l], 3, 3, 3); }
    }
    double Zm[9], Zb[9], Zt[9], T1[9], T2[9]; Rz(ym, Zm); mju_mulMatMat(Rpel, Zm, pelvi0, 3, 3, 3); Rz(ym + me[JM_BUSTO_GIRO], Zb);
    double chino = 0; if (jt_attivo) {      // in salita ci si china in avanti e i fianchi vanno indietro: le caviglie arrivano solo fino a 30 gradi
      V2 av_ = gira(ym, V2{0, -1}), la_ = gira(ym, V2{1, 0}); double su = atan(gf[0] * av_.x + gf[1] * av_.y), tr = atan(gf[0] * la_.x + gf[1] * la_.y); salita += fmin(1, dt / .3) * (su - salita); traverso += fmin(1, dt / .3) * (tr - traverso); chino = PIEGA_T * fmax(salita, 0);
      double c = cos(PIEGA_B * fmax(salita, 0)), s_ = sin(PIEGA_B * fmax(salita, 0)); double X[9] = {1, 0, 0, 0, c, -s_, 0, s_, c}, A_[9]; mju_mulMatMat(A_, Zm, X, 3, 3, 3); mju_mulMatMat(Rpel, A_, pelvi0, 3, 3, 3); }
    { double c = cos(me[JM_BUSTO_AVANTI] + chino), s_ = sin(me[JM_BUSTO_AVANTI] + chino), X[9] = {1, 0, 0, 0, c, -s_, 0, s_, c}, c2 = cos(me[JM_BUSTO_LATO]), s2 = sin(me[JM_BUSTO_LATO]), Y[9] = {c2, 0, s2, 0, 1, 0, -s2, 0, c2}; mju_mulMatMat(T1, X, Y, 3, 3, 3); mju_mulMatMat(T2, Zb, T1, 3, 3, 3); mju_mulMatMat(Zt, T2, torso0, 3, 3, 3); mju_copy(Rtor, Zt, 9); }
    { double a = 36 * ((fase != JF_FERMA) - cammina_) - 12 * vcam; vcam += a * dt; cammina_ += vcam * dt; } double av[2]; V2 mez = .5 * (V2{pie[0][0], pie[0][1]} + V2{pie[1][0], pie[1][1]}); for (int l = 0; l < 2; l++) av[l] = -gira(-ym, V2{pie[l][0], pie[l][1]} - mez).y;      // quanto è avanti ogni piede
    for (int l = 0; l < 2; l++) {                                                  // le braccia: gli angoli dice la posa; camminando dondolano col piede opposto (piano dell'omero avanti e indietro)
      const double* h = me + (l ? JM_SX_PIANO : JM_DX_PIANO); double* n = nom + 3 + 7 * l; const double* r = riposo + 3 + 7 * l;
      // camminando: il piano dell'omero gira in avanti (lì alzata = oscillazione, senza singolarità) e il braccio dondola col piede opposto
      double c = cammina_ * lim(1 - h[1], 0, 1), f = lim(1.2 * par[JP_BRACCIA] * av[1 - l], -.12, .3), el = r[1] + h[1] + c * (f + AE), pi = r[0] + h[0] + c * AP * (par[JP_BRACCIA] > 0);
      n[0] = pi; n[1] = el; n[2] = r[2] + h[2] - (pi - r[0] - h[0]) * cos(el); n[3] = r[3] + h[3] + c * fmax(0, f) * .8; for (int i = 0; i < 4; i++) n[i] = lim(n[i], lo[3 + 7 * l + i] + .02, hi[3 + 7 * l + i] - .02);
      double sn = sin(q[adr[4 + 7 * l]]); peso[dof[3 + 7 * l]] = lim(5 * sn * sn, .1, 1);          // a braccio lungo il fianco il piano dell'omero quasi non ha inerzia né senso
    }
    qprec = q; qdprec = qd; inversa(q.data(), 2); mj_differentiatePos(m, qd.data(), dt, qprec.data(), q.data()); for (int i = 0; i < nv; i++) qa[i] = lim((qd[i] - qdprec[i]) / dt, -60, 60);
    if (par[JP_WL] > 0) { cin(q.data()); giro_mat(W.data()); mju_mulMatVec(mom, W.data(), qd.data(), 3, nv); }
    if (jt_attivo) for (int l = 0; l < 2; l++) { double v[3]; mju_sub3(v, k->xpos + 3 * femore[l], k->subtree_com); V2 r = gira(-ym, V2{v[0], v[1]}); double f = fmin(1, dt / .15); anca[l][0] += f * (r.x - anca[l][0]); anca[l][1] += f * (r.y - anca[l][1]); anca[l][2] += f * (v[2] - anca[l][2]); }
    // cervelletto: quanto la pressione vera si è scostata da quella voluta un attimo fa, per fase del passo; si impara piano e si toglie dalla prossima richiesta
    V2 puro = pd; int fc = fase == JF_SPOSTA ? 0 : fase == JF_PASSO ? 1 : 2, lt = x == 1 ? -1 : 1; if (fc == 2) lt = 1;
    if (!finto && par[JP_CERV] > 0) {
      if (pc_ok) { double az = g + (vcom[2] - vprec[2]) / dt; V2 pa = {cprec[0] - cprec[2] * (vcom[0] - vprec[0]) / dt / az, cprec[1] - cprec[2] * (vcom[1] - vprec[1]) / dt / az}, er = gira(-ym, pa - pchiesta); double w = dt / par[JP_CERV];
        cer[fc_prec][0] = lim(cer[fc_prec][0] + w * (lim(lt_prec * er.x, -.04, .04) - 0 * cer[fc_prec][0]), -.02, .02); cer[fc_prec][1] = lim(cer[fc_prec][1] + w * lim(er.y, -.04, .04), -.02, .02); }
      pd = pd - gira(ym, V2{lt * cer[fc][0], cer[fc][1]});
    }
    mju_copy3(vprec, vcom); mju_copy3(cprec, com); if (jt_attivo) cprec[2] = hv; fc_prec = fc; lt_prec = lt; pc_ok = true; (void)puro;
    // forze: ogni piede il suo carico e il suo centro di pressione
    V2 cc[2] = {centro(ve[0], yv[0]), centro(ve[1], yv[1])}; if (o >= 0 && par[JP_TAL] < 30) cc[o] = cc[o] + uu * (V2{dita[o][0], dita[o][1]} - cc[o]);
    V2 D = cc[1] - cc[0], w = pd - cc[0]; double f = lim((w.x * D.x + w.y * D.y) / (D.x * D.x + D.y * D.y), 0, 1); if (sw == 0) f = toccato ? .97 : 1; if (sw == 1) f = toccato ? .03 : 0; if (atterra >= 0 && !tocca[atterra]) f = atterra ? 0 : 1;
    V2 e = pd - (cc[0] + f * D), cop[2]; for (int l = 0; l < 2; l++) { V2 z = gira(-yv[l], e); double pu = jt_attivo ? puntaa[l] : 0; z.y = lim(z.y, -par[JP_MA] + pu * (par[JP_MA] - .03), par[JP_MI] + pu * (.03 - par[JP_MI])); { double lg = largo(z.y); z.x = lim(z.x, -lg, lg); } cop[l] = cc[l] + gira(yv[l], z); cop_[l] = cop[l]; }
    pv = (1 - f) * cop[0] + f * cop[1]; pchiesta = pv + (!finto && par[JP_CERV] > 0 ? 1. : 0.) * gira(ym, V2{lt * cer[fc][0], cer[fc][1]}); double Fz = massa * (g + par[JP_KZ] * (cz - com[2]) + 2 * sqrt(par[JP_KZ]) * (vz - vcom[2]) + az_);
    memset(&ob, 0, sizeof ob); ob.forza[0] = massa * g / hv * (com[0] - pv.x); ob.forza[1] = massa * g / hv * (com[1] - pv.y); if (jt_attivo) for (int l = 0; l < 2; l++) { Suolo s_ = sotto(ve[l], yv[l]); ob.quota[l] = s_.z - (s_.n[0] * (cop[l].x - ve[l][0]) + s_.n[1] * (cop[l].y - ve[l][1])) / s_.n[2]; } ob.forza[2] = Fz; ob.carico[0] = Fz * (1 - f); ob.carico[1] = Fz * f;
    ob.pressione[0] = cop[0].x; ob.pressione[1] = cop[0].y; ob.pressione[2] = cop[1].x; ob.pressione[3] = cop[1].y; for (int i = 0; i < 3; i++) ob.w_forza[i] = par[JP_WF]; ob.w_carico = par[JP_WC]; ob.w_pressione = par[JP_WP]; ob.peso = peso.data();
    for (int l = 0; l < 2; l++) { bool aria = l == sw && !toccato; for (int i = 0; i < 3; i++) peso[dof[NL - 7 + (l ? 0 : -7) + 4 + i]] = aria ? par[JP_PIEDE_ARIA] : par[JP_PIEDE_TERRA];
      peso[dof[NL - 7 + (l ? 0 : -7) + 2]] = aria ? 1 : 1 + ((jt_attivo ? ANCA_T : ANCA_FERMA) - 1) * (jt_attivo ? 1 : cammina_); }
    for (int i = 0; i < 3; i++) { peso[dof[i]] = par[JP_PBUSTO]; peso[3 + i] = par[JP_PBASE]; }      // peso della posa del busto
    // camminando la precisione conta più della fatica: tutte le richieste pesano di più rispetto allo sforzo dei muscoli
    { double z = 1 + (par[JP_PRECISO] - 1) * cammina_; if (cammina_ > .001) { for (int i = 0; i < nv; i++) pesi[i] = peso[i] * z; for (double* w : {ob.w_forza, ob.w_forza + 1, ob.w_forza + 2, &ob.w_carico, &ob.w_pressione}) *w *= z; ob.peso = pesi.data(); } }
    tf += dt;
  }
};

// la posa in piedi su un suolo qualsiasi: i piedi (già girati e spostati in q) scendono a toccare, il corpo si adatta; il piano da solo, senza fisica
static void guida(void* c, double t, double* q, double* qd, double* qdd, JoiObiettivi* o) {
  JoiPmc* x = (JoiPmc*)c; (void)t;
  if (qdd) x->passo(x->p->dt);
  mju_copy(q, x->q.data(), x->nq); mju_copy(qd, x->qd.data(), x->nv); if (qdd) { mju_copy(qdd, x->qa.data(), x->nv); if (o) *o = x->ob; }
}
extern "C" {
// prova del solo piano, senza fisica: quanto è liscio e quanto rispetta piedi e baricentro. u: 0 accelerazione efficace media delle articolazioni (rad/s²), 1 massima, 2 velocità massima,
// 3 scarto massimo dei piedi (m), 4 scarto massimo del baricentro (m), 5 frazione del tempo con un'articolazione a fine corsa, 6 quale articolazione ha l'accelerazione massima, 7 quando
void jp_cinematica(JoiPmc* x, double T, double* u) {
  x->finto = true; for (int i = 0; i < 10; i++) u[i] = 0; int n = (int)(T / x->p->dt); double se = 0, L0[3] = {0}, sz = 0; bool ha = false;
  for (int t = 0; t < n; t++) {
    x->passo(x->p->dt); x->cin(x->q.data()); bool fc = false;
    for (int i = 0; i < NL; i++) { double a = (x->qd[x->dof[i]] - x->qdprec[x->dof[i]]) / x->p->dt; se += a * a; if (fabs(a) > u[1]) { u[1] = fabs(a); u[6] = i; u[7] = t * x->p->dt; } u[2] = fmax(u[2], fabs(x->qd[x->dof[i]])); double v = x->q[x->adr[i]]; if (i >= 17 && (v < x->lo[i] + .011 || v > x->hi[i] - x->par[JP_MARGINE] - .001)) fc = true; }
    for (int l = 0; l < 2; l++) { double pt[3], v[3]; mju_copy3(pt, x->k->xpos + 3 * x->calcn[l]); if (x->bp[l].punta) { mju_mulMatVec3(v, x->k->xmat + 9 * x->calcn[l], x->ball[l]); mju_addTo3(pt, v); } mju_sub3(v, pt, x->bp[l].pos); u[3] = fmax(u[3], mju_norm3(v)); }
    // di quanto il cambio di momento angolare sposterebbe il punto di pressione (m): il piano è fattibile se resta ben dentro il piede
    mju_copy(x->k->qvel, x->qd.data(), x->nv); mj_comVel(x->m, x->k); mj_subtreeVel(x->m, x->k); if (ha) { double a = (x->k->subtree_angmom[0] - L0[0]) / x->p->dt, b = (x->k->subtree_angmom[1] - L0[1]) / x->p->dt, z = sqrt(a * a + b * b) / (x->massa * 9.81); sz += z * z; u[9] = fmax(u[9], z); } mju_copy3(L0, x->k->subtree_angmom); ha = true;
    double v[3]; mju_sub3(v, x->k->subtree_com, x->ci); u[4] = fmax(u[4], mju_norm3(v)); u[5] += fc;
  }
  u[8] = sqrt(sz / n); u[0] = sqrt(se / n / NL); u[5] /= n; x->finto = false;
}
JoiPmc* jp_crea(const mjModel* m, const JoiParametri* p, JoiMotore* s) {
  JoiPmc* x = new JoiPmc(); x->m = m; x->p = p; x->s = s; x->k = mj_makeData(m); x->nq = m->nq; x->nv = m->nv; int nv = m->nv;
  static const double PAR[JP_NPAR] = {JP_DOPPIO, JP_SINGOLO, 0.8, 0.028, 0.019, 2.493, 0.004, 0.07, 0.05, 60, 0.18, 0.5, 20, 0.3, 0.1382, 0.223, 3.051, 1.889, 1.041, 0.618, 0.00514, 0.6336, 0.5, 20, 0, 0.003, 0, 1, 1, 1.25, 0.0316, 64.8, 46.95, 0.02461, 1, 1, 1.182, 1, 0.005, 0.3, 0.04}; memcpy(x->par, PAR, sizeof PAR);
  for (int i = 0; i < NL; i++) { int j = mj_name2id(m, mjOBJ_JOINT, LIBERE[i]); x->dof[i] = m->jnt_dofadr[j]; x->adr[i] = m->jnt_qposadr[j]; x->lo[i] = m->jnt_range[2 * j]; x->hi[i] = m->jnt_range[2 * j + 1]; }
  for (int e = 0; e < m->neq; e++) if (m->eq_type[e] == mjEQ_JOINT && m->eq_obj2id[e] >= 0) { Dip d; int a = m->eq_obj1id[e], b = m->eq_obj2id[e]; d.qa = m->jnt_qposadr[a]; d.da = m->jnt_dofadr[a]; d.qb = m->jnt_qposadr[b]; d.db = m->jnt_dofadr[b]; memcpy(d.c, m->eq_data + e * mjNEQDATA, 5 * sizeof(double)); x->dip.push_back(d); }
  x->ridotto.resize(nv); x->coef.resize(nv); x->P.resize(3 * nv); x->W.resize(3 * nv); x->A.resize(54 * N); x->b.resize(54); x->q.resize(m->nq); x->qd.resize(nv); x->qprec.resize(m->nq); x->qdprec.resize(nv); x->qa.resize(nv);
  x->peso.assign(nv, 1); x->pesi.assign(nv, 1); for (int i = 0; i < 3; i++) x->peso[i] = 0;
  const char* n[2][3] = {{"calcn_r", "toes_r", "thirdmc_r"}, {"calcn_l", "toes_l", "thirdmc_l"}}; for (int l = 0; l < 2; l++) { x->calcn[l] = x->B(n[l][0]); x->toes[l] = x->B(n[l][1]); x->mano[l] = x->B(n[l][2]); } x->torso = x->B("torso"); x->pelvi = x->B("pelvis"); x->massa = m->body_subtreemass[0];
  jp_parti(x, m->key_qpos); return x;
}
void jp_libera(JoiPmc* x) { mj_deleteData(x->k); delete x; }
void jp_piede(JoiPmc* x, int l, double* w) { mju_copy3(w, x->pie[l]); w[3] = x->yaw[l]; w[4] = x->sw == l ? x->arr[0] : 0; w[5] = x->sw == l ? x->arr[1] : 0; w[6] = x->asse[l].x; w[7] = x->asse[l].y; }
double* jp_par(JoiPmc* x) { return x->par; }
void jp_parti(JoiPmc* x, const double* q0) {
  const mjModel* m = x->m; mju_copy(x->q.data(), m->key_qpos, m->nq); x->dipendenti(x->q.data()); x->cin(x->q.data()); mjData* k = x->k;    // le misure del corpo in posa di riposo
  for (int l = 0; l < 2; l++) { double v[3]; mju_copy(x->R0[l], k->xmat + 9 * x->calcn[l], 9); mju_copy(x->Rt[l], k->xmat + 9 * x->toes[l], 9); mju_sub3(v, k->xpos + 3 * x->toes[l], k->xpos + 3 * x->calcn[l]); mju_mulMatTVec3(x->ball[l], x->R0[l], v); x->asse[l] = {v[0], v[1]}; mju_copy3(x->piede0[l], k->xpos + 3 * x->calcn[l]); mju_copy3(x->mano0[l], k->xpos + 3 * x->mano[l]); mju_copy3(x->pie[l], x->piede0[l]); x->yaw[l] = 0; }
  mju_copy(x->torso0, k->xmat + 9 * x->torso, 9); mju_copy(x->pelvi0, k->xmat + 9 * x->pelvi, 9); mju_copy3(x->com0, k->subtree_com); x->terra = x->piede0[0][2]; x->oc = {0, x->com0[1] - x->piede0[0][1]};
  for (int l = 0; l < 2; l++) { int f = x->B(l ? "femur_l" : "femur_r"); double v[3]; mju_sub3(x->anca0[l], k->xpos + 3 * f, x->com0); int g_ = x->B(l ? "tibia_l" : "tibia_r"), h_ = x->B(l ? "talus_l" : "talus_r"); mju_sub3(v, k->xpos + 3 * f, k->xpos + 3 * g_); x->coscia = mju_norm3(v); mju_sub3(v, k->xpos + 3 * g_, k->xpos + 3 * h_); x->stinco = mju_norm3(v); mju_sub3(x->cav0[l], k->xpos + 3 * h_, x->piede0[l]); mju_copy3(x->anca[l], x->anca0[l]); x->femore[l] = f; }
  for (int i = 0; i < NL; i++) x->nom[i] = x->riposo[i] = x->q[x->adr[i]];
  double cg[3]; mju_copy3(cg, x->com0);
  if (q0) {      // può partire ovunque e girato comunque: piedi e baricentro si leggono dalla posa
    mju_copy(x->q.data(), q0, m->nq); x->cin(x->q.data()); mju_copy3(cg, k->subtree_com); cg[2] = x->com0[2]; if (jt_attivo) { double g_[2]; cg[2] = k->subtree_com[2] - x->fondo(cg[0], cg[1], g_); }
    for (int l = 0; l < 2; l++) { double R[9]; mju_mulMatMatT(R, k->xmat + 9 * x->calcn[l], x->R0[l], 3, 3, 3); x->yaw[l] = atan2(R[3], R[0]); x->yaw[l] = x->voltato(R); x->pie[l][0] = k->xpos[3 * x->calcn[l]]; x->pie[l][1] = k->xpos[3 * x->calcn[l] + 1]; x->pie[l][2] = jt_attivo ? x->alta(x->pie[l], x->yaw[l]) : x->piede0[l][2]; }
    if (fabs(x->yaw[1] - x->yaw[0]) > M_PI) x->yaw[1] = x->yaw[0] + angolo(x->yaw[1] - x->yaw[0]);      // voltata verso ±180°: i due piedi si contano dalla stessa parte, se no al primo passo un piede farebbe un giro intero
  }
  mju_zero(x->qd.data(), m->nv); mju_copy3(x->cr, cg); mju_copy3(x->ci, cg); mju_zero3(x->vi); mju_zero3(x->mom); mju_zero3(x->vr); mju_zero3(x->ar); for (int l = 0; l < 2; l++) { Suolo s_ = x->sotto(x->pie[l], x->yaw[l]); mju_copy3(x->nst[l], s_.n); inclina(s_.n, x->Ts[l]); x->taccho[l] = s_.tacco; x->puntaa[l] = s_.punta; } x->salita = x->traverso = 0; x->aper = jt_attivo ? x->apertura(cg[0], cg[1]) : 0; { double g_[2]; x->ci[2] = x->cro = cg[2] + x->fondo(cg[0], cg[1], g_); } x->cammina_ = x->vcam = 0; x->pc_ok = false; memset(x->cer, 0, sizeof x->cer); x->fase = JF_FERMA; x->fase_T = 1e18; x->tf = 0; x->x = x->sw = x->atterra = -1; x->toccato = false; x->passi = 0; x->primo = 1; x->coda.clear(); x->varianti.clear(); x->iv = 0; x->ora = JoiPmc::Variante(); x->resto = 1 << 30; x->seguito.clear(); x->vai = x->fermati = false; x->fuori_n = x->salvati = 0; x->urgente = x->pareggia = false; x->xmax = 0; x->xe = V2(); x->pr = .5 * (x->centro(x->pie[0], x->yaw[0]) + x->centro(x->pie[1], x->yaw[1])); x->p0 = x->pr; x->xr0 = x->pr; x->pv = x->pr;
  mju_zero(x->meta, JM_N); mju_zero(x->me, JM_N); mju_zero(x->mv, JM_N); mju_zero(x->ma_, JM_N); x->mT = 0; memset(&x->ob, 0, sizeof x->ob); memset(x->corr, 0, sizeof x->corr);
  if (x->adattati) { mju_copy(x->par, x->par0, JP_NPAR); x->adattati = false; }      // ogni partenza riparte dai tempi di casa: gli adattamenti al pendio non si sommano
  if (jt_attivo) { mju_copy(x->par0, x->par, JP_NPAR); x->adattati = true; mju_copy3(x->com, cg); x->rip = x->pendio(cg[0], cg[1]); x->adatta(); }
  joi_guida(x->s, guida, x);
}
void jp_cammina(JoiPmc* x, int n, double lungo, double g) { x->vai = false; x->coda.clear(); for (int i = 0; i < n - 1; i++) x->coda.push_back({lungo, g}); x->coda.push_back({0, 0}); }
int jp_vai(JoiPmc* x, double px, double py, double lungo, double g) { x->vai = true; x->riprese = 0; x->fermati = false; x->dove = {px, py}; x->vlungo = lungo; x->vgira = g; if (x->fase == JF_FERMA || x->fase == JF_CHIUDI) { x->programma_vai(); if (x->coda.empty()) x->vai = false; } return (int)x->coda.size(); }
int jp_ferma(const JoiPmc* x) { return x->fase == JF_FERMA && x->coda.empty() && !x->vai && x->xe.x * x->xe.x + x->xe.y * x->xe.y < 9e-4; }
void jp_basta(JoiPmc* x) { if (x->fase == JF_FERMA) { x->coda.clear(); x->vai = false; } else x->fermati = true; }
void jp_posa(JoiPmc* x, const double* meta, double T) { mju_copy(x->meta, meta, JM_N); x->mT = T; }
// Raggiungere un punto con una mano (coordinate del mondo): gli angoli del braccio che ce la portano, dalla posa voluta di adesso; il resto del corpo sta fermo.
// Discesa smorzata da più partenze (il piano dell'omero è mal definito a braccio lungo il fianco); h[4] va in meta; restituisce la distanza che resta (m).
double jp_raggiungi(JoiPmc* x, int l, const double* punto, double* h) {
  static const double PARTENZE[5][4] = {{1.2, .6, -.6, .9}, {1.4, 1.2, -.9, .3}, {.3, .8, 0, .5}, {.6, 1.6, -.3, .4}, {1.7, .9, -1.2, 1.4}};
  double meglio = 1e9; int a = 3 + 7 * l; std::vector<double> q(x->nq); double* J = x->P.data();
  for (int p = 0; p < 5; p++) {
    q = x->q; for (int i = 0; i < 4; i++) q[x->adr[a + i]] = lim(x->riposo[a + i] + PARTENZE[p][i], x->lo[a + i] + .02, x->hi[a + i] - .02);
    double d = 0, e[3];
    for (int g = 0; g < 60; g++) {
      x->dipendenti(q.data()); x->cin(q.data()); mju_sub3(e, punto, x->k->xpos + 3 * x->mano[l]); d = mju_norm3(e); if (d < .004) break;
      if (d > .08) mju_scl3(e, e, .08 / d);
      double E = 1e-5, C[3][4]; mj_jac(x->m, x->k, J, 0, x->k->xpos + 3 * x->mano[l], x->mano[l]);
      for (int i = 0; i < 4; i++) { int g_ = x->dof[a + i]; double q0 = q[x->adr[a + i]]; (void)E; for (int r = 0; r < 3; r++) C[r][i] = J[r * x->nv + g_]; for (const Dip& dp : x->dip) if (dp.db == g_) { double c = dp.c[1] + q0 * (2 * dp.c[2] + q0 * (3 * dp.c[3] + q0 * 4 * dp.c[4])); for (int r = 0; r < 3; r++) C[r][i] += c * J[r * x->nv + dp.da]; } }
      double A[9], y[3]; for (int r = 0; r < 3; r++) for (int c = 0; c < 3; c++) { A[3 * r + c] = r == c ? 4e-4 : 0; for (int i = 0; i < 4; i++) A[3 * r + c] += C[r][i] * C[c][i]; }
      mju_cholFactor(A, 3, 1e-12); mju_cholSolve(y, A, e, 3); for (int i = 0; i < 4; i++) { double v = 0; for (int r = 0; r < 3; r++) v += C[r][i] * y[r]; q[x->adr[a + i]] = lim(q[x->adr[a + i]] + lim(v, -.2, .2), x->lo[a + i] + .02, x->hi[a + i] - .02); }
    }
    double costo = d; for (int i = 0; i < 4; i++) { double v = q[x->adr[a + i]] - x->riposo[a + i]; costo += .004 * v * v; }
    if (costo < meglio) { meglio = costo; for (int i = 0; i < 4; i++) h[i] = q[x->adr[a + i]] - x->riposo[a + i]; h[4] = d; }
  }
  return h[4];
}
// dove metterla in piedi: il punto più vicino a q (posa dritta) in cui i due piedi trovano posto, senza spigoli né troppa pendenza sotto una suola sola.  In dxy lo spostamento (al più 25 cm)
void jp_posto(JoiPmc* x, const double* q, double* dxy) {
  dxy[0] = dxy[1] = 0; if (jt_attivo != 2) return; std::vector<double> q0(q, q + x->nq); x->cin(q0.data()); const mjData* k = x->k; double p[2][3], y[2], meglio = 1e9;
  for (int l = 0; l < 2; l++) { double R[9]; mju_mulMatMatT(R, k->xmat + 9 * x->calcn[l], x->R0[l], 3, 3, 3); y[l] = atan2(R[3], R[0]); mju_copy3(p[l], k->xpos + 3 * x->calcn[l]); }
  for (int i = -10; i <= 10; i++) for (int j = -10; j <= 10; j++) { double dx = .025 * i, dy = .025 * j, c = pow(hypot(dx, dy) / .15, 2), z[2]; if (hypot(dx, dy) > .251) continue;
    for (int l = 0; l < 2; l++) { double a[3] = {p[l][0] + dx, p[l][1] + dy, 0}; Suolo u = x->sotto(a, y[l]); V2 n_ = gira(-y[l], V2{u.n[0], u.n[1]}); double tl = fabs(atan2(n_.x, u.n[2])), ts = fabs(atan2(n_.y, u.n[2])); c += pow(fmax(tl - .10, 0) / .06, 2) + pow(fmax(ts - .17, 0) / .09, 2) + pow(u.spigoli / .010, 2); z[l] = x->alta(a, y[l]); }
    c += pow(fmax(fabs(z[0] - z[1]) - .03, 0) / .02, 2); if (c < meglio) { meglio = c; dxy[0] = dx; dxy[1] = dy; } } }
void jp_in_piedi(JoiPmc* x, double* q) { std::vector<double> q0(q, q + x->nq); double g_[2]; q0[2] += x->fondo(q0[0], q0[1], g_); jp_parti(x, q0.data()); for (int l = 0; l < 2; l++) x->yaw[l] += (l ? 1 : -1) * x->aper; mjData* d = joi_dati(x->s); std::vector<double> a(d->qpos, d->qpos + x->nq), b_(d->qvel, d->qvel + x->nv); x->finto = true; for (int i = 0; i < 150; i++) x->passo(x->p->dt); x->finto = false; mju_copy(q, x->q.data(), x->nq); mju_copy(d->qpos, a.data(), x->nq); mju_copy(d->qvel, b_.data(), x->nv); }
#ifdef JOI_DIAGNOSI
void jp_finto(JoiPmc* x, int f) { x->finto = f; }
void jp_diagnosi(JoiPmc* x);
extern "C" double joi_forza[24];
void traccia(JoiPmc* x) { const mjData* d = joi_dati(x->s); const double* q = d->qpos; double v[3]; jp_diagnosi(x); printf("  fase %d sw %d tf %.2f/%.2f salita %.2f traverso %.2f; com vero-piano cm:", x->fase, x->sw, x->tf, x->fase_T, x->salita, x->traverso); mju_sub3(v, d->subtree_com, x->ci); { double g_[2]; v[2] = d->subtree_com[2] - x->fondo(d->subtree_com[0], d->subtree_com[1], g_) - x->cr[2]; } printf(" %.1f %.1f %.1f; errori articolari:", 100 * v[0], 100 * v[1], 100 * v[2]); for (int i = 0; i < NL; i++) { double e = 57.3 * (q[x->adr[i]] - x->q[x->adr[i]]); if (fabs(e) > 5) printf(" %s %+.0f", LIBERE[i], e); } int sat = 0; for (int i = 0; i < 416 && i < x->m->nu; i++) if (d->act[i] > .95) sat++; printf("; muscoli al massimo %d\n", sat); printf("  forza voluta %.0f %.0f %.0f, prevista %.0f %.0f %.0f, peso di chi è storto: bacino", x->ob.forza[0], x->ob.forza[1], x->ob.forza[2], joi_forza[12], joi_forza[13], joi_forza[14]); { double qv[128]; mj_differentiatePos(x->m, qv, 1, d->qpos, x->q.data()); for (int i = 3; i < 6; i++) printf(" %+.1f", 57.3 * qv[i]); printf(" vel"); for (int i = 3; i < 6; i++) printf(" %+.2f/%+.2f", d->qvel[i], x->qd[i]); printf("\n"); }
  for (int l = 0; l < 2; l++) { double F = 0, P_[3] = {0, 0, 0}, T_[3] = {0, 0, 0}, w_[6], f_[3]; int nc = 0; for (int i = 0; i < d->ncon; i++) { const mjContact* c = d->contact + i; int a = x->m->geom_bodyid[c->geom[0]], b = x->m->geom_bodyid[c->geom[1]], u = a ? a : b; if ((a && b) || (u != x->calcn[l] && u != x->toes[l])) continue; mj_contactForce(x->m, d, i, w_); mju_mulMatTVec3(f_, c->frame, w_); if (!a == 0) mju_scl3(f_, f_, -1); F += fabs(f_[2]); for (int j = 0; j < 3; j++) { P_[j] += c->pos[j] * fabs(f_[2]); T_[j] += f_[j]; } nc++; } if (F > 1) { mju_scl3(P_, P_, 1 / F); V2 cen = x->centro(d->xpos + 3 * x->calcn[l], x->yaw[l]), z = gira(-x->yaw[l], V2{P_[0], P_[1]} - cen), zd = gira(-x->yaw[l], x->cop_[l] - cen); printf("  piede %d: peso %.0f N, punto vero %.1f %.1f cm, voluto %.1f %.1f, forza %.0f %.0f, contatti %d, com dal piede %.1f %.1f\n", l, F, 100 * z.x, 100 * z.y, 100 * zd.x, 100 * zd.y, T_[0], T_[1], nc, 100 * gira(-x->yaw[l], V2{d->subtree_com[0], d->subtree_com[1]} - cen).x, 100 * gira(-x->yaw[l], V2{d->subtree_com[0], d->subtree_com[1]} - cen).y); } } }
void jp_diagnosi(JoiPmc* x) {      // quanto la posa del piano rispetta le richieste, e quali articolazioni sono a fine corsa
  x->cin(x->q.data()); mjData* k = x->k; double w[3], v[3];
  for (int l = 0; l < 2; l++) { double *xp = k->xpos + 3 * x->calcn[l], *xm = k->xmat + 9 * x->calcn[l], pt[3]; mju_copy3(pt, xp); if (x->bp[l].punta) { mju_mulMatVec3(v, xm, x->ball[l]); mju_addTo3(pt, v); } mju_sub3(v, x->bp[l].pos, pt); JoiPmc::rot(xm, x->bp[l].R, w); printf("  piede %d: scarto %.1f %.1f %.1f cm, %.1f gradi; normale %.2f %.2f\n", l, 100 * v[0], 100 * v[1], 100 * v[2], 57.3 * mju_norm3(w), x->nst[l][0], x->nst[l][1]); }
  mju_sub3(v, x->ci, k->subtree_com); printf("  baricentro: %.1f %.1f %.1f cm, relativo %.3f; fine corsa:", 100 * v[0], 100 * v[1], 100 * v[2], x->cr[2]); for (int i = 0; i < NL; i++) { double a = x->q[x->adr[i]]; if (a < x->lo[i] + .035 || a > x->hi[i] - .035) printf(" %s", LIBERE[i]); } printf("\n  gambe:"); for (int i = 17; i < NL; i++) printf(" %.0f", 57.3 * x->q[x->adr[i]]); printf("  busto"); for (int i = 0; i < 3; i++) printf(" %.0f", 57.3 * x->q[x->adr[i]]); printf("\n");
}
#endif
const double* jp_posa_voluta(const JoiPmc* x) { return x->q.data(); }
void jp_stato(const JoiPmc* x, double* u) { double v[16] = {(double)x->fase, (double)x->passi, (double)x->coda.size(), x->com[0], x->com[1], x->yaw[0] + angolo(x->yaw[1] - x->yaw[0]) / 2, sqrt(x->xe.x * x->xe.x + x->xe.y * x->xe.y), x->xmax, x->pv.x, x->pv.y, x->com[2] - x->cro, x->mT, x->ve[0][0], x->ve[0][1], x->ve[1][0], x->ve[1][1]}; memcpy(u, v, sizeof v); }
}
#include "joi_strada.inc"
