// Joi 6.9.8 — pensare un movimento prima di farlo: vedi joi_pensa.h. GPL-3.0.
#include "joi_pensa.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
namespace {
// che cosa si può cambiare e di quanto: 'l' in proporzione (logaritmo), 'a' in più o in meno
struct Leva { const char* n; char t; double s; };
const Leva LEVE[] = {{"A_KD", 'l', .35}, {"A_WF", 'l', .5}, {"A_WFZ", 'l', .5}, {"A_KZ", 'l', .5}, {"A_WPOS", 'l', .5}, {"A_WROT", 'l', .5}, {"A_PMANO", 'l', .6}, {"A_PBRA", 'l', .5}, {"A_PGAMBA", 'l', .6}, {"A_PARIA", 'l', .6}, {"A_VUOTO", 'l', .8}, {"A_WPM", 'l', .6}, {"A_KMAN", 'l', .4}, {"A_KPIE", 'l', .4},
  {"A_TCHI", 'l', .3}, {"A_TMAN", 'l', .3}, {"A_TMP", 'l', .3}, {"A_TMD", 'l', .3}, {"A_TMS", 'l', .35}, {"A_TMR", 'l', .5}, {"A_TMZ", 'l', .35}, {"A_TMF", 'l', .35}, {"A_MLASC", 'l', .3}, {"A_TRAC", 'l', .4}, {"A_MPA", 'l', .4}, {"A_MAL", 'l', .4}, {"A_TMPO", 'l', .3}, {"A_CX", 'a', .02}, {"A_CY", 'a', .02}, {"A_MXR", 'a', .03}, {"A_MXL", 'a', .03}, {"A_MYPO", 'a', .05}, {"A_TMV", 'a', .05},
  {"A_TALTE", 'l', .3}, {"A_MANI", 'l', .2}, {"A_ALTI", 'a', .02}, {"A_INDI", 'a', .03}, {"A_TDRI", 'l', .35}, {"A_INDD", 'a', .02}, {"A_TPESO", 'l', .25}, {"A_TPASSA", 'l', .15}, {"A_TMEZZA", 'l', .3}, {"A_S1", 'a', .012}, {"A_DCM", 'l', .25}, {"A_OLTRE", 'a', .02}, {"A_ANTI", 'a', .015}, {"A_PLAT", 'a', .01},
  {"A_TSP0", 'l', .35}, {"A_TSP1", 'l', .35}, {"A_TSP2", 'l', .35}, {"A_TSTA", 'l', .35}, {"A_TUNI", 'l', .35}, {"A_DCM2", 'l', .3}, {"A_OLTRE2", 'l', .3}, {"A_S2", 'l', .3}, {"A_PLAT2", 'a', .02}, {"A_ANTI2", 'a', .02}};
const int NV = sizeof LEVE / sizeof *LEVE, NS = 7, OGNI = 20; const double SV[NS] = {.02, .02, .02, .07, .07, .07, .25};
struct Scelta { double par[NV], viva[NS]; };
// quante continuazioni confronta, per quanto le guarda e quanto ne tiene (passi di 10 ms); sotto BENE non cerca altro
int QUANTE = 14, GUARDA = 100, TIENE = 40; double BENE = .8;
struct Nodo { int passo; double av; std::vector<char> mot; void* al; Scelta u; };
struct Caso { unsigned long long z; double u() { z += 0x9E3779B97F4A7C15ull; unsigned long long x = z; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull; x = (x ^ (x >> 27)) * 0x94D049BB133111EBull; x ^= x >> 31; return (x >> 11) * (1. / 9007199254740992.); } double n() { double a = u(), b = u(); return sqrt(-2 * log(a + 1e-300)) * cos(2 * M_PI * b); } };
}
struct JoiPensa {
  const mjModel* m; JoiMotore* s; JoiAlzata* a; JoiPmc* pm; void* vergine; double* leva[NV]; double base[NV]; Scelta adesso; Caso caso;
  std::vector<Nodo> strada, via, scelta; Scelta migliore; double meglio, verso, vale, somma, costo, prima[10][2]; int quale, contati, ip; int meta_ = 99, fase0, passo, fine, falliti, prove, male, pmc, esito, rami; long fatti, max_; std::vector<double> q0, v0, a0;
  std::vector<double> piano; int pp, pn;      // in esecuzione: prossimo cambio, quanti
  void butta(std::vector<Nodo>& v, size_t da_) { for (size_t i = da_; i < v.size(); i++) ja_butta(v[i].al); v.resize(da_); }
  void metti(const Scelta& u) { adesso = u; for (int i = 0; i < NV; i++) *leva[i] = u.par[i]; mju_copy(ja_viva(a), u.viva, NS); }
  void parti() { for (int i = 0; i < NV; i++) *leva[i] = base[i]; ja_rimetti(a, vergine); joi_guida(s, NULL, NULL); joi_dati(s)->time = 0; joi_riparti(s, q0.data(), v0.data(), a0.data()); if (fase0 < 0) ja_inizia(a); else ja_riprendi(a, fase0, verso); mju_zero(ja_viva(a), 8); passo = 0; pmc = 0; male = 0; ip = -1; }
  // un punto a cui si può tornare; da qui in poi il corpo riparte come se ci fosse appena tornato
  void punto(std::vector<Nodo>* v, double av) { Nodo n; n.passo = passo; n.av = av; n.u = adesso; n.mot.resize(joi_istantanea(s, NULL)); joi_istantanea(s, n.mot.data()); n.al = ja_copia(a); ja_rimetti(a, n.al); if (v) v->push_back(std::move(n)); else ja_butta(n.al); }
  void torna(const Nodo& n) { joi_ripristina(s, n.mot.data()); ja_rimetti(a, n.al); metti(n.u); passo = n.passo; pmc = 0; male = 0; ip = -1; }
  // 1 va bene, 2 finito bene, 0 sta cadendo.  av: a che punto della strada è; costo: quanto il corpo è lontano da dove deve (1: al limite di ciò che si recupera)
  int avanti(double* av) {
    int r = joi_passo(s); passo++; mjData* d = joi_dati(s); costo = 0; if (!r) { *av = pmc ? JA_FATTO * 100 + .002 * pmc : 0; return 0; }
    if (pmc) { *av = JA_FATTO * 100 + .002 * pmc; return ++pmc > 250 ? 2 : 1; }
    double u[12]; ja_stato(a, u); int f = (int)u[0]; *av = f * 100 + u[1]; if (u[2] > 0) return 0; if (f >= meta_ && u[1] > .015) return 2;
    double x = d->subtree_com[0] - u[9], y = d->subtree_com[1] - u[10], e = hypot(x, y); if (ip < 0) { for (int i = 0; i < 10; i++) { prima[i][0] = x; prima[i][1] = y; } ip = 0; }
    double vx = (x - prima[ip][0]) / .1, vy = (y - prima[ip][1]) / .1; prima[ip][0] = x; prima[ip][1] = y; ip = (ip + 1) % 10;
    auto q = [](double z) { return z * z; }; double ez = d->subtree_com[2] - u[11]; bool male_ = false;
    if (f >= JA_GOMITI) costo = q(hypot(x + .25 * vx, y + .25 * vy) / (f < JA_ALTE ? .1 : .05)) + q(u[6] / .25);
    if (f >= JA_ALTE) { costo += q(ez / .08); male_ = e > .12 || u[6] > .33 || fabs(ez) > .16; }
    if (f >= JA_PIEDE) { double sa = ja_scarto_appoggi(a); costo += q(fmin(sa, .3) / .08); male_ = male_ || sa > .33; }
    if (f == JA_MEZZA || f == JA_SU) { double o[2]; ja_piede_davanti(a, o); costo += q(fmax(fabs(o[0] + .33) - .10, 0) / .06) + q(fmax(fabs(o[1] + .20) - .08, 0) / .06); }      // il piede davanti dev'essere davvero davanti
    if (male_) { if (++male > 15) return 0; } else male = 0;
    if (f == JA_FATTO) { joi_a_terra(s, 0); jp_parti(pm, d->qpos); pmc = 1; } return 1; }
  // nel mezzo del passo in ginocchio non si giudica: si aspetta di vedere dove atterra il piede
  bool sospeso() { double u[12]; ja_stato(a, u); int f = (int)u[0]; return f == JA_PIEDE || (f == JA_MEZZA && u[1] < .3); }
  Scelta cambia(const Scelta& u0) { static const double S[3] = {.5, 1, 2}; Scelta u = u0; double k = S[(int)(caso.u() * 3)], p = .15 + .5 * caso.u(); bool capo = caso.u() < .25; for (int i = 0; i < NV; i++) { if (capo) u.par[i] = base[i]; if (caso.u() > p) continue; double z = caso.n() * k * LEVE[i].s; if (LEVE[i].t == 'l') u.par[i] *= exp(z); else u.par[i] += z; } for (int i = 0; i < NS; i++) { if (capo) u.viva[i] = 0; if (caso.u() < p) u.viva[i] = .5 * u.viva[i] + caso.n() * k * SV[i]; } return u; }
  void prova() { const Nodo& n = strada.back(); Scelta u = quale && caso.u() < .35 && vale < 1000 ? cambia(migliore) : quale ? cambia(n.u) : n.u; torna(n); metti(u); somma = 0; contati = 0; butta(via, 0); prove++; }
  void nuovo() { quale = 0; vale = 1e9; butta(scelta, 0); prova(); }
};
extern "C" {
JoiPensa* jr_crea(const mjModel* m, JoiMotore* s, JoiAlzata* a, JoiPmc* pm) { JoiPensa* r = new JoiPensa(); r->m = m; { const char* z; if ((z = getenv("QUANTE"))) QUANTE = atoi(z); if ((z = getenv("GUARDA"))) GUARDA = atoi(z); if ((z = getenv("TIENE"))) TIENE = atoi(z); if ((z = getenv("BENE"))) BENE = atof(z); } r->s = s; r->a = a; r->pm = pm; for (int i = 0; i < NV; i++) { r->leva[i] = NULL; for (int j = 0; j < ja_npar(); j++) if (!strcmp(ja_nome(j), LEVE[i].n)) r->leva[i] = ja_par(j); if (!r->leva[i]) { delete r; return NULL; } r->base[i] = *r->leva[i]; } r->vergine = ja_copia(a); return r; }
void jr_libera(JoiPensa* r) { r->butta(r->scelta, 0); r->butta(r->strada, 0); r->butta(r->via, 0); ja_butta(r->vergine); delete r; }
void jr_inizia(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, unsigned seme, double secondi) {
  const mjModel* m = r->m; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->fase0 = fase; r->verso = verso; r->caso.z = seme * 7919ull + 1; r->max_ = (long)(secondi * 100); r->butta(r->strada, 0); r->butta(r->via, 0);
  r->butta(r->scelta, 0); r->parti(); Scelta u; memcpy(u.par, r->base, sizeof u.par); memset(u.viva, 0, sizeof u.viva); r->metti(u); r->punto(&r->strada, 0); r->meglio = 0; r->falliti = 0; r->prove = 0; r->esito = 0; r->fatti = 0; r->fine = 0; r->rami = 0; r->nuovo(); }
// per addestrare fuori dalla pagina: un tentativo solo, senza pensare, e quanto vale (0 perfetto, sopra 1 caduta).  dopo: secondi da reggere nella fase d'arrivo
double jr_voto(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, int meta, double dopo, double* durata) {
  const mjModel* m = r->m; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->fase0 = fase; r->verso = verso; r->butta(r->strada, 0); r->butta(r->via, 0); r->butta(r->scelta, 0); r->parti(); int mm = r->meta_; r->meta_ = 99; double somma = 0, ult = 0; int n = 0, v = 1, bene = 0;
  for (; n < 2000; n++) { double av, u[12]; v = r->avanti(&av); if (v == 0) break; somma += fmin(r->costo, 20); ult = .97 * ult + .03 * fmin(r->costo, 20); if (v == 2) { bene = 1; break; } if (meta <= JA_FATTO && !r->pmc) { ja_stato(r->a, u); if ((int)u[0] >= meta && u[1] >= dopo) { bene = 1; n++; break; } } }
  r->meta_ = mm; if (durata) *durata = .01 * n; return bene ? .02 * somma / (n ? n : 1) + .04 * ult : 1 + 1 / (1 + .01 * n) + .01 * fmin(somma / (n + 1), 20); }
void jr_meta(JoiPensa* r, int fase) { r->meta_ = fase; }
int jr_giro(JoiPensa* r, int passi) {
  for (; passi > 0 && !r->esito; passi--) { double av; int v = r->avanti(&av); r->fatti++; r->somma += r->costo; r->contati++; int n0 = r->strada.back().passo;
    if (v == 1) { if (!r->pmc && r->passo % OGNI == 0) r->punto(&r->via, av); if (r->passo < 9000 && (r->pmc || r->passo - n0 < GUARDA || (r->passo - n0 < 3 * GUARDA && r->sospeso()))) continue; if (r->passo >= 9000) v = 0; }
    double J = v == 2 ? -1 : v == 0 ? 1e6 - r->contati : r->somma / r->contati + r->costo;
    if (J < r->vale) { r->vale = J; r->migliore = r->adesso; r->butta(r->scelta, 0); r->scelta.swap(r->via); }
    if (v == 2 || ++r->quale >= QUANTE * (1 + (r->falliti > 2)) || (r->quale == 1 && J < BENE)) {
      if (r->vale < 1000) { r->strada.back().u = r->migliore; for (Nodo& n : r->scelta) { if (v == 2 || n.passo <= n0 + TIENE) r->strada.push_back(std::move(n)); else ja_butta(n.al); } r->scelta.clear(); if (r->strada.back().av > r->meglio + .3) { r->meglio = r->strada.back().av; r->falliti = 0; } }
      else { r->rami++; r->falliti++; int n = (int)r->strada.size() - 1 - r->falliti * TIENE / OGNI; r->butta(r->strada, n < 1 ? 1 : n); }      // nessuna continuazione regge: si torna più indietro
      if (v == 2) { r->esito = 1; r->fine = r->passo; break; }
      if (r->fatti >= r->max_) { r->esito = -1; break; }
      r->nuovo(); }
    else { if (r->fatti >= r->max_) { r->esito = -1; break; } r->prova(); } }
  return r->esito; }
void jr_conti(const JoiPensa* r, double* u) { double v[8] = {.01 * r->fatti, (double)r->prove, r->meglio, .01 * r->fine, (double)r->strada.size(), (double)r->rami, r->vale, (double)r->esito}; memcpy(u, v, sizeof v); }
int jr_piano(const JoiPensa* r, double* o, int max) { int k = 0; auto W = [&](double x) { if (o && k < max) o[k] = x; k++; }; W(r->fase0); W(r->verso); W(r->fine); int nc = 0; std::vector<const Nodo*> c; for (const Nodo& n : r->strada) { if (c.empty() || memcmp(&n.u, &c.back()->u, sizeof(Scelta))) { c.push_back(&n); nc++; } } W(nc); for (const Nodo* n : c) { W(n->passo); for (int i = 0; i < NV; i++) W(n->u.par[i]); for (int i = 0; i < NS; i++) W(n->u.viva[i]); } return k; }
int jr_esegui(JoiPensa* r, const double* qpos, const double* qvel, const double* act, const double* piano, int n) { const mjModel* m = r->m; if (n < 4) return 0; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->piano.assign(piano, piano + n); r->fase0 = (int)piano[0]; r->verso = piano[1]; r->pn = (int)piano[3]; r->pp = 0; r->parti(); Scelta u; memcpy(u.par, r->base, sizeof u.par); memset(u.viva, 0, sizeof u.viva); r->metti(u); return 1; }
// solo per le prove: quanto lo stato di adesso è lontano da quello pensato allo stesso passo (-1: non c'era un punto)
double jr_scarto(const JoiPensa* r) { int ns = mj_stateSize(r->m, mjSTATE_INTEGRATION); std::vector<double> z(ns); mj_getState(r->m, joi_dati(r->s), z.data(), mjSTATE_INTEGRATION); for (const Nodo& n : r->strada) if (n.passo == r->passo) { const double* w = (const double*)n.mot.data(); double m_ = 0; for (int i = 0; i < ns; i++) m_ = fmax(m_, fabs(z[i] - w[i])); return m_; } return -1; }
int jr_passo(JoiPensa* r) {
  if (!r->pmc && r->passo % OGNI == 0) { r->punto(NULL, 0); const double* p = r->piano.data() + 4 + r->pp * (1 + NV + NS); if (r->pp < r->pn && (int)p[0] == r->passo) { Scelta u; memcpy(u.par, p + 1, sizeof u.par); memcpy(u.viva, p + 1 + NV, sizeof u.viva); r->metti(u); r->pp++; } }
  double av; int v = r->avanti(&av); if (v == 0) return 0; return r->pmc > 1 ? 2 : 1; }
}
