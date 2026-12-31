// Joi 6.9.5 — energia e fatica dei muscoli. Vedi joi_energia.h.
#include "joi_energia.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>

namespace {
constexpr double SIGMA = 60e4;      // Pa: tensione specifica di Rajagopal et al. 2016, da cui vengono le forze massime
constexpr double RHO = 1059.7;      // kg/m3, densita' del muscolo
constexpr double BASE = 1.0;        // W/kg, calore minimo del muscolo a riposo (Umberger 2003): il corpo fisiologico lo conta gia'
constexpr double VELOCI = 0.5;      // frazione di fibre veloci: uguale per tutti, non misurata muscolo per muscolo
constexpr double PI2 = 1.5707963267948966;

struct Fatica { double F, R, r; };
// F e R in 1/s; r = quante volte il recupero e' piu' svelto a muscolo rilasciato
const Fatica PAR[JE_REGIONI] = {
  { 0.00589, 0.00058, 15 },   // caviglia
  { 0.01500, 0.00149, 15 },   // ginocchio
  { 0.01500, 0.00149, 15 },   // anca: non misurata nel modello, valori del ginocchio
  { 0.00755, 0.00075, 15 },   // tronco
  { 0.01820, 0.00168, 15 },   // spalla
  { 0.00912, 0.00094, 15 },   // gomito
  { 0.00980, 0.00064, 30 },   // mano
};
constexpr double RILASCIATO = 0.02; // sotto questa attivazione il muscolo sta riposando

int regione_giunto(const char* n) {
  if (!n) return -1;
  auto ha = [&](const char* s) { return std::strstr(n, s) != nullptr; };
  if (ha("ankle") || ha("subtalar") || ha("mtp")) return 0;
  if (ha("knee")) return 1;
  if (ha("hip_")) return 2;
  if (ha("elbow") || ha("pro_sup")) return 5;
  if (ha("shoulder") || ha("elv_angle") || ha("clavicular") || ha("unrot")) return 4;
  if (ha("L1_") || ha("L2_") || ha("L3_") || ha("L4_") || ha("flex_extension") || ha("lat_bending") || ha("axial_rotation") || ha("Abs_")) return 3;
  if (ha("root")) return -1;
  return 6;                         // polso e dita
}
// dipendenza del calore di mantenimento dalla lunghezza della fibra (Bhargava 2004, fig. 2)
double mantenimento(double l) {
  if (l <= 0.5) return 0.5;
  if (l <= 1.0) return 0.5 + (l - 0.5);
  if (l <= 1.5) return 1.0 - 2.0 * (l - 1.0);
  return 0.0;
}
}  // namespace

struct JoiEnergia {
  const mjModel* m; const JoiParametri* p;
  std::vector<double> massa, F0, MF, tetto, ferma; std::vector<int> reg, adr; bool continua = false; double umana = 1;
  double massa_tot = 0, affatica = 1, recupera = 1;
  double t = 0, E = 0, U = 0, Wp = 0, Wn = 0, A = 0, Ereg[JE_REGIONI] = {0}, bacino = 0;
  double T = 0, lento = 0, medio = 0, ultima = -1e9, ritmo = 0; int alto = 0;   // ritmo delle contrazioni: non si azzera fra una lettura e l'altra
};

extern "C" {

JoiEnergia* je_crea(const mjModel* m, const JoiParametri* p, const mjData* posa) {
  auto* e = new JoiEnergia; e->m = m; e->p = p; int n = p->nmus;
  e->massa.resize(n); e->F0.resize(n); e->MF.assign(n, 0.0); e->tetto.assign(n, 1.0); e->reg.resize(n); e->adr.resize(n);
  for (int j = 0; j < n; j++) {
    int a = p->mus[j]; const double* g = m->actuator_gainprm + a * mjNGAIN;
    e->adr[j] = m->actuator_actadr[a];
    e->F0[j] = g[2] > 0 ? g[2] : g[3] / std::max(1e-9, (double)m->actuator_acc0[a]);
    e->massa[j] = RHO * e->F0[j] / SIGMA * p->L0[j]; e->massa_tot += e->massa[j];
    // la regione e' quella del giunto su cui il muscolo ha il braccio di leva piu' lungo
    double peso[JE_REGIONI] = {0}; int adr = posa->moment_rowadr[a];
    for (int t = 0; t < posa->moment_rownnz[a]; t++) {
      int g2 = m->dof_jntid[posa->moment_colind[adr + t]];
      if (m->jnt_type[g2] != mjJNT_HINGE) continue;
      int r = regione_giunto(mj_id2name(m, mjOBJ_JOINT, g2));
      if (r >= 0) peso[r] = std::max(peso[r], std::fabs((double)posa->actuator_moment[adr + t]));
    }
    e->reg[j] = (int)(std::max_element(peso, peso + JE_REGIONI) - peso);
  }
  return e;
}
void je_libera(JoiEnergia* e) { delete e; }
int je_regione(const JoiEnergia* e, int j) { return e->reg[j]; }
const double* je_tetto(const JoiEnergia* e) { return e->tetto.data(); }
void je_fisiologia(JoiEnergia* e, double af, double re) {
  e->affatica = std::min(4.0, std::max(0.25, af)); e->recupera = std::min(1.5, std::max(0.0, re));
}

void je_continua(JoiEnergia* e, const double* ferma, double quota) {
  e->continua = ferma != nullptr; if (!ferma) return;
  e->ferma.resize(e->MF.size()); for (size_t j = 0; j < e->ferma.size(); j++) e->ferma[j] = (1 - quota) * ferma[j];
}
void je_umana(JoiEnergia* e, double umana) { e->umana = umana; }
void je_osserva(JoiEnergia* e, const mjData* d, double dt) {
  const mjModel* m = e->m; const JoiParametri* p = e->p;
  constexpr double aST = 4 * 25 / 4.8, aFT = 153.0 / 12.0;   // Umberger: calore d'accorciamento
  double potenza = 0, att = 0;
  for (int j = 0; j < p->nmus; j++) {
    int a = p->mus[j]; const double* gp = m->actuator_gainprm + a * mjNGAIN; const double* lr = m->actuator_lengthrange + 2 * a;
    double L = d->actuator_length[a], V = d->actuator_velocity[a], L0 = p->L0[j], act = d->act[e->adr[j]], stim = d->ctrl[a];
    double bias = mju_muscleBias(L, lr, m->actuator_acc0[a], m->actuator_biasprm + a * mjNBIAS);
    double F = std::max(0.0, bias - d->actuator_force[a]);       // forza attiva, positiva quando tira
    double Fiso = std::max(0.0, -mju_muscleGain(L, 0.0, lr, m->actuator_acc0[a], gp)) / e->F0[j];
    // lunghezza della fibra in unita' di L0, come la calcola MuJoCo
    double l = gp[0] + (L - lr[0]) / std::max(1e-9, (lr[1] - lr[0]) / (gp[1] - gp[0]));
    double w = -F * V, M = e->massa[j];                          // lavoro: positivo quando si accorcia
    // --- Bhargava et al. 2004
    double u = std::min(1.0, std::max(0.0, stim)), aa = std::min(1.0, std::max(0.0, act));
    double us = std::sin(PI2 * u), uf = 1 - std::cos(PI2 * u);
    double attiv = (1 - VELOCI) * 40 * us + VELOCI * 133 * uf;
    double mant = mantenimento(l) * ((1 - VELOCI) * 74 * us + VELOCI * 111 * uf);
    double alfa = V <= 0 ? 0.16 * aa * Fiso * e->F0[j] + 0.18 * F : 0.157 * F;
    double calore = std::max(BASE, attiv + mant + (V <= 0 ? -alfa * V : alfa * V) / M);
    double tot = calore * M + w; if (tot < 0) tot = 0;           // il muscolo non restituisce energia chimica
    double extra = tot - BASE * M;
    potenza += extra; e->Ereg[e->reg[j]] += extra * dt;
    // --- Umberger 2010, per confronto
    double Au = u > aa ? u : 0.5 * (u + aa), v = V / L0, hAM = 1.28 * 100 * VELOCI + 25, S = 1.5;
    double h = (l <= 1 ? hAM : 0.4 * hAM + 0.6 * hAM * Fiso) * std::pow(Au, 0.6) * S;
    double sl = v <= 0 ? (std::min(-aST * v * (1 - VELOCI), 100.0) - aFT * v * VELOCI) * Au * Au * S : 0.3 * aST * v * Au * S;
    if (l > 1) sl *= Fiso;
    double tu = std::max(BASE, h + sl) * M + w; if (tu < 0) tu = 0;
    e->U += (tu - BASE * M) * dt;
    if (w > 0) e->Wp += w * dt; else e->Wn += w * dt;
    att += aa * M;
    // --- fatica a tre compartimenti: chi lavora (MA = attivazione) si affatica, chi e' affaticato recupera
    const Fatica& q = PAR[e->reg[j]];
    double r = aa < RILASCIATO ? q.r : 1.0;
    if (e->continua) { aa = std::max(0.0, aa - e->ferma[j]) * e->umana; r = aa <= RILASCIATO ? q.r : 1 + (q.r - 1) * std::pow(RILASCIATO / aa, 1.6); }
    double R = q.R * r * e->recupera;
    e->MF[j] = std::min(0.99, std::max(0.0, e->MF[j] + dt * (q.F * e->affatica * aa - R * e->MF[j])));
    e->tetto[j] = 1 - e->MF[j];
  }
  e->E += potenza * dt; e->A += att / e->massa_tot * dt; e->t += dt;
  // contrazioni al secondo: ogni volta che la potenza risale sopra la propria media (6 s, con isteresi) se ne conta una;
  // il ritmo e' l'inverso della pausa fra una e l'altra
  e->lento += (potenza - e->lento) * std::min(1.0, dt / 0.15);
  e->T += dt; e->medio += (potenza - e->medio) * std::min(1.0, dt / 6.0);
  if (!e->alto && e->lento > 1.15 * e->medio + 3) {
    double pausa = e->T - e->ultima, r = pausa > 6 ? 0.4 : 1 / std::max(0.2, pausa);
    e->ritmo = e->ritmo > 0 ? 0.5 * (e->ritmo + r) : r; e->ultima = e->T; e->alto = 1;
  } else if (e->alto && e->lento < 0.95 * e->medio) e->alto = 0;
  if (e->T - e->ultima > 6) e->ritmo = 0;
  e->bacino = d->xpos[3 * p->pelvi + 2];
}

void je_recupera(JoiEnergia* e, double s, double re) {
  for (size_t j = 0; j < e->MF.size(); j++) {
    const Fatica& q = PAR[e->reg[j]];
    e->MF[j] *= std::exp(-q.R * q.r * std::max(0.0, re) * s); e->tetto[j] = 1 - e->MF[j];
  }
}
void je_azzera_conti(JoiEnergia* e) {
  e->t = e->E = e->U = e->Wp = e->Wn = e->A = 0; std::fill(e->Ereg, e->Ereg + JE_REGIONI, 0.0);
}
void je_metti_fatica(JoiEnergia* e, const double* r) {
  for (size_t j = 0; j < e->MF.size(); j++) { e->MF[j] = std::min(0.99, std::max(0.0, r[e->reg[j]])); e->tetto[j] = 1 - e->MF[j]; }
}
void je_leggi(const JoiEnergia* e, double* u) {
  double t = e->t > 0 ? e->t : 1; std::fill(u, u + JE_USCITE, 0.0);
  u[0] = e->t; u[1] = e->E / t; u[2] = e->U / t; u[3] = e->Wp / t; u[4] = e->Wn / t; u[5] = e->massa_tot; u[6] = e->A / t; u[7] = e->ritmo;
  double peso[JE_REGIONI] = {0};
  for (size_t j = 0; j < e->MF.size(); j++) {
    // la fatica di una regione conta di piu' nei muscoli grossi
    u[8 + e->reg[j]] += e->MF[j] * e->massa[j]; peso[e->reg[j]] += e->massa[j]; u[22] = std::max(u[22], e->MF[j]); u[24 + e->reg[j]] = std::max(u[24 + e->reg[j]], e->MF[j]);
  }
  for (int r = 0; r < JE_REGIONI; r++) { u[8 + r] /= std::max(1e-9, peso[r]); u[15 + r] = e->Ereg[r] / t; }
  u[23] = e->bacino;
}
}  // extern "C"
