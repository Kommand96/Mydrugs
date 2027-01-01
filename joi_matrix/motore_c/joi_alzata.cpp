// Joi 6.9.8 — rialzarsi: vedi joi_alzata.h.  Pose e prove in terreno698/.
#include "joi_alzata.h"
#include "joi_terreno.h"
#include "joi_tendini.h"
#include "joi_alzata_pose.h"
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
#include <algorithm>
namespace {
const double G2R = M_PI / 180;
inline double lim(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
inline double quint(double s) { s = lim(s, 0, 1); return s * s * s * (10 - 15 * s + 6 * s * s); }
inline double angolo(double a) { while (a > M_PI) a -= 2 * M_PI; while (a < -M_PI) a += 2 * M_PI; return a; }
void Rx(double a, double* R) { double c = cos(a), s = sin(a), M[9] = {1, 0, 0, 0, c, -s, 0, s, c}; memcpy(R, M, sizeof M); }
void Rz(double a, double* R) { double c = cos(a), s = sin(a), M[9] = {c, -s, 0, s, c, 0, 0, 0, 1}; memcpy(R, M, sizeof M); }
void inclina(const double* n, double* T) { double x = -n[1], y = n[0], k = 1 / (1 + n[2]), M[9] = {1 - y * y * k, x * y * k, y, x * y * k, 1 - x * x * k, -x, -y, x, n[2]}; memcpy(T, M, sizeof M); }
struct Voce { const char* n; double* p; double b[5], d; char t; }; Voce VOCI[220]; int NVOCI = 0;      // le manopole della strada: il pensiero le muove per cercare un modo che riesca
// ogni tratto della strada ha i suoi valori: 0 da sdraiata alle mani vicino alle ginocchia, 1 il busto sale, 2 il passo in ginocchio, 3 in mezza ginocchia, 4 l'affondo fino in piedi.  Il pensiero li sposta (d) in proporzione ('l') o in più e in meno ('a')
double voce(const char* n, double* p, double v) { Voce& o = VOCI[NVOCI++]; o = {n, p, {v, v, v, v, v}, 0, 'l'}; if (getenv(n)) v = atof(getenv(n)); for (int t = 0; t < 5; t++) { char z[40]; snprintf(z, sizeof z, "%s_%d", n, t); o.b[t] = getenv(z) ? atof(getenv(z)) : v; } return o.b[0]; }
const int TRATTO[12] = {0, 0, 0, 0, 0, 0, 1, 1, 2, 3, 4, 4};
void applica(int t) { for (int i = 0; i < NVOCI; i++) { const Voce& o = VOCI[i]; *o.p = o.t == 'l' ? o.b[t] * exp(o.d) : o.b[t] + o.d; } }
#define PROVA_(n, v) static double n = voce(#n, &n, v);
PROVA_(A_ROTA, 1.6) PROVA_(A_TGOM, 1.6) PROVA_(A_TBAMB, 1.2) PROVA_(A_TALTE, .9) PROVA_(A_MANI, .5) PROVA_(A_TPESO, .5) PROVA_(A_TPASSA, .15) PROVA_(A_TMEZZA, .15) PROVA_(A_SEGUE, 0) PROVA_(A_LARGO, .02) PROVA_(A_OLTRE, .06) PROVA_(A_PLAT, 0) PROVA_(A_S1, .055) PROVA_(A_DCM, .13) PROVA_(A_TSP0, .5) PROVA_(A_TSP1, .35) PROVA_(A_TSP2, .35) PROVA_(A_TSTA, .25) PROVA_(A_TUNI, .3)
PROVA_(A_WF, .18) PROVA_(A_WFZ, .18) PROVA_(A_KD, 2.5) PROVA_(A_KZ, 60) PROVA_(A_WA, 1) PROVA_(A_VIA, 2) PROVA_(A_CONMANI, 1) PROVA_(A_GRIGLIA, 1) PROVA_(A_QUANTI, 4) PROVA_(A_FRA, 1) PROVA_(A_F0, .42) PROVA_(A_F1, .40) PROVA_(A_F2, .36) PROVA_(A_F3, .28) PROVA_(A_F4, .18) PROVA_(A_PBRS, .1) PROVA_(A_PGIN, 1) PROVA_(A_PGL, 1) PROVA_(A_PSPA, 1) PROVA_(A_KPG, 0) PROVA_(A_VBRS, .5) PROVA_(A_TCHI, 1.5) PROVA_(A_TMP, 1.2) PROVA_(A_TMS, .3) PROVA_(A_TMG, .5) PROVA_(A_TMZ, 2.2) PROVA_(A_TMF, .4) PROVA_(A_MLASC, .5) PROVA_(A_TMD, .3) PROVA_(A_CARST, 30) PROVA_(A_ASP, 0) PROVA_(A_TRAC, .6) PROVA_(A_TSEG, .2) PROVA_(A_KMAN, 8) PROVA_(A_KPIE, 6) PROVA_(A_MSPR, 0) PROVA_(A_MXR, .23) PROVA_(A_MXL, .15) PROVA_(A_TMR, .4) PROVA_(A_TMV, .1) PROVA_(A_MPA, .02) PROVA_(A_MYPO, .40) PROVA_(A_TMAN, 1.) PROVA_(A_CHIY, 0) PROVA_(A_TCHY, 0) PROVA_(A_TMPO, .3) PROVA_(A_MAL, .05) PROVA_(A_WPM, .1) PROVA_(A_MGIU, .015) PROVA_(A_CX, 0) PROVA_(A_CY, 0) PROVA_(A_TDRI, 1.2) PROVA_(A_INDD, 0) PROVA_(A_WRD, 2) PROVA_(A_WSCD, 1) PROVA_(A_PSCH, 1) PROVA_(A_LARGHE, 20) PROVA_(A_NMANI, 4) PROVA_(A_M1, .52) PROVA_(A_M2, .36) PROVA_(A_M3, .26) PROVA_(A_M4, .26) PROVA_(A_MLAR, .16) PROVA_(A_MALZA, .05) PROVA_(A_MLAT, .025) PROVA_(A_TSPO, .5) PROVA_(A_PBRA, 3) PROVA_(A_GOBBA, 25) PROVA_(A_WCZ, 4) PROVA_(A_WCA, 10) PROVA_(A_ALTI, 0) PROVA_(A_INDI, 0) PROVA_(A_FERMA, .8) PROVA_(A_WSCH, .35) PROVA_(A_WRA, 3) PROVA_(A_VBR, 4) PROVA_(A_TRACC, 2) PROVA_(A_MC, .34) PROVA_(A_RESTA, 1) PROVA_(A_FUORI, 0) PROVA_(A_CARICO, 120) PROVA_(A_AMAX, .26) PROVA_(A_DCM2, .1) PROVA_(A_OLTRE2, .08) PROVA_(A_PLAT2, .0) PROVA_(A_S2, .045) PROVA_(A_ANTI2, .005) PROVA_(A_ANTI, .02) PROVA_(A_PARIA, 20) PROVA_(A_PGAMBA, 1) PROVA_(A_VUOTO, .1) PROVA_(A_ERR, .2) PROVA_(A_ATTESA, .8) PROVA_(A_CAV, 34) PROVA_(A_WPOS, 1) PROVA_(A_WROT, 3) PROVA_(A_WLAT, 20) PROVA_(A_TETTO, .25) PROVA_(A_PDITA, .3) PROVA_(A_PMANO, 1) PROVA_(A_PPUNTA, 1)
const char* LIBERE[] = {"flex_extension", "lat_bending", "axial_rotation",
  "elv_angle_r", "shoulder_elv_r", "shoulder_rot_r", "elbow_flexion_r", "pro_sup_r", "deviation_r", "flexion_r", "elv_angle_l", "shoulder_elv_l", "shoulder_rot_l", "elbow_flexion_l", "pro_sup_l", "deviation_l", "flexion_l",
  "hip_flexion_r", "hip_adduction_r", "hip_rotation_r", "knee_angle_r", "ankle_angle_r", "subtalar_angle_r", "mtp_angle_r", "hip_flexion_l", "hip_adduction_l", "hip_rotation_l", "knee_angle_l", "ankle_angle_l", "subtalar_angle_l", "mtp_angle_l"};
const int NL = sizeof(LIBERE) / sizeof(*LIBERE), N = 6 + NL;
// Le pose chiave, simmetriche: beccheggio del bacino, sua altezza, schiena, poi braccio (7) e gamba (7) in gradi. Trovate con la cinematica del corpo vero (terreno698/strumenti/pose.py):
// nessuna parte sotto terra, i punti d'appoggio a terra, baricentro dentro l'appoggio, angoli lontani dai fine corsa.
struct Chiave { double becc, alt, schiena, braccio[7], gamba[7]; };
const Chiave K_PRONA = {85.8, .050, -2.2, {-46.5, 75.3, 1.6, 126.8, -7.9, 17, -22.7}, {7.3, 0, 0, 27.2, 25.7, 0, 28.5}},
  K_GOMITI = {95.5, .363, -8.9, {67.1, 126.4, -.7, 82.4, -32.6, .5, .4}, {107.1, .3, 0, 115, 25.7, 0, 28.5}},
  K_BAMBINA = {62.7, .406, -14.3, {98.9, 114.5, 8.9, 12, 17.1, .3, 1}, {75.3, 2.6, 0, 118.9, 28.4, 1.6, 28.6}},      // le braccia si distendono, le mani restano dove sono
  K_MANI[3] = {{61.9, .408, -10.6, {97.2, 92.4, 6.5, 12, 12.4, .2, .7}, {74.1, 1.1, 0, 118.9, 28.5, .6, 28.6}},      // a braccia quasi dritte le mani camminano indietro: su una mano sola non si cede, perché il gomito non lavora
               {53.9, .419, -14.4, {96, 80.5, 9.2, 12, 22.9, 0, -1.4}, {67.2, 5.2, 0, 118.9, 28.3, 3.8, 28.6}},
               {51.9, .420, -14.7, {97.4, 68.2, 6.9, 12, 2.1, -2.8, -4.7}, {67, 6, 0, 118.9, 28, 12.9, 28.7}}};
struct Dip { int qa, da, qb, db; double c[5]; };
struct Punto { double c[3]; int corpo; double loc[3], da[3], a[3], w, alza, t0, t1, dal, al; bool attivo, nato; };      // un punto del corpo che va da `da` ad `a` (nel mondo) fra t0 e t1 della fase, alzandosi di `alza`; conta solo da `dal` ad `al`
}  // namespace

static double CORR[32][10]; static int corr_letta = 0;
struct JoiAlzata {
  const mjModel* m; const JoiParametri* p; JoiMotore* s; mjData* k; int nq, nv, dof[NL], adr[NL], calcn[2], toes[2], tib[2], mano[2], torso, pelvi, omero[2]; double lo[NL], hi[NL]; std::vector<Dip> dip; std::vector<int> ridotto, dita, ddita; std::vector<double> coef, P, W, A, b, q, qd, qprec, qdprec, qa, peso, qr;
  double pelvi0[9], torso0[9], R0[2][9], riposo[NL]; int fase, tentativi, passo_n; double tf, fase_T, h, rho0, lato; double nom[NL], nomda[NL], noma[NL], pugno, pugno_a;
  Punto pt[20]; int npt; double Rpel[9], Rda[9], Ra[9], wR; double cda[3], ca[3], wC[3], wL, lda, la_;      // wL, lda, la_: il baricentro di lato (peso, da, a)
  bool rot_libera; double errore, incl, rho, alt; JoiObiettivi ob; bool finita;
  int B(const char* n) const { return mj_name2id(m, mjOBJ_BODY, n); }
  void dipendenti(double* q_) const { for (int g = 0; g < 3; g++) for (const Dip& d : dip) { double x = q_[d.qb]; q_[d.qa] = d.c[0] + x * (d.c[1] + x * (d.c[2] + x * (d.c[3] + x * d.c[4]))); } }
  void cin(const double* q_) { mju_copy(k->qpos, q_, nq); int g = joi_gancio_cinematica; joi_gancio_cinematica = 2; mj_kinematics(m, k); joi_gancio_cinematica = g; mj_comPos(m, k); }
  static void rot(const double* R, const double* Rt, double* w) { double E[9]; mju_mulMatMatT(E, Rt, R, 3, 3, 3); w[0] = (E[7] - E[5]) / 2; w[1] = (E[2] - E[6]) / 2; w[2] = (E[3] - E[1]) / 2; double c = (E[0] + E[4] + E[8] - 1) / 2, n = mju_norm3(w), g = n > 1e-9 ? atan2(n, c) / n : 1; for (int i = 0; i < 3; i++) w[i] *= g; }
  void riga(const double* J, const double* err, const double* w) {
    for (int a = 0; a < 3; a++) if (w[a] > 0) { size_t r = b.size(); A.resize((r + 1) * N, 0.); double* o = &A[r * N]; for (int i = 0; i < N; i++) o[i] = 0; for (int d = 0; d < nv; d++) if (ridotto[d] >= 0) o[ridotto[d]] += w[a] * J[a * nv + d] * coef[d]; b.push_back(w[a] * err[a]); }
  }
  void bersaglio(const Punto& u, double* o) const { double s = quint((tf - u.t0) / fmax(u.t1 - u.t0, .01)); for (int i = 0; i < 3; i++) o[i] = u.da[i] + s * (u.a[i] - u.da[i]) + u.c[i]; o[2] += u.alza * 16 * s * s * (1 - s) * (1 - s); }
  // la posa che rispetta appoggi, orientamento del bacino e baricentro, il più vicino possibile alla posa chiave
  void inversa(int giri) {
    for (int g = 0; g < giri; g++) {
      cin(q.data()); for (int d = 0; d < nv; d++) { ridotto[d] = -1; coef[d] = 0; } for (int i = 0; i < 6; i++) { ridotto[i] = i; coef[i] = 1; } for (int i = 0; i < NL; i++) { ridotto[dof[i]] = 6 + i; coef[dof[i]] = 1; }
      for (int z = 0; z < 3; z++) for (const Dip& d : dip) { double x = q[d.qb]; ridotto[d.da] = ridotto[d.db]; coef[d.da] = (d.c[1] + x * (2 * d.c[2] + x * (3 * d.c[3] + x * 4 * d.c[4]))) * coef[d.db]; }
      A.clear(); b.clear(); double e[3], w3[3];
      for (int i = 0; i < npt; i++) if (pt[i].attivo) { double x[3], t[3], v[3]; mju_mulMatVec3(v, k->xmat + 9 * pt[i].corpo, pt[i].loc); mju_add3(x, k->xpos + 3 * pt[i].corpo, v); bersaglio(pt[i], t); mju_sub3(e, t, x); for (int j = 0; j < 3; j++) { e[j] = lim(e[j], -.05, .05); w3[j] = pt[i].w; } mj_jac(m, k, P.data(), 0, x, pt[i].corpo); riga(P.data(), e, w3); }
      if (wR > 0) { mj_jac(m, k, 0, W.data(), k->xpos + 3 * pelvi, pelvi); rot(k->xmat + 9 * pelvi, Rpel, e); for (int j = 0; j < 3; j++) { e[j] = lim(e[j], -.2, .2); w3[j] = wR; } riga(W.data(), e, w3); }
      if (wC[0] > 0 || wC[2] > 0) { mj_jacSubtreeCom(m, k, P.data(), 0); double s_ = quint(tf / fase_T); for (int j = 0; j < 3; j++) e[j] = lim(cda[j] + s_ * (ca[j] - cda[j]) - k->subtree_com[j], -.05, .05); riga(P.data(), e, wC); }
      if (wL > 0) { mj_jacSubtreeCom(m, k, P.data(), 0); double cx = cos(h), sx = sin(h), x_ = lda + quint(tf / (fase == JA_RACCOLTA ? A_TSPO * fase_T : fase_T)) * (la_ - lda) + viva[0]; for (int d = 0; d < nv; d++) W[d] = cx * P[d] + sx * P[nv + d]; e[0] = lim(x_ - di_lato(k->subtree_com), -.04, .04); e[1] = e[2] = 0; w3[0] = wL; w3[1] = w3[2] = 0; riga(W.data(), e, w3); }
      static thread_local double H[N * N], h_[N], L_[N * N]; memset(H, 0, sizeof H); memset(h_, 0, sizeof h_); int r = (int)b.size();
      for (int t = 0; t < r; t++) { const double* o = &A[(size_t)t * N]; for (int i = 0; i < N; i++) if (o[i] != 0) { h_[i] += o[i] * b[t]; for (int j = 0; j <= i; j++) H[i * N + j] += o[i] * o[j]; } }
      for (int i = 0; i < N; i++) { const double wn = i >= 6 && i < 9 ? (fase == JA_ALTE ? A_WSCH : fase == JA_DRITTA ? A_WSCD : .35) : .35; H[i * N + i] += 1e-4 + (i >= 6 ? wn * wn : 0); if (i >= 6) h_[i] += wn * wn * lim(nom[i - 6] - q[adr[i - 6]], -.1, .1); for (int j = 0; j < i; j++) H[j * N + i] = H[i * N + j]; }
      double dv[N], b_[N], fisso[N]; bool fermo[N] = {false};
      for (int giro = 0; giro < 5; giro++) { memcpy(L_, H, sizeof L_); memcpy(b_, h_, sizeof b_);
        for (int c = 6; c < N; c++) if (fermo[c]) for (int i = 0; i < N; i++) if (!fermo[i]) b_[i] -= H[i * N + c] * fisso[c];
        for (int c = 6; c < N; c++) if (fermo[c]) { for (int i = 0; i < N; i++) L_[i * N + c] = L_[c * N + i] = 0; L_[c * N + c] = 1; b_[c] = fisso[c]; }
        mju_cholFactor(L_, N, 1e-12); mju_cholSolve(dv, L_, b_, N); bool altro = false;
        for (int i = 6; i < N; i++) if (!fermo[i]) { double x0 = q[adr[i - 6]], a = (i == 6 && fase == JA_ALTE && A_CONMANI <= 0 ? fmax(lo[0], fmin(-A_GOBBA * G2R, schiena0)) : lo[i - 6]) + .02, c = hi[i - 6] - .02; if (x0 + dv[i] < a - 1e-6) { fermo[i] = altro = true; fisso[i] = lim(a - x0, -.1, .1); } else if (x0 + dv[i] > c + 1e-6) { fermo[i] = altro = true; fisso[i] = lim(c - x0, -.1, .1); } }
        if (!altro) break; }
      double mx = 0; for (int i = 0; i < N; i++) mx = fmax(mx, fabs(dv[i])); if (mx > .12) for (int i = 0; i < N; i++) dv[i] *= .12 / mx;
      std::vector<double>& v = P; mju_zero(v.data(), nv); for (int i = 0; i < 6; i++) v[i] = dv[i]; for (int i = 0; i < NL; i++) v[dof[i]] = dv[6 + i]; mj_integratePos(m, q.data(), v.data(), 1.0); dipendenti(q.data());
    }
  }
  void terreno(double x, double y, double* n) const { double g[2] = {0, 0}; if (jt_attivo) jt_media(x, y, .3, g); double c = 1 / sqrt(1 + g[0] * g[0] + g[1] * g[1]); n[0] = -g[0] * c; n[1] = -g[1] * c; n[2] = c; }
  double quota(double x, double y) const { return jt_attivo ? jt_quota(x, y, 0) : 0; }
  // come sta il corpo vero: direzione della testa, quanto è inclinato il busto (0 dritto, 90 disteso) e quanto è girato attorno all'asse lungo (0 a pancia in giù, ±180 supino)
  void guarda() {
    const mjData* d = joi_dati(s); double M[9], n[3], T[9], u[3], f[3]; mju_mulMatMatT(M, d->xmat + 9 * pelvi, pelvi0, 3, 3, 3); terreno(d->xpos[3 * pelvi], d->xpos[3 * pelvi + 1], n); inclina(n, T);
    double a[3] = {M[2], M[5], M[8]}, c[3] = {-M[1], -M[4], -M[7]}; mju_mulMatTVec3(u, T, a); mju_mulMatTVec3(f, T, c); incl = acos(lim(u[2], -1, 1));
    double oz = sqrt(u[0] * u[0] + u[1] * u[1]); if (fase < JA_ALTE || fase == JA_FATTO) { if (u[2] < .5) h = atan2(u[0], -u[1]); else h = atan2(f[0], -f[1]); } (void)oz; double L[9], X[9], Z[9]; Rx(M_PI / 2, X); Rz(h, Z); mju_mulMatMat(L, Z, X, 3, 3, 3); double g[3]; mju_mulMatTVec3(g, L, f); rho = atan2(g[0], -g[1]);
    alt = d->xpos[3 * pelvi + 2] - quota(d->xpos[3 * pelvi], d->xpos[3 * pelvi + 1]);
  }
  void orienta(double becc, double r, double* R) const { double n[3], T[9], X[9], Z[9], Y[9], a[9], b_[9], c[9]; terreno(k->xpos[3 * pelvi], k->xpos[3 * pelvi + 1], n); inclina(n, T); Rx(becc, X); Rz(h, Z); Rz(r, Y); mju_mulMatMat(a, Z, X, 3, 3, 3); mju_mulMatMat(b_, a, Y, 3, 3, 3); mju_mulMatMat(c, T, b_, 3, 3, 3); mju_mulMatMat(R, c, pelvi0, 3, 3, 3); }
  void chiave(const Chiave& c, double* o) const { o[0] = c.schiena * G2R; o[1] = o[2] = 0; for (int l = 0; l < 2; l++) for (int i = 0; i < 7; i++) { o[3 + 7 * l + i] = c.braccio[i] * G2R; o[17 + 7 * l + i] = (i == 1 ? -A_LARGHE : c.gamba[i]) * G2R; } }
  // inizio di una fase: il piano riparte dal corpo vero
  void vai(int f, double T) { const mjData* d = joi_dati(s); vuoto_l = -1; fase = f; tf = 0; fase_T = T; mju_copy(q.data(), d->qpos, nq); mju_copy(qprec.data(), d->qpos, nq); mju_copy(qd.data(), d->qvel, nv); for (int i = 0; i < NL; i++) q[adr[i]] = lim(q[adr[i]], lo[i] + .01, hi[i] - .01); cin(q.data()); npt = 0; wR = 0; wL = 0; mju_zero3(wC); rot_libera = false; for (int i = 0; i < NL; i++) nomda[i] = nom[i] = noma[i] = q[adr[i]]; mju_copy(Rda, k->xmat + 9 * pelvi, 9); mju_copy(Ra, Rda, 9); mju_copy3(cda, k->subtree_com); mju_copy3(ca, cda); std::fill(peso.begin(), peso.end(), 1.); }
  Punto& punto(int corpo, const double* loc, double w) { Punto& u = pt[npt++]; u.corpo = corpo; mju_copy3(u.loc, loc); double v[3]; mju_mulMatVec3(v, k->xmat + 9 * corpo, loc); mju_add3(u.da, k->xpos + 3 * corpo, v); mju_copy3(u.a, u.da); u.w = w; u.alza = 0; u.t0 = 0; u.t1 = fase_T; u.dal = 0; u.al = 1e9; u.attivo = u.nato = true; mju_zero3(u.c); return u; }
  void avanti(double* o, double k_) const { o[0] += k_ * sin(h); o[1] += -k_ * cos(h); }      // k metri verso la testa
  double di_lato(const double* a) const { return a[0] * cos(h) + a[1] * sin(h); }
  double lungo(const double* a, const double* b_) const { return (a[0] - b_[0]) * sin(h) - (a[1] - b_[1]) * cos(h); }      // di quanto a sta più avanti di b
  double zero[3] = {0, 0, 0};
  void prossima() {
    guarda(); const double PI = M_PI;
    switch (fase) {
      case JA_GIU: if (fabs(rho) > 40 * G2R || incl < 50 * G2R) { rho0 = rho; vai(JA_GIRA, fmax(fabs(rho) / A_ROTA, .6)); comincia_giro(); break; }      // fallthrough
      case JA_GIRA: comincia_prona(); break;
      case JA_PRONA: comincia_gomiti(); break;
      case JA_GOMITI: if (A_VIA < 1) comincia_alte(); else comincia_bambina(); break;
      case JA_BAMBINA: if (A_VIA > 1) comincia_raccolta(); else comincia_alte(); break;
      case JA_RACCOLTA: if (passi_mani < (int)A_NMANI) comincia_raccolta(); else comincia_alte(); break;
      case JA_ALTE: if (A_CONMANI > 0) comincia_piede_mani(); else comincia_dritta(); break;
      case JA_DRITTA: comincia_piede(); break;
      case JA_PIEDE: if (A_CONMANI > 0 || A_GRIGLIA > 0) comincia_mezza(); else comincia_su(); break;
      case JA_MEZZA: comincia_su(); break;
      default: fase = JA_FATTO; finita = true; break;
    } (void)PI;
  }
  void comincia_giro() { applica(0); lato = rho0 > 0 ? 1 : -1; pugno_a = 1; }
  void comincia_prona() { vai(JA_PRONA, 1.0); chiave(K_PRONA, noma); orienta(K_PRONA.becc * G2R, 0, Ra); wR = 5; pugno_a = 1; }
  void mani(double w) { for (int l = 0; l < 2; l++) { Punto& u = punto(mano[l], zero, w); u.a[2] = quota(u.a[0], u.a[1]) + .045; } }
  void ginocchia(double w) { for (int l = 0; l < 2; l++) { Punto& u = punto(tib[l], zero, w); u.a[2] = quota(u.a[0], u.a[1]) + .062; } }
  void comincia_gomiti() { applica(0); vai(JA_GOMITI, A_TGOM); chiave(K_GOMITI, noma); orienta(K_GOMITI.becc * G2R, 0, Ra); wR = 3; mani(8); ginocchia(20); centra(tib, -1); }      // il bacino va indietro sopra i talloni, il busto si appoggia sugli avambracci
  void comincia_bambina() { applica(0); vai(JA_BAMBINA, A_TBAMB); chiave(K_BAMBINA, noma); orienta(K_BAMBINA.becc * G2R, 0, Ra); wR = 3; ginocchia(20); mani(8); passi_mani = 0; }
  int passi_mani, mano_su;      // quale mano si sposta (−1: nessuna)
  // una mano alla volta torna verso le ginocchia: prima il peso va un po' verso la mano che resta giù, poi l'altra si stacca, e si riposa a `v` metri dalle ginocchia
  void comincia_raccolta() { applica(0); const double v[4] = {A_M1, A_M2, A_M3, A_M4}; int l = mano_su = passi_mani & 1, n = passi_mani++; double t = lim((.74 - .5 * (v[n] + (n ? v[n - 1] : .74))) / .40, 0, 1) * 3; int a_ = (int)lim(floor(t), 0, 2); double z = t - a_; const Chiave &c0 = a_ ? K_MANI[a_ - 1] : K_BAMBINA, &c1 = K_MANI[a_];
    vai(JA_RACCOLTA, A_TRACC); double o[NL]; chiave(c0, noma); chiave(c1, o); for (int i = 0; i < NL; i++) noma[i] += z * (o[i] - noma[i]); orienta((c0.becc + z * (c1.becc - c0.becc)) * G2R, 0, Ra); wR = 3; ginocchia(20);
    double g[3]; for (int i = 0; i < 3; i++) g[i] = .5 * (k->xpos[3 * tib[0] + i] + k->xpos[3 * tib[1] + i]); Punto& f = punto(mano[1 - l], zero, 12); f.a[2] = quota(f.a[0], f.a[1]) + .045; f.t1 = .2; Punto& u = punto(mano[l], zero, 12); mju_copy3(u.a, g); avanti(u.a, v[n]); double sp = (l ? 1 : -1) * A_MLAR + (n >= 2 ? A_MSPR * (specchio ? -1 : 1) : 0); u.a[0] += sp * cos(h); u.a[1] += sp * sin(h); u.a[2] = quota(u.a[0], u.a[1]) + .045; u.alza = A_MALZA; u.t0 = A_TSPO * fase_T; u.t1 = .95 * fase_T;
    lda = di_lato(k->subtree_com); la_ = di_lato(g) + (l ? -1 : 1) * A_MLAT; wL = A_WLAT; puntate(); }
  // di lato il baricentro va al centro dell'appoggio: mani da una parte, piedi o ginocchia (o il solo piede che resta giù) dall'altra; t: quanto è vicino alle mani
  void centra(const int* dietro, int l_su) { double m_[3] = {0, 0, 0}, p_[3] = {0, 0, 0}, w = 0; for (int i = 0; i < 2; i++) { const double* a = k->xpos + 3 * mano[i]; const double* b_ = k->xpos + 3 * dietro[i]; for (int z = 0; z < 3; z++) m_[z] += .5 * a[z]; if (i == l_su) continue; for (int z = 0; z < 3; z++) p_[z] += b_[z]; w++; } for (int z = 0; z < 3; z++) p_[z] /= w;
    double t = lim(lungo(k->subtree_com, p_) / fmax(lungo(m_, p_), .1), 0, 1); lda = di_lato(k->subtree_com); la_ = di_lato(p_) * (1 - t) + di_lato(m_) * t; wL = A_WLAT; }
  void puntate() { for (int l = 0; l < 2; l++) { noma[17 + 7 * l + 5] = A_CAV * G2R; noma[17 + 7 * l + 6] = 28 * G2R; Punto& u = punto(toes[l], zero, 10); u.a[2] = quota(u.a[0], u.a[1]) + .020; } }      // le punte puntate a terra dietro le ginocchia: serviranno per spingere
  // --- da in ginocchio a in piedi: una curva che passa per le pose chiave (Hermite), con gli appoggi che cambiano per strada
  int np; bool specchio; bool sosta[14], partito; int nvoli = 0; double voli[4][2], attesa_, tn[14], VJ[14][NL], VR[14][3], VC[14][3], PJ[NL], PR[3], PC[3];      // tappe; velocità di partenza
  int vuoto_l; double vuoto_da, vuoto_a;      // il piede in volo, e da quando a quando
  double tsc = 0, x0c = 0, ts0, ts1, s1_, v1_, om, p_lat, D_, xr, vr, arrivo, verso, arr_min, arr_max, arr_piu; bool ss; int ia[2];      // il passo in ginocchio: da ts0 a ts1 un ginocchio solo; di lato il baricentro cade come un pendolo rovesciato
  static const Posa& posa(const char* n) { for (const Posa& a : POSE) if (!strcmp(a.nome, n)) return a; return POSE[0]; }
  int lato_(int l) const { return specchio ? 1 - l : l; }      // 0: il lato del piede che va avanti
  void nel_mondo(const double* rif, const double* a, const double* b_, double* o) const { double x = (a[0] - b_[0]) * (specchio ? -1 : 1), y = a[1] - b_[1]; o[0] = rif[0] + cos(h) * x - sin(h) * y; o[1] = rif[1] + sin(h) * x + cos(h) * y; }
  void strada(int f, double T) { vai(f, T); np = 0; tsc = 0; partito = true; attesa_ = 0; racc_da = -1; vuoto_a_terra = 1e9; nvoli = 0; for (bool& z : sosta) z = false; tn[0] = 0; mju_copy(VJ[0], nomda, NL); mju_copy3(VC[0], cda); { const mjData* d = joi_dati(s); for (int i = 0; i < NL; i++) PJ[i] = d->qvel[dof[i]]; mju_zero3(PR); mj_jacSubtreeCom(m, k, P.data(), 0); mju_mulMatVec(PC, P.data(), d->qvel, 3, nv); ts0 = ts1 = 1e9; } double Z[9], a[9], M[9]; Rz(h, Z); mju_mulMatTMat(a, Z, Rda, 3, 3, 3); mju_mulMatMatT(M, a, pelvi0, 3, 3, 3); VR[0][1] = -asin(lim(M[6], -1, 1)); VR[0][0] = atan2(M[7], M[8]); VR[0][2] = atan2(M[3], M[0]); wR = 1.5; wC[0] = wC[1] = 10; wC[2] = 4; }
  // un'altra posa sulla strada, dopo dt; il baricentro si conta da `rif` (dove quel punto è nella posa: `rp`)
  // correzioni trovate con la ricerca: per ogni posa bacino x y z (gradi), baricentro x y z (cm), gamba che va avanti: anca (flessione, adduzione), ginocchio, caviglia (gradi)
  static const double* corr(int i) { if (!corr_letta) { corr_letta = 1; const char* f = getenv("A_DP"); if (f && *f) { char* e = (char*)f; for (int k = 0; k < 320 && *e; k++) { CORR[k / 10][k % 10] = strtod(e, &e); while (*e == ',' || *e == ' ') e++; } } } return CORR[i]; }
  // la posa dell'affondo per un piede atterrato a (x, y) dal ginocchio d'appoggio (x negativo: in fuori), interpolata fra quelle calcolate
  static Posa affondo(int q, double x, double y) { int i = x < GRI_X[1] ? 1 : 0, j = y < GRI_Y[1] ? 1 : 0; double u = lim((x - GRI_X[i]) / (GRI_X[i + 1] - GRI_X[i]), -.15, 1.15), v = lim((y - GRI_Y[j]) / (GRI_Y[j + 1] - GRI_Y[j]), -.15, 1.15), w[4] = {(1 - u) * (1 - v), (1 - u) * v, u * (1 - v), u * v}; const Posa* P_[4] = {&GRIGLIA[i][j][q], &GRIGLIA[i][j + 1][q], &GRIGLIA[i + 1][j][q], &GRIGLIA[i + 1][j + 1][q]}; Posa o = *P_[0]; double* z = o.becc; const int n = (int)((sizeof(Posa) - offsetof(Posa, becc)) / sizeof(double)); for (int a = 0; a < n; a++) { z[a] = 0; for (int b_ = 0; b_ < 4; b_++) z[a] += w[b_] * P_[b_]->becc[a]; } return o; }
  // dove sta il piede davanti rispetto al ginocchio d'appoggio, nel verso della strada
  void dove_piede(double* o) const { int d_ = lato_(0), s_ = 1 - d_; double x = k->xpos[3 * calcn[d_]] - k->xpos[3 * tib[s_]], y = k->xpos[3 * calcn[d_] + 1] - k->xpos[3 * tib[s_] + 1]; o[0] = (cos(h) * x + sin(h) * y) * (specchio ? -1 : 1); o[1] = -sin(h) * x + cos(h) * y; }
  double pdx = -.3, pdy = -.18;
  // il baricentro dell'ultima tappa aggiunta: a frazione f della linea che va dal mezzo del piede davanti alla punta di quello dietro (i piedi dove sono davvero), più le correzioni della posa
  void fra_i_piedi(double f, int q_) { int d_ = lato_(0), s_ = 1 - d_; const double *c = k->xpos + 3 * calcn[d_], *t = k->xpos + 3 * toes[d_], *u = k->xpos + 3 * toes[s_]; const double* K = corr(26 + q_); double dx = .01 * K[3] * (specchio ? -1 : 1), dy = .01 * K[4]; for (int i = 0; i < 2; i++) { double a = c[i] + .72 * (t[i] - c[i]); VC[np][i] = a + f * (u[i] - a); } VC[np][0] += cos(h) * dx - sin(h) * dy; VC[np][1] += sin(h) * dx + cos(h) * dy; }
  void tappa(const char* nome, double dt, const double* rif, const double* rp) { tappa(posa(nome), dt, rif, rp); }
  int quale = -1;      // quale posa dell'affondo (per le sue correzioni)
  void tappa(const Posa& a, double dt, const double* rif, const double* rp) { int i = ++np; tn[i] = tn[i - 1] + dt; for (int j = 0; j < 3; j++) { VJ[i][j] = a.giu[j] * G2R * (specchio && j ? -1 : 1); VR[i][j] = a.becc[j] * G2R * (specchio && j ? -1 : 1); } for (int l = 0; l < 2; l++) { int o = specchio ? 1 - l : l; for (int j = 0; j < 7; j++) { VJ[i][3 + 7 * l + j] = a.giu[3 + 7 * o + j] * G2R; VJ[i][17 + 7 * l + j] = a.giu[17 + 7 * o + j] * G2R; } } static const double nulla[10] = {0}; const double* K = &a >= POSE && &a < POSE + sizeof POSE / sizeof *POSE ? corr((int)(&a - POSE)) : quale >= 0 ? corr(26 + quale) : nulla; for (int j = 0; j < 3; j++) VR[i][j] += K[j] * G2R * (specchio && j ? -1 : 1); double c[3] = {a.com[0] + .01 * K[3], a.com[1] + .01 * K[4], a.com[2] + .01 * K[5]}; { static const int qg[4] = {0, 1, 3, 4}; int l = specchio ? 1 : 0; for (int j = 0; j < 4; j++) { double& z = VJ[i][17 + 7 * l + qg[j]]; z = lim(z + K[6 + j] * G2R, lo[17 + 7 * l + qg[j]] + .02, hi[17 + 7 * l + qg[j]] - .02); } } nel_mondo(rif, c, rp, VC[i]); VC[i][2] = quota(rif[0], rif[1]) + c[2]; fase_T = tn[i]; }
  void curva(const double* v, const double* v0, int passo_, int n, double t, double* o) const { int i = 0; while (i < np - 1 && t > tn[i + 1]) i++; double H = tn[i + 1] - tn[i], z = lim((t - tn[i]) / H, 0, 1), z2 = z * z, z3 = z2 * z; for (int j = 0; j < n; j++) { auto V = [&](int a) { return v[a * passo_ + j]; }; auto D = [&](int a) { return a <= 0 ? v0[j] : a >= np || sosta[a] ? 0. : (V(a + 1) - V(a - 1)) / (tn[a + 1] - tn[a - 1]); }; o[j] = (2 * z3 - 3 * z2 + 1) * V(i) + (z3 - 2 * z2 + z) * H * D(i) + (3 * z2 - 2 * z3) * V(i + 1) + (z3 - z2) * H * D(i + 1); } }
  void appoggio(int corpo, double w, double z, double dal, double al) { Punto& u = punto(corpo, zero, w); u.a[2] = quota(u.a[0], u.a[1]) + z; u.t1 = .25; u.dal = dal; u.al = al; }
  void atterra(int corpo, double w, const double* rif, const double* a, const double* b_, double dal, double al) { Punto& u = punto(corpo, zero, w); nel_mondo(rif, a, b_, u.a); u.a[2] = quota(u.a[0], u.a[1]) + a[2]; u.dal = dal; u.al = 1e9; u.t0 = dal; u.t1 = al; u.nato = false; }
  double viva[8] = {0}, viva_a[8] = {0};      // spostamenti dal vivo: baricentro di lato, avanti, in su (m); bacino: beccheggio, rollio, imbardata (rad); fretta (logaritmo)
  double racc_da = -1, vuoto_a_terra = 1e9, scarto[NL], mh0[2] = {-1, -1}, mh1[2] = {-1, -1}, scarico = 0, schiena0;      // in che posizione era la schiena quando il busto comincia a salire: il piano non la incurva più di così (o di A_GOBBA)
  // le mani restano a terra: il bacino sale sopra le ginocchia e la schiena resta curva.  Tre appoggi larghi, niente equilibrio da rincorrere
  void comincia_chino() { specchio = false; strada(JA_ALTE, A_TCHI); const Posa& a = posa("chino"); double r[3], rp[3] = {0, a.gin[1], 0}, c[3] = {0, a.com[1], a.com[2]}; for (int i = 0; i < 3; i++) r[i] = .5 * (k->xpos[3 * tib[0] + i] + k->xpos[3 * tib[1] + i]); tappa("chino", A_TCHI, r, rp); nel_mondo(r, c, rp, VC[1]); for (int l = 0; l < 2; l++) { appoggio(tib[l], 20, a.gin[2], 0, 1e9); appoggio(toes[l], 20, a.pun_s[2], 0, 1e9); appoggio(mano[l], 12, .045, 0, 1e9); } pugno_a = .6; schiena0 = -1; }
  // con le mani a terra un piede passa di lato e si appoggia fra le mani
  bool in_volo() const { if (!nvoli) return tf >= vuoto_da && tf < vuoto_a; for (int i = 0; i < nvoli; i++) if (tf >= voli[i][0] && tf < voli[i][1]) return true; return false; }
  void comincia_piede_mani() { strada(JA_PIEDE, 1); int d_ = lato_(0), s_ = 1 - d_; const Posa &a = posa("mpeso"); double g[3]; mju_copy3(g, k->xpos + 3 * tib[s_]); double tm = 0, mezzo[3]; mju_add3(mezzo, k->xpos + 3 * tib[0], k->xpos + 3 * tib[1]); mju_scl3(mezzo, mezzo, .5); int i0 = 0;
    if (A_TMAN > 0) { const Posa& c0 = posa("chino"); double rp[3] = {0, c0.gin[1], 0}, c[3] = {0, c0.com[1], c0.com[2]}; c[1] += A_CHIY; if (A_TCHY > 0) { tappa("chino", A_TCHY, mezzo, rp); nel_mondo(mezzo, c, rp, VC[1]); sosta[1] = true; i0 = 1; tm = fase_T; } tappa("chino", 2 * A_TMAN, mezzo, rp); nel_mondo(mezzo, c, rp, VC[np]); sosta[np] = true; i0++; }
    tappa("mpeso", A_TMP, g, a.gin); sosta[i0 + 1] = true; tappa("mpeso", A_TMD, g, a.gin); sosta[i0 + 2] = true; partito = false; double tp = vuoto_a_terra = fase_T; const char* P_[] = {"mpassa1", "mpassa2", "mpassa3", "mpianta"}; double th[4][2]; for (int i = 0; i < 4; i++) { th[i][0] = fase_T; tappa(P_[i], A_TMS, g, posa(P_[i]).gin); sosta[np] = true; th[i][1] = fase_T; if (i < 3 && A_TMR > 0) { tappa(P_[i], A_TMR, g, posa(P_[i]).gin); sosta[np] = true; } } vuoto_l = d_; vuoto_da = tp - A_TMD; vuoto_a = fase_T; nvoli = 4; for (int i = 0; i < 4; i++) { voli[i][0] = th[i][0] - A_TMV; voli[i][1] = th[i][1] - .15 * A_TMS; } for (int i = 1 + i0; i < np; i++) { double x = A_CX * (specchio ? -1 : 1); VC[i][0] += x * cos(h) + A_CY * sin(h); VC[i][1] += x * sin(h) - A_CY * cos(h); }
    appoggio(tib[s_], 20, a.gin[2], 0, 1e9); appoggio(toes[s_], 20, a.pun_s[2], 0, 1e9); for (int l = 0; l < 2; l++) { appoggio(mano[l], 12, .045 - A_MGIU, 0, 1e9); mh0[l] = mh1[l] = -1; if (A_TMAN > 0) { Punto& u = pt[npt - 1]; double a_[3] = {(l == s_ ? A_MXL : -A_MXR) * (specchio ? -1 : 1), -A_MYPO, 0}; u.a[0] = g[0] + cos(h) * a_[0] - sin(h) * a_[1]; u.a[1] = g[1] + sin(h) * a_[0] + cos(h) * a_[1]; u.a[2] = quota(u.a[0], u.a[1]) + .045; u.alza = A_MAL; double t0 = tm + (l == s_ ? 0 : A_TMAN); u.t0 = mh0[l] = t0 + A_TMPO * A_TMAN; u.t1 = mh1[l] = t0 + .95 * A_TMAN; } }      // prima le mani vanno, una alla volta, davanti al ginocchio che reggerà
    appoggio(tib[d_], 15, a.gin[2], 0, tp); appoggio(toes[d_], 10, a.pun_s[2], 0, tp); for (int i = 0; i < 4; i++) { const Posa& c = posa(P_[i]); double fine = i < 3 ? th[i + 1][0] : 1e9; atterra(toes[d_], 15, g, c.pun_d, c.gin, th[i][0], th[i][1]); pt[npt - 1].al = fine; pt[npt - 1].alza = A_MPA; atterra(calcn[d_], i == 3 ? 15 : 5, g, c.tal_d, c.gin, th[i][0], th[i][1]); pt[npt - 1].al = fine; pt[npt - 1].alza = A_MPA; } wC[0] = wC[1] = 15; }
  // le mani lasciano la terra e il busto si raddrizza: un piede davanti, un ginocchio e la punta dietro
  void comincia_mezza() { applica(3); strada(JA_MEZZA, A_TMZ); int d_ = lato_(0), s_ = 1 - d_; double u[2]; dove_piede(u); pdx = u[0]; pdy = u[1]; const Posa z = affondo(0, pdx, pdy); double g[3]; mju_copy3(g, k->xpos + 3 * tib[s_]); quale = 0; tappa(z, A_TMZ, g, z.gin); if (A_FRA > 0) fra_i_piedi(A_F0, 0); sosta[1] = true; tappa(z, A_TMF, g, z.gin); if (A_FRA > 0) fra_i_piedi(A_F0, 0); quale = -1; sosta[2] = true; appoggio(tib[s_], 20, z.gin[2], 0, 1e9); appoggio(toes[s_], 20, z.pun_s[2], 0, 1e9); appoggio(calcn[d_], 20, z.tal_d[2], 0, 1e9); appoggio(toes[d_], 20, z.pun_d[2], 0, 1e9); if (A_CONMANI > 0) for (int l = 0; l < 2; l++) appoggio(mano[l], 8, .045, 0, A_MLASC * A_TMZ); pugno_a = .3; vuoto_l = -1; }
  void comincia_alte() { applica(1); if (A_CONMANI > 0) { comincia_chino(); return; } specchio = false; strada(JA_ALTE, A_TALTE); schiena0 = q[adr[0]]; const Posa& a = posa("alte"); const double *g0 = k->xpos + 3 * tib[0], *g1 = k->xpos + 3 * tib[1]; double r[3], rp[3] = {0, a.gin[1], 0}; for (int i = 0; i < 3; i++) r[i] = .5 * (g0[i] + g1[i]); double c[3] = {0, a.com[1], a.com[2]}; tappa("alte", A_TALTE, r, rp); nel_mondo(r, c, rp, VC[1]); for (int l = 0; l < 2; l++) { appoggio(tib[l], 20, a.gin[2], 0, 1e9); appoggio(toes[l], 20, a.pun_s[2], 0, 1e9); appoggio(mano[l], 6, .045, 0, A_MANI * A_TALTE); } pugno_a = .3; wR = A_WRA; wC[0] = wC[1] = A_WCA; wC[2] = A_WCZ; VC[1][2] += A_ALTI; VC[1][0] -= A_INDI * sin(h); VC[1][1] += A_INDI * cos(h); }
  // il baricentro è già sopra le ginocchia: la schiena si raddrizza e le braccia scendono, senza fretta
  void comincia_dritta() { applica(1); strada(JA_DRITTA, A_TDRI); const Posa& a = posa("alte"); double r[3], rp[3] = {0, a.gin[1], 0}, c[3] = {0, a.com[1], a.com[2]}; for (int i = 0; i < 3; i++) r[i] = .5 * (k->xpos[3 * tib[0] + i] + k->xpos[3 * tib[1] + i]); tappa("alte", A_TDRI, r, rp); nel_mondo(r, c, rp, VC[1]); VC[1][0] -= A_INDD * sin(h); VC[1][1] += A_INDD * cos(h); for (int l = 0; l < 2; l++) { appoggio(tib[l], 20, a.gin[2], 0, 1e9); appoggio(toes[l], 20, a.pun_s[2], 0, 1e9); } pugno_a = .3; wR = A_WRD; wC[0] = wC[1] = A_WCA; wC[2] = A_WCZ; }
  // il peso su un ginocchio, l'altro piede passa di lato e si appoggia davanti
  // di lato, in coordinate del mondo: dove deve stare il baricentro al tempo t della fase
  double pendolo(double t) const { double x0 = tsc > 0 ? x0c : di_lato(VC[0]), v0 = tsc > 0 ? 0 : PC[0] * cos(h) + PC[1] * sin(h); if (t < ts0) { double H = ts0 - tsc, z = (t - tsc) / H, z2 = z * z, z3 = z2 * z; return (2 * z3 - 3 * z2 + 1) * x0 + (z3 - 2 * z2 + z) * H * v0 + (3 * z2 - 2 * z3) * s1_ + (z3 - z2) * H * v1_; }
    double u = fmin(t, ts1) - ts0, a = .5 * (s1_ - p_lat + v1_ / om) * exp(om * u), b = .5 * (s1_ - p_lat - v1_ / om) * exp(-om * u), x = p_lat + a + b; if (t > ts1) x += om * (a - b) * .08 * (1 - exp(-(t - ts1) / .08)); return x; }
  // dal vivo: finché regge un ginocchio solo si guarda dove il corpo sta andando davvero (x + v/ω), si corregge quel poco che la linea d'appoggio permette e si sposta il punto dove arriverà il piede
  double laterale(double dt) {
    if (tf < tsc) return x0c = di_lato(cda); if (tf < ts0) return pendolo(tf); const mjData* d = joi_dati(s);
    if (tf >= ts1) { if (tf < ts1 + .3) { xr += vr * dt; vr *= exp(-dt / .08); } return xr; }
    std::vector<double> J(3 * nv); double v[3]; mj_jacSubtreeCom(m, joi_dati(s), J.data(), 0); mju_mulMatVec(v, J.data(), d->qvel, 3, nv); double x = verso * (di_lato(d->subtree_com) - p_lat), w = verso * (v[0] * cos(h) + v[1] * sin(h));
    if (!ss) { ss = true; xr = x; }
    double xi = x + w / om, r = ts1 - tf, xv = D_ * exp(-om * r), p_ = lim(A_KD * (xi - xv), -A_LARGO, A_LARGO), D = p_ + (xi - p_) * exp(om * r); arrivo = lim(D + arr_piu, arr_min, arr_max);
    for (int i = 0; i < 2; i++) { Punto& u = pt[ia[i]]; if (r > .04) { double z = verso * arrivo - (di_lato(u.a) - p_lat); u.a[0] += z * cos(h); u.a[1] += z * sin(h); u.a[2] = quota(u.a[0], u.a[1]) + (i ? .021 : .019); } }
    vr = om * (xv - xr); xr += vr * dt; double o = p_lat + verso * xr; if (tf + dt >= ts1) { xr = o; vr *= verso; } return o; }
  // il peso su un ginocchio, l'altro piede passa di lato e si appoggia davanti.  L'appoggio su un ginocchio è una linea: di lato il corpo va verso il ginocchio e ricade verso il piede che arriva, come in un passo
  void comincia_piede() { applica(2); strada(JA_PIEDE, 1); int d_ = lato_(0), s_ = 1 - d_; const Posa &a = posa("peso"), &z = posa("mezza"); double g[3]; mju_copy3(g, k->xpos + 3 * tib[s_]); tappa("peso", A_TPESO, g, a.gin); double tp = fase_T; const char* P_[] = {"passa1", "passa2", "passa3", "passa4"}; for (int i = 0; i < 4; i++) tappa(P_[i], A_TPASSA, g, posa(P_[i]).gin); double t4 = fase_T; vuoto_l = d_; vuoto_da = tp; vuoto_a = t4 + .5 * A_TMEZZA; tappa("mezza", A_TMEZZA, g, z.gin);
    verso = specchio ? 1 : -1; arr_min = .10; arr_max = A_AMAX; arr_piu = A_OLTRE; om = sqrt(9.81 / .53); ts0 = tp; ts1 = fase_T; ss = false; p_lat = di_lato(g) + verso * A_PLAT; s1_ = p_lat + verso * A_S1; D_ = A_DCM; v1_ = om * (p_lat + verso * (D_ * exp(-om * (ts1 - ts0)) + A_ANTI) - s1_); wC[0] = wC[1] = 15;
    appoggio(tib[s_], 20, a.gin[2], 0, 1e9); appoggio(toes[s_], 20, a.pun_s[2], 0, 1e9); appoggio(tib[d_], 15, a.gin[2], 0, tp); appoggio(toes[d_], 10, a.pun_s[2], 0, tp); ia[0] = npt; atterra(calcn[d_], 15, g, z.tal_d, z.gin, t4, fase_T); ia[1] = npt; atterra(toes[d_], 15, g, z.pun_d, z.gin, t4, fase_T); }
  // la spinta: un affondo.  I due piedi portano mezzo peso ciascuno fin quasi in piedi, poi il peso va su quello davanti e l'altro lo raggiunge
  void comincia_spinta() { strada(JA_SU, 1); int d_ = lato_(0), s_ = 1 - d_; double c[3]; mju_copy3(c, k->xpos + 3 * calcn[d_]); const Posa &a = posa("spinge0"), &u = posa("unita"); tappa("spinge0", A_TSP0, c, a.tal_d); tappa("spinge1", A_TSP1, c, posa("spinge1").tal_d); tappa("spinge2", A_TSP2, c, posa("spinge2").tal_d); double t2 = fase_T; vuoto_l = s_; vuoto_da = t2; vuoto_a = 1e9; tappa("stacca", A_TSTA, c, posa("stacca").tal_d); double t3 = fase_T; tappa("unita", A_TUNI, c, u.tal_d); vuoto_a = t3 + .6 * A_TUNI;
    appoggio(calcn[d_], 20, a.tal_d[2], 0, 1e9); appoggio(toes[d_], 20, a.pun_d[2], 0, 1e9); appoggio(toes[s_], 15, a.pun_s[2], 0, t2); ia[0] = npt; atterra(calcn[s_], 15, c, u.tal_s, u.tal_d, t3, fase_T); ia[1] = npt; atterra(toes[s_], 15, c, u.pun_s, u.tal_d, t3, fase_T);
    // anche qui, di lato, un passo: il corpo sale sopra il piede davanti e ricade verso l'altro che arriva
    if (A_DCM2 > 0) { const double* pu = k->xpos + 3 * toes[d_]; verso = specchio ? -1 : 1; arr_min = .12; arr_max = .32; arr_piu = A_OLTRE2; om = sqrt(9.81 / .74); ts0 = t2; ts1 = t3 + .6 * A_TUNI; ss = false; p_lat = .5 * (di_lato(c) + di_lato(pu)) + verso * A_PLAT2; D_ = A_DCM2; s1_ = p_lat + verso * A_S2; v1_ = om * (p_lat + verso * (D_ * exp(-om * (ts1 - ts0)) + A_ANTI2) - s1_); } }
  void comincia_su() { applica(4); ritta = 0; if (A_CONMANI <= 0 && A_GRIGLIA <= 0) { comincia_spinta(); return; } strada(JA_SU, 1); int d_ = lato_(0), s_ = 1 - d_; double c[3]; mju_copy3(c, k->xpos + 3 * calcn[d_]); const Posa a = affondo(1, pdx, pdy); const Posa &u = posa("unita"); const double T_[] = {A_TSP0, A_TSP1, A_TSP1, A_TSP1, A_TSP2}, F_[] = {A_F1, A_F2, A_F3, A_F4, A_F4}; for (int i = 0; i < (A_QUANTI > 4 ? 5 : 4); i++) { const Posa z = affondo(1 + i, pdx, pdy); quale = 1 + i; tappa(z, T_[i], c, z.tal_d); if (A_FRA > 0) fra_i_piedi(F_[i], 1 + i); quale = -1; }
    double t2 = fase_T; vuoto_l = s_; vuoto_da = t2; vuoto_a = 1e9; tappa("astacca", A_TSTA, c, posa("astacca").tal_d); double t3 = fase_T; tappa("unita", A_TUNI, c, u.tal_d); vuoto_a = t3 + .6 * A_TUNI;
    appoggio(calcn[d_], 20, a.tal_d[2], 0, 1e9); appoggio(toes[d_], 20, a.pun_d[2], 0, 1e9); appoggio(toes[s_], 15, a.pun_s[2], 0, t2); ia[0] = npt; atterra(calcn[s_], 15, c, u.tal_s, u.tal_d, t3, fase_T); ia[1] = npt; atterra(toes[s_], 15, c, u.pun_s, u.tal_d, t3, fase_T);
    // di lato, un passo: il corpo sale sopra il piede davanti e ricade verso l'altro che arriva
    if (A_DCM2 > 0) { const double* pu = k->xpos + 3 * toes[d_]; verso = specchio ? -1 : 1; arr_min = .12; arr_max = .32; arr_piu = A_OLTRE2; om = sqrt(9.81 / .84); ts0 = t2; ts1 = t3 + .6 * A_TUNI; ss = false; p_lat = .5 * (di_lato(c) + di_lato(pu)) + verso * A_PLAT2; D_ = A_DCM2; tsc = t2 - A_TSP2; s1_ = p_lat + verso * A_S2; v1_ = om * (p_lat + verso * (D_ * exp(-om * (ts1 - ts0)) + A_ANTI2) - s1_); } }
  // davvero in piedi: i due piedi giù e carichi, il busto dritto, il corpo quasi fermo sopra di loro
  int ritta = 0;
  bool in_piedi(const mjData* d) {
    double c_[2], v[3], a[2] = {0, 0}; joi_carico(s, c_); if (c_[0] < 60 || c_[1] < 60) return false; for (int l = 0; l < 2; l++) { const double* x = d->xpos + 3 * calcn[l]; if (x[2] - quota(x[0], x[1]) > .075) return false; for (int i = 0; i < 2; i++) a[i] += .25 * x[i] + .25 * d->xpos[3 * toes[l] + i]; }
    static thread_local std::vector<double> J; J.resize(3 * nv); mj_jacSubtreeCom(m, joi_dati(s), J.data(), 0); mju_mulMatVec(v, J.data(), d->qvel, 3, nv); const double* x = d->subtree_com; double o = sqrt(9.81 / .85); return hypot(x[0] + v[0] / o - a[0], x[1] + v[1] / o - a[1]) < .08 && fabs(v[2]) < .2 && incl < 20 * G2R; }
  // la spinta del suolo che riporta il baricentro sulla strada voluta: ξ = x + v/ω va corretto spostando il centro di pressione, dentro l'appoggio che c'è davvero (come nel PMC quando cammina)
  bool spinge; double crp[3], vrp[3];
  void spingi(const mjData* d, double dt) {
    static thread_local std::vector<double> J; J.resize(3 * nv); double v[3], c[3], vr_[3], ar[3], pd[2]; const double* x = d->subtree_com; mj_jacSubtreeCom(m, joi_dati(s), J.data(), 0); mju_mulMatVec(v, J.data(), d->qvel, 3, nv);
    cin(q.data()); mju_copy3(c, k->subtree_com); if (!spinge || tf < 1.5 * dt) { mju_copy3(vr_, v); mju_zero3(ar); if (spinge) mju_copy3(vr_, vrp); } else for (int i = 0; i < 3; i++) { vr_[i] = .5 * vrp[i] + .5 * (c[i] - crp[i]) / dt; ar[i] = lim((vr_[i] - vrp[i]) / dt, -3, 3); }
    spinge = true; mju_copy3(crp, c); mju_copy3(vrp, vr_); double hv = x[2] - quota(x[0], x[1]), g = 9.81, o = sqrt(g / hv), P_[64][2]; int n_ = 0;
    for (int i = 0; i < 2; i++) pd[i] = c[i] - A_WA * ar[i] / (o * o) + A_KD * ((x[i] + v[i] / o) - (c[i] + vr_[i] / o));
    for (int i = 0; i < d->ncon && n_ < 64; i++) { const mjContact* t = d->contact + i; int a = m->geom_bodyid[t->geom[0]], b_ = m->geom_bodyid[t->geom[1]]; if (a && b_) continue; int u = a ? a : b_; if (vuoto_l >= 0 && ob.vuoto[vuoto_l] > 0 && (u == calcn[vuoto_l] || u == toes[vuoto_l] || u == tib[vuoto_l] || u == m->body_parentid[tib[vuoto_l]])) continue; P_[n_][0] = t->pos[0]; P_[n_++][1] = t->pos[1]; }
    if (n_) { double y[2] = {0, 0}; for (int i = 0; i < n_; i++) { y[0] += P_[i][0] / n_; y[1] += P_[i][1] / n_; }      // il punto dell'appoggio più vicino a quello chiesto (Frank–Wolfe)
      for (int g_ = 0; g_ < 60; g_++) { double gx = y[0] - pd[0], gy = y[1] - pd[1], mi = 1e9; int j = 0; for (int i = 0; i < n_; i++) { double z = gx * P_[i][0] + gy * P_[i][1]; if (z < mi) { mi = z; j = i; } } double dx = P_[j][0] - y[0], dy = P_[j][1] - y[1], n2 = dx * dx + dy * dy, r = -(gx * dx + gy * dy); if (n2 < 1e-14 || r < 1e-10) break; r = lim(r / n2, 0, 1); y[0] += r * dx; y[1] += r * dy; }
      { double dx = pd[0] - y[0], dy = pd[1] - y[1], n2 = hypot(dx, dy), r = n2 > 1e-9 ? fmin(A_FUORI / n2, 1) : 0; y[0] += r * dx; y[1] += r * dy; }      // un po' oltre l'appoggio: il resto lo fa il busto, girando
      if (fase == JA_PIEDE && A_CONMANI > 0 && tf >= vuoto_da && A_WPM > 0) {      // tre appoggi: quanto deve portare ogni mano perché la spinta passi dove serve
        double a_[3][3] = {{0}}; int g_ = tib[1 - vuoto_l]; mju_copy3(a_[0], d->xpos + 3 * g_); mju_addToScl3(a_[0], d->xpos + 3 * toes[1 - vuoto_l], 0); for (int l = 0; l < 2; l++) mju_copy3(a_[1 + l], d->xpos + 3 * mano[l]);
        double ux = a_[1][0] - a_[0][0], uy = a_[1][1] - a_[0][1], wx = a_[2][0] - a_[0][0], wy = a_[2][1] - a_[0][1], px = y[0] - a_[0][0], py = y[1] - a_[0][1], D = ux * wy - uy * wx; if (fabs(D) > 1e-4) { double f[2] = {(px * wy - py * wx) / D, (ux * py - uy * px) / D}; for (int l = 0; l < 2; l++) { ob.vuoto[2 + l] = A_WPM; ob.porta[2 + l] = m->body_subtreemass[0] * g * lim(f[l], 0, .45); } } }
      double massa = m->body_subtreemass[0]; for (int i = 0; i < 2; i++) { ob.forza[i] = massa * g / hv * (x[i] - y[i]); ob.w_forza[i] = A_WF; } ob.forza[2] = massa * fmax(g + A_KZ * (c[2] - x[2]) + 2 * sqrt(A_KZ) * (vr_[2] - v[2]), 0.); ob.w_forza[2] = A_WFZ; }
  }
  void debuga() { static int z_ = 0; if (z_++ % 8) return; const mjData* d_ = joi_dati(s); int id[NL]; for (int i = 0; i < NL; i++) id[i] = i; std::sort(id, id + NL, [&](int a, int b_) { return fabs(d_->qpos[adr[a]] - q[adr[a]]) > fabs(d_->qpos[adr[b_]] - q[adr[b_]]); }); printf("  DB tf %.2f com %.3f %.3f %.3f voluto %.3f %.3f %.3f", tf, d_->subtree_com[0], d_->subtree_com[1], d_->subtree_com[2], ca[0], ca[1], ca[2]); for (int i = 0; i < 9; i++) printf(" %s %.0f(%.0f)", mj_id2name(m, mjOBJ_JOINT, m->dof_jntid[dof[id[i]]]), 57.3 * (d_->qpos[adr[id[i]]] - q[adr[id[i]]]), 57.3 * q[adr[id[i]]]); int pn_ = 0; for (int i = 0; i < m->na; i++) pn_ += d_->act[i] > .9; printf(" | pieni %d:", pn_); int c_ = 0; for (int a = 0; a < m->nu && c_ < 14; a++) if (m->actuator_actadr[a] >= 0 && d_->act[m->actuator_actadr[a]] > .9) { printf(" %s", mj_id2name(m, mjOBJ_ACTUATOR, a)); c_++; } printf("\n"); }
  void passo(double dt) {
    for (int i = 0; i < 8; i++) { double v = (i < 3 ? .10 : i < 6 ? .35 : 1.) * dt; viva[i] += lim(viva_a[i] - viva[i], -v, v); }
    const mjData* d = joi_dati(s); guarda();
    if ((tf >= fase_T - 1e-9 || (fase == JA_SU && tf > ts1 - .1)) && fase != JA_FATTO) { if (fase == JA_GIU) { double v = 0; for (int i = 0; i < nv; i++) v += d->qvel[i] * d->qvel[i]; if (sqrt(v / nv) < .35 || tf > 3) prossima(); } else if (fase == JA_GIRA) { if (fabs(rho) < 35 * G2R || tf > fase_T + 1.5) prossima(); } else if (fase == JA_SU) { if (tf >= fase_T - 1e-9) { ritta = in_piedi(d) ? ritta + 1 : 0; if (ritta >= 20) prossima(); else if (tf > fase_T + 1.5) { tentativi++; vai(JA_GIU, .5); pugno_a = 0; } } } else if (fase == JA_PIEDE) { double c_[2]; joi_carico(s, c_); if (c_[lato_(0)] > A_CARICO || tf >= fase_T + A_ATTESA) prossima(); } else if (fase == JA_ALTE || fase == JA_DRITTA) { double v = 0; for (int i = 0; i < 6; i++) v += d->qvel[i] * d->qvel[i]; if ((errore < A_ERR && sqrt(v) < .3) || tf >= fase_T + A_FERMA) prossima(); } else if (errore < A_ERR || tf >= fase_T + A_ATTESA) prossima(); }
    double t = quint(tf / fase_T); qprec = q; qdprec = qd;
    if (fase == JA_GIU) { mju_copy(q.data(), d->qpos, nq); mju_zero(qd.data(), nv); mju_zero(qa.data(), nv); }
    else if (fase == JA_GIRA) {      // il bacino gira attorno all'asse lungo; dove va il corpo intanto non importa
      double r = rho0 * (1 - lim(tf / fase_T, 0, 1)), a = fabs(rho); int su = lato > 0 ? 1 : 0, giu = 1 - su;      // girando su un fianco: quello che resta sopra spinge e scavalca
      double *gs = noma + 17 + 7 * su, *gg = noma + 17 + 7 * giu, *bs = noma + 3 + 7 * su, *bg = noma + 3 + 7 * giu; bool pancia = a < 1.9; noma[0] = 0; noma[1] = 0; noma[2] = 0;
      gs[0] = (pancia ? 60 : 42) * G2R; gs[1] = (pancia ? 10 : 0) * G2R; gs[2] = 0; gs[3] = (pancia ? 80 : 108) * G2R; gs[4] = 0; gs[5] = gs[6] = 0; gg[0] = 10 * G2R; gg[1] = gg[2] = 0; gg[3] = 15 * G2R; gg[4] = gg[5] = gg[6] = 0;
      bs[0] = 110 * G2R; bs[1] = 85 * G2R; bs[2] = 0; bs[3] = 30 * G2R; bs[4] = bs[5] = bs[6] = 0; bg[0] = 60 * G2R; bg[1] = 60 * G2R; bg[2] = 0; bg[3] = 110 * G2R; bg[4] = bg[5] = bg[6] = 0;
      for (int i = 0; i < NL; i++) { double x = q[adr[i]] + lim(noma[i] - q[adr[i]], -3 * dt, 3 * dt); q[adr[i]] = lim(x, lo[i] + .02, hi[i] - .02); } dipendenti(q.data());
      double R[9], Rq[9], qu[4]; mju_copy(q.data(), d->qpos, 3); orienta(88 * G2R, r, R); body_quat(R, qu); (void)Rq; mju_copy(q.data() + 3, qu, 4);
    } else {
      for (int i = 0; i < NL; i++) nom[i] = nomda[i] + t * (noma[i] - nomda[i]); { double e[3], qu[4], M[9], a_; rot(Rda, Ra, e); a_ = mju_normalize3(e); mju_axisAngle2Quat(qu, e, a_ * t); mju_quat2Mat(M, qu); mju_mulMatMat(Rpel, M, Rda, 3, 3, 3); }
      if (fase >= JA_ALTE) { double r[3], X[9], Y[9], Z[9], Z0[9], a_[9], b_[9], tt = fmin(tf, fase_T); curva(VJ[0], PJ, NL, NL, tt, nom); if (racc_da < 0 && partito && vuoto_l >= 0 && tf >= vuoto_a_terra) { racc_da = tf; for (int i = 0; i < NL; i++) scarto[i] = q[adr[i]] - nom[i]; } if (racc_da >= 0 && tf < racc_da + A_TRAC) { double z = 1 - quint((tf - racc_da) / A_TRAC); for (int i = 0; i < NL; i++) nom[i] += z * scarto[i]; }      // un piede che si libera non salta nella posa nuova: ci arriva
       curva(VR[0], PR, 3, 3, tt, r); curva(VC[0], PC, 3, 3, tt, cda); cda[0] += viva[0] * cos(h) + viva[1] * sin(h); cda[1] += viva[0] * sin(h) - viva[1] * cos(h); cda[2] += viva[2]; for (int i = 0; i < 3; i++) r[i] += viva[3 + i]; if (ts1 < 1e8) { double x_ = laterale(dt) - di_lato(cda); cda[0] += x_ * cos(h); cda[1] += x_ * sin(h); } mju_copy3(ca, cda); Rx(r[0], X); if (fase == JA_SU && getenv("DEBUGA")) debuga(); double cy = cos(r[1]), sy = sin(r[1]), Y_[9] = {cy, 0, sy, 0, 1, 0, -sy, 0, cy}; mju_copy(Y, Y_, 9); Rz(r[2], Z); Rz(h, Z0); mju_mulMatMat(a_, Y, X, 3, 3, 3); mju_mulMatMat(b_, Z, a_, 3, 3, 3); mju_mulMatMat(a_, Z0, b_, 3, 3, 3); mju_mulMatMat(Rpel, a_, pelvi0, 3, 3, 3); }
      if (fase == JA_ALTE || fase == JA_DRITTA || fase == JA_MEZZA) for (int l = 0; l < 2; l++) { bool giu = false; for (int i = 0; i < npt; i++) if (pt[i].corpo == mano[l] && tf >= pt[i].dal && tf < pt[i].al) giu = true; for (int i = 3 + 7 * l; i < 10 + 7 * l; i++) { double x = q[adr[i]]; nom[i] = giu ? x + lim(nom[i] - x, -.3, .3) : x + lim(nom[i] - x, -A_VBR * dt, A_VBR * dt) * 2; } }      // le braccia, lasciata la terra, scendono con calma
      if (fase == JA_SU) for (int i = 3; i < 17; i++) { double x = q[adr[i]]; nom[i] = x + lim(riposo[i] - x, -A_VBRS * dt, A_VBRS * dt); }      // salendo le braccia scendono piano: contano solo come peso
      if (fase == JA_PIEDE && A_CONMANI > 0 && A_TSEG > 0) for (int i = 0; i < npt; i++) for (int l = 0; l < 2; l++) if (pt[i].corpo == mano[l] && mh1[l] > 0 && tf > mh1[l] && tf < mh1[l] + A_TSEG) { Punto& u = pt[i]; for (int z = 0; z < 2; z++) u.c[z] += .05 * (d->xpos[3 * mano[l] + z] - u.a[z] - u.c[z]); }      // se la mano si è posata un po' più in là, va bene lì
      if (fase == JA_PIEDE && A_CONMANI > 0 && A_KMAN > 0) for (int i = 0; i < npt; i++) for (int l = 0; l < 2; l++) if (pt[i].corpo == mano[l] && mh1[l] > 0 && tf > mh0[l] + .05 && tf < mh1[l]) { double o[3]; bersaglio(pt[i], o); for (int z = 0; z < 2; z++) pt[i].c[z] = lim(pt[i].c[z] + A_KMAN * dt * (o[z] - pt[i].c[z] - d->xpos[3 * mano[l] + z]), -.12, .12); }      // in volo la mano resta indietro: il piano si sporge di quanto serve
      if (fase == JA_PIEDE && A_KPIE > 0) for (int i = 0; i < npt; i++) if ((pt[i].corpo == toes[vuoto_l] || pt[i].corpo == calcn[vuoto_l]) && pt[i].alza > 0 && tf > pt[i].t0 + .03 && tf < pt[i].t1 - .03) { double o[3]; bersaglio(pt[i], o); for (int z = 0; z < 2; z++) pt[i].c[z] = lim(pt[i].c[z] + A_KPIE * dt * (o[z] - pt[i].c[z] - d->xpos[3 * pt[i].corpo + z]), -.12, .12); }
      for (int i = 0; i < npt; i++) { Punto& u = pt[i]; u.attivo = tf >= u.dal && tf < u.al; if (u.attivo && !u.nato) { double v[3]; cin(q.data()); mju_mulMatVec3(v, k->xmat + 9 * u.corpo, u.loc); mju_add3(u.da, k->xpos + 3 * u.corpo, v); u.nato = true; } } inversa(3);
    }
    pugno += lim(pugno_a - pugno, -2 * dt, 2 * dt); for (int a : dita) q[a] = pugno * 84 * G2R;
    if (fase != JA_GIU) { mj_differentiatePos(m, qd.data(), dt, qprec.data(), q.data()); if (tf < .005) mju_copy(qd.data(), d->qvel, nv); for (int i = 0; i < nv; i++) qa[i] = lim((qd[i] - qdprec[i]) / dt, -40, 40); if (fase == JA_GIRA) for (int i = 0; i < 3; i++) { qd[i] = 0; qa[i] = 0; } }
    // quanto conta ogni grado di libertà
    for (int i = 0; i < 6; i++) peso[i] = fase == JA_GIU ? .3 : i < 3 ? (fase == JA_GIRA ? .05 : A_WPOS) : A_WROT; for (int d_ : ddita) peso[d_] = A_PDITA; for (int l = 0; l < 2; l++) { for (int i = 4; i < 7; i++) peso[dof[3 + 7 * l + i]] = A_PMANO; peso[dof[17 + 7 * l + 6]] = A_PPUNTA; }
    if (fase == JA_ALTE || fase == JA_DRITTA) for (int i = 0; i < 3; i++) peso[dof[i]] = A_PSCH;
    if (vuoto_l >= 0) { bool v_ = in_volo(); for (int i = 0; i < 7; i++) peso[dof[17 + 7 * vuoto_l + i]] = v_ ? (i < 4 ? A_PGAMBA : A_PARIA) : i < 6 ? 1 : A_PPUNTA; }      // in volo il piede deve stare dove si vuole: da solo pesa troppo poco per contare
    if (fase == JA_SU) for (int i = 3; i < 17; i++) peso[dof[i]] = A_PBRS;
    if (fase >= JA_GOMITI && fase <= JA_RACCOLTA) for (int l = 0; l < 2; l++) { for (int i = 0; i < 6; i++) peso[dof[17 + 7 * l + i]] = i == 3 ? A_PGIN : A_PGL; for (int i = 0; i < 4; i++) peso[dof[3 + 7 * l + i]] = A_PSPA; }      // dal prono: le gambe sono leggere e libere, e senza questo scalciano
    memset(&ob, 0, sizeof ob); ob.peso = peso.data(); if (vuoto_l >= 0 && in_volo()) ob.vuoto[vuoto_l] = A_VUOTO;
    if (fase == JA_RACCOLTA && tf > A_TSPO * fase_T - .05 && tf < .95 * fase_T - .05) ob.vuoto[2 + mano_su] = A_VUOTO;
    if (fase == JA_PIEDE && A_CONMANI > 0) for (int l = 0; l < 2; l++) if (tf > mh0[l] - .05 && tf < mh1[l] - .05 && mh1[l] > 0) { ob.vuoto[2 + l] = A_VUOTO; for (int i = 0; i < 4; i++) peso[dof[3 + 7 * l + i]] = A_PBRA; }
    if (fase == JA_RACCOLTA && tf > A_TSPO * fase_T) for (int i = 0; i < 4; i++) peso[dof[3 + 7 * mano_su + i]] = A_PBRA;
    if (A_WF > 0 && fase >= JA_RACCOLTA && fase < JA_FATTO) spingi(d, dt); else spinge = false;
    double e = 0; int ne = 0; for (int i = 0; i < NL; i++) { if (fase >= JA_ALTE && i >= 3 && i < 17) continue; double c = d->qpos[adr[i]] - q[adr[i]]; e += c * c; ne++; } errore = sqrt(e / ne);
    if (!partito && tf >= vuoto_da + .9 * A_TMD) { double f = 0, w[6]; for (int i = 0; i < d->ncon; i++) { const mjContact* t_ = d->contact + i; int a = m->geom_bodyid[t_->geom[0]], b_ = m->geom_bodyid[t_->geom[1]]; if (a && b_) continue; int u = a ? a : b_; if (u == calcn[vuoto_l] || u == toes[vuoto_l] || u == tib[vuoto_l] || u == m->body_parentid[tib[vuoto_l]]) { mj_contactForce(m, d, i, w); f += w[0]; } } scarico = tf < vuoto_da + .9 * A_TMD + dt && attesa_ == 0 ? f : .8 * scarico + .2 * f; attesa_ += dt; if (scarico < A_CARST || attesa_ > A_ASP) partito = true; }      // la gamba parte solo quando non porta più peso
    if (partito || tf < vuoto_da + .9 * A_TMD) tf += dt * exp(viva[6]);
    if (fase >= JA_GOMITI && fase < JA_FATTO) { cin(q.data()); double giu_ = k->xpos[3 * pelvi + 2] - d->xpos[3 * pelvi + 2]; if (errore > A_RESTA || giu_ > .2 || (fase < JA_ALTE && fabs(rho) > 1.2 && incl > .8)) { tentativi++; vai(JA_GIU, .5); pugno_a = 0; } }
  }
  void body_quat(const double* Rp, double* qu) const { double M[9], L[9], z[4], R[9]; mju_quat2Mat(L, m->body_quat + 4 * pelvi); mju_copy(R, Rp, 9); mju_mulMatMatT(M, R, L, 3, 3, 3); mju_mat2Quat(z, R); double inv[4]; mju_negQuat(inv, m->body_quat + 4 * pelvi); bool radice = m->body_jntadr[pelvi] >= 0 && m->jnt_type[m->body_jntadr[pelvi]] == mjJNT_FREE; if (radice) mju_copy(qu, z, 4); else mju_mulQuat(qu, z, inv); }
};
static void guida(void* c, double t, double* q, double* qd, double* qdd, JoiObiettivi* o) { JoiAlzata* x = (JoiAlzata*)c; (void)t; if (qdd) x->passo(x->p->dt); mju_copy(q, x->q.data(), x->nq); mju_copy(qd, x->qd.data(), x->nv);
  if (x->fase != JA_GIU) { const double* v = joi_dati(x->s)->qpos; for (int j = 0; j < x->m->njnt; j++) if (x->m->jnt_type[j] == mjJNT_HINGE) { int a = x->m->jnt_qposadr[j]; q[a] = v[a] + lim(q[a] - v[a], -A_TETTO, A_TETTO); } }      // un errore che non si può togliere non deve rubare tutta la forza
  if (qdd) { mju_copy(qdd, x->qa.data(), x->nv); if (o) *o = x->ob; } }
extern "C" {
JoiAlzata* ja_crea(const mjModel* m, const JoiParametri* p, JoiMotore* s) {
  JoiAlzata* x = new JoiAlzata(); x->m = m; x->p = p; x->s = s; x->k = mj_makeData(m); int nv = x->nv = m->nv; x->nq = m->nq;
  for (int i = 0; i < NL; i++) { int j = mj_name2id(m, mjOBJ_JOINT, LIBERE[i]); x->dof[i] = m->jnt_dofadr[j]; x->adr[i] = m->jnt_qposadr[j]; x->lo[i] = m->jnt_range[2 * j]; x->hi[i] = m->jnt_range[2 * j + 1]; }
  for (int e = 0; e < m->neq; e++) if (m->eq_type[e] == mjEQ_JOINT && m->eq_obj2id[e] >= 0) { Dip d; int a = m->eq_obj1id[e], b = m->eq_obj2id[e]; d.qa = m->jnt_qposadr[a]; d.da = m->jnt_dofadr[a]; d.qb = m->jnt_qposadr[b]; d.db = m->jnt_dofadr[b]; memcpy(d.c, m->eq_data + e * mjNEQDATA, 5 * sizeof(double)); x->dip.push_back(d); }
  for (int j = 0; j < m->njnt; j++) { const char* n = mj_id2name(m, mjOBJ_JOINT, j); if (!n) continue; const char* pre[] = {"mcp2_f", "mcp3_f", "mcp4_f", "mcp5_f", "pm", "md"}; for (const char* z : pre) if (!strncmp(n, z, strlen(z))) x->dita.push_back(m->jnt_qposadr[j]), x->ddita.push_back(m->jnt_dofadr[j]); }
  x->ridotto.resize(nv); x->coef.resize(nv); x->P.resize(3 * nv); x->W.resize(3 * nv); x->q.assign(m->nq, 0); x->qd.assign(nv, 0); x->qprec = x->q; x->qdprec = x->qd; x->qa = x->qd; x->peso.assign(nv, 1);
  const char* n[2][5] = {{"calcn_r", "toes_r", "tibia_r", "thirdmc_r", "humerus_r"}, {"calcn_l", "toes_l", "tibia_l", "thirdmc_l", "humerus_l"}}; for (int l = 0; l < 2; l++) { x->calcn[l] = x->B(n[l][0]); x->toes[l] = x->B(n[l][1]); x->tib[l] = x->B(n[l][2]); x->mano[l] = x->B(n[l][3]); x->omero[l] = x->B(n[l][4]); } x->torso = x->B("torso"); x->pelvi = x->B("pelvis");
  mju_copy(x->q.data(), m->key_qpos, m->nq); x->dipendenti(x->q.data()); x->cin(x->q.data()); mju_copy(x->pelvi0, x->k->xmat + 9 * x->pelvi, 9); mju_copy(x->torso0, x->k->xmat + 9 * x->torso, 9); for (int i = 0; i < NL; i++) x->riposo[i] = x->q[x->adr[i]]; x->pugno = x->pugno_a = 0; x->fase = JA_FATTO; return x;
}
void ja_libera(JoiAlzata* x) { mj_deleteData(x->k); delete x; }
void ja_inizia(JoiAlzata* x) { applica(0); x->tentativi = 0; x->finita = false; x->pugno = x->pugno_a = 0; joi_a_terra(x->s, 1); x->vai(JA_GIU, .5); joi_guida(x->s, guida, x); }
int ja_fase(const JoiAlzata* x) { return x->fase; }
double ja_gomiti(const JoiAlzata* x) { const double* p = joi_dati(x->s)->qpos; double o = 0; for (int l = 0; l < 2; l++) { int i = x->adr[3 + 7 * l + 3]; o = fmax(o, fabs(p[i] - x->q[i])); } return o; }
void ja_stato(const JoiAlzata* x, double* u) { double v[12] = {(double)x->fase, x->tf, (double)x->tentativi, x->incl, x->rho, x->alt, x->errore, x->h, x->k->xpos[3 * x->pelvi + 2], 0, 0, 0}; { const double* c = x->k->subtree_com; v[9] = c[0]; v[10] = c[1]; v[11] = c[2]; } memcpy(u, v, sizeof v); }
// solo per le prove: il corpo messo di colpo in una posa chiave, e si riparte dalla fase indicata
void ja_prova(JoiAlzata* x, const char* nome, int fase) { mjData* d = joi_dati(x->s); const Posa& a = JoiAlzata::posa(nome); mju_copy(x->q.data(), x->m->key_qpos, x->nq); for (int i = 0; i < NL; i++) x->q[x->adr[i]] = a.giu[i] * G2R; double X[9], Z[9], b[9], R[9], qu[4], c = cos(a.becc[1] * G2R), s_ = sin(a.becc[1] * G2R), Y[9] = {c, 0, s_, 0, 1, 0, -s_, 0, c}; Rx(a.becc[0] * G2R, X); Rz(a.becc[2] * G2R, Z); mju_mulMatMat(b, Y, X, 3, 3, 3); mju_mulMatMat(R, Z, b, 3, 3, 3); mju_mulMatMat(b, R, x->pelvi0, 3, 3, 3); x->body_quat(b, qu); mju_copy(x->q.data() + 3, qu, 4); x->q[0] = x->q[1] = 0; x->dipendenti(x->q.data()); x->cin(x->q.data()); x->q[2] += a.gin[2] - x->k->xpos[3 * x->B("tibia_l") + 2]; mju_copy(d->qpos, x->q.data(), x->nq); mju_zero(d->qvel, x->nv); mj_forward(x->m, d);
  x->tentativi = 0; x->finita = false; x->pugno = x->pugno_a = .3; x->h = 0; x->specchio = false; joi_a_terra(x->s, 1); joi_guida(x->s, guida, x); if (fase == JA_PIEDE) x->comincia_piede(); else if (fase == JA_SU) x->comincia_su(); else x->comincia_alte(); }
void ja_riprendi(JoiAlzata* x, int fase, double verso) { x->tentativi = 0; x->finita = false; x->pugno = x->pugno_a = 1; x->h = verso; x->specchio = false; joi_a_terra(x->s, 1); joi_guida(x->s, guida, x); x->fase = fase; x->guarda(); if (fase == JA_PIEDE) x->comincia_piede(); else if (fase == JA_SU) x->comincia_su(); else if (fase == JA_ALTE) x->comincia_alte(); else if (fase == JA_DRITTA) x->comincia_dritta(); else if (fase == JA_MEZZA) x->comincia_mezza(); else if (fase == JA_RACCOLTA) { x->passi_mani = 0; x->comincia_raccolta(); } else if (fase == JA_PRONA) x->comincia_prona(); else x->comincia_gomiti(); }
double ja_durata(const JoiAlzata* x) { return x->fase_T; }
double ja_scarto_appoggi(const JoiAlzata* x) { const mjData* d = joi_dati(x->s); int b[4] = {x->calcn[0], x->calcn[1], x->tib[0], x->tib[1]}; double m_ = 0; for (int i = 0; i < 4; i++) m_ = fmax(m_, hypot(d->xpos[3 * b[i]] - x->k->xpos[3 * b[i]], d->xpos[3 * b[i] + 1] - x->k->xpos[3 * b[i] + 1])); return m_; }
void ja_dove(const JoiAlzata* x, double* u) { const mjData* d = joi_dati(x->s); int b[6] = {x->calcn[0], x->calcn[1], x->tib[0], x->tib[1], x->mano[0], x->mano[1]}; for (int i = 0; i < 6; i++) for (int z = 0; z < 3; z++) { u[6 * i + z] = d->xpos[3 * b[i] + z]; u[6 * i + 3 + z] = x->k->xpos[3 * b[i] + z]; } }
void ja_piede_davanti(const JoiAlzata* x, double* u) { u[0] = x->pdx; u[1] = x->pdy; }
int ja_npar(void) { return NVOCI; }
const char* ja_nome(int i) { return VOCI[i].n; }
void ja_scosta(int i, char t, double d) { VOCI[i].t = t; VOCI[i].d = d; }
int ja_valore(const char* nome, double v) { int t = -1; char z[40]; snprintf(z, sizeof z, "%s", nome); int n = (int)strlen(z); if (n > 2 && z[n - 2] == '_' && z[n - 1] >= '0' && z[n - 1] < '5') { t = z[n - 1] - '0'; z[n - 2] = 0; } for (int i = 0; i < NVOCI; i++) if (!strcmp(VOCI[i].n, z)) { for (int j = 0; j < 5; j++) if (t < 0 || t == j) VOCI[i].b[j] = v; return 1; } return 0; }
void ja_correggi(const double* c) { corr_letta = 1; memcpy(CORR, c, sizeof CORR); }
void ja_applica(const JoiAlzata* x) { applica(TRATTO[x->fase]); }
double* ja_viva(JoiAlzata* x) { return x->viva_a; }
void* ja_copia(const JoiAlzata* x) { return new JoiAlzata(*x); }
void ja_rimetti(JoiAlzata* x, const void* c) { *x = *(const JoiAlzata*)c; x->cin(x->q.data()); joi_guida(x->s, guida, x); }
void* ja_copia_di(const void* c) { return new JoiAlzata(*(const JoiAlzata*)c); }
void ja_butta(void* c) { delete (JoiAlzata*)c; }
const double* ja_posa(const JoiAlzata* x) { return x->q.data(); }
}
