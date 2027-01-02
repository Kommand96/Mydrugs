// Joi 6.9.8 — pensare un movimento prima di farlo: vedi joi_pensa.h. GPL-3.0.
#include "joi_pensa.h"
#include "joi_terreno.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
namespace {
// che cosa si può cambiare e di quanto: 'l' in proporzione (logaritmo), 'a' in più o in meno
struct Leva { const char* n; char t; double s; };
const Leva LEVE[] = {{"A_KD", 'l', .35}, {"A_WF", 'l', .5}, {"A_WFZ", 'l', .5}, {"A_KZ", 'l', .5}, {"A_WPOS", 'l', .5}, {"A_WROT", 'l', .5}, {"A_PMANO", 'l', .6}, {"A_PBRA", 'l', .5}, {"A_PGAMBA", 'l', .6}, {"A_PARIA", 'l', .6}, {"A_VUOTO", 'l', .8}, {"A_KPIE", 'l', .4},
  {"A_TMD", 'l', .3}, {"A_TMZ", 'l', .35}, {"A_TMF", 'l', .35}, {"A_TRAC", 'l', .4}, 
  {"A_MANI", 'l', .2}, {"A_ALTI", 'a', .02}, {"A_INDI", 'a', .03}, {"A_TDRI", 'l', .35}, {"A_INDD", 'a', .02}, {"A_TPESO", 'l', .25}, {"A_TPASSA", 'l', .15}, {"A_TMEZZA", 'l', .3}, {"A_S1", 'a', .012}, {"A_DCM", 'l', .25}, {"A_OLTRE", 'a', .02}, {"A_ANTI", 'a', .015}, {"A_PLAT", 'a', .01},
  {"A_TSP0", 'l', .35}, {"A_TSP1", 'l', .35}, {"A_TSP2", 'l', .35}, {"A_TSTA", 'l', .35}, {"A_TUNI", 'l', .35}, {"A_DCM2", 'l', .3}, {"A_OLTRE2", 'l', .3}, {"A_S2", 'l', .3}, {"A_PLAT2", 'a', .02}, {"A_ANTI2", 'a', .02},
  {"A_COBRA", 'a', 8}, {"A_COBRAT", 'l', .5}};      // le ultime SOLO_T servono sui terreni: sfilare il braccio rimasto sotto (in pendenza pesa di più)
const int NV = sizeof LEVE / sizeof *LEVE, SOLO_T = 2, NS = 7, OGNI = 20; const double SV[NS] = {.02, .02, .02, .07, .07, .07, .25};
struct Scelta { double par[NV], viva[NS]; };
// i tratti: si prova un tratto intero, e si passa al prossimo solo quando è riuscito.  Un tratto finisce quando comincia la fase del tratto dopo (l'ultimo: quando sta in piedi)
const int TR[12] = {0, 0, 1, 1, 1, 2, 3, 3, 4, 4, 5, 5};
// sotto BENE un tratto riuscito si tiene subito; dopo BASTA prove si tiene il migliore fra i riusciti; dopo MOLTE senza riuscire si rifà il tratto prima (dall'affondo in su si insiste di più: MOLTE_SU)
int BASTA = 6, MOLTE = 14, MOLTE_SU = 40; double BENE = .5;
double GOM_MAX = 1.3, CALA_MAX = .10;      // a quattro zampe: di quanto i gomiti (rad) e il baricentro (m) possono cedere prima di dire che sta crollando
struct Nodo { int passo; double av; std::vector<char> mot; void* al; Scelta u; };
struct Caso { unsigned long long z; double u() { z += 0x9E3779B97F4A7C15ull; unsigned long long x = z; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull; x = (x ^ (x >> 27)) * 0x94D049BB133111EBull; x ^= x >> 31; return (x >> 11) * (1. / 9007199254740992.); } double n() { double a = u(), b = u(); return sqrt(-2 * log(a + 1e-300)) * cos(2 * M_PI * b); } };
}
struct JoiPensa {
  const mjModel* m; JoiMotore* s; JoiAlzata* a; JoiPmc* pm; void* vergine; int leva[NV]; Scelta adesso; Caso caso;
  std::vector<Nodo> strada, via, buona, rotta, prefissi; std::vector<int> inizi;      // la strada già decisa, la prova di adesso, la migliore riuscita e la migliore fallita di questo tratto, dove cominciano i tratti
  double linea = 0, meglio, verso, vale, somma, costo, ult, lontano, prima[10][4]; int quale, contati, ip, tratto_ = -1, buona_passo; double rotto; bool entrato; Scelta buona_u, rotta_u; int meta_ = 99, fase0, passo, fine, falliti, prove, male, pmc, esito, rami; long fatti, max_; std::vector<double> q0, v0, a0;
  std::vector<double> piano; int pp, pn;      // in esecuzione: prossimo cambio, quanti
  void butta(std::vector<Nodo>& v, size_t da_) { for (size_t i = da_; i < v.size(); i++) ja_butta(v[i].al); v.resize(da_); }
  void metti(const Scelta& u) { adesso = u; for (int i = 0; i < NV; i++) ja_scosta(leva[i], LEVE[i].t, u.par[i]); ja_applica(a); mju_copy(ja_viva(a), u.viva, NS); }
  void parti() { for (int i = 0; i < NV; i++) ja_scosta(leva[i], LEVE[i].t, 0); ja_rimetti(a, vergine); joi_guida(s, NULL, NULL); joi_dati(s)->time = 0; joi_riparti(s, q0.data(), v0.data(), a0.data()); if (fase0 < 0) ja_inizia(a); else ja_riprendi(a, fase0, verso); mju_zero(ja_viva(a), 8); passo = 0; pmc = 0; male = 0; ip = -1; }
  // un punto a cui si può tornare; da qui in poi il corpo riparte come se ci fosse appena tornato
  void punto(std::vector<Nodo>* v, double av) { Nodo n; n.passo = passo; n.av = av; n.u = adesso; n.mot.resize(joi_istantanea(s, NULL)); joi_istantanea(s, n.mot.data()); n.al = ja_copia(a); ja_rimetti(a, n.al); if (v) v->push_back(std::move(n)); else ja_butta(n.al); }
  void torna(const Nodo& n) { joi_ripristina(s, n.mot.data()); ja_rimetti(a, n.al); metti(n.u); passo = n.passo; pmc = 0; male = 0; ip = -1; }
  // 1 va bene, 2 finito bene, 0 sta cadendo.  av: a che punto della strada è; costo: quanto il corpo è lontano da dove deve (1: al limite di ciò che si recupera)
  int avanti(double* av) {
    int r = joi_passo(s); passo++; mjData* d = joi_dati(s); costo = 0; if (!r) { *av = pmc ? JA_FATTO * 100 + .002 * pmc : 0; return 0; }
    if (pmc) { *av = JA_FATTO * 100 + .002 * pmc; fermo = jp_ferma(pm) ? fermo + 1 : 0; if (++pmc > 1200) return 0; return fermo >= 100 ? 2 : 1; }      // in piedi davvero: ferma e in equilibrio per un secondo
    double u[12]; ja_stato(a, u); int f = (int)u[0]; *av = f * 100 + u[1]; if (u[2] > 0) return 0; if (f >= meta_ && u[1] > .015) return 2;
    double x = d->subtree_com[0] - u[9], y = d->subtree_com[1] - u[10], e = hypot(x, y); if (ip < 0) { for (int i = 0; i < 10; i++) { prima[i][0] = x; prima[i][1] = y; prima[i][2] = d->subtree_com[0]; prima[i][3] = d->subtree_com[1]; } ip = 0; }
    double vx = (x - prima[ip][0]) / .1, vy = (y - prima[ip][1]) / .1; const double vc[2] = {(d->subtree_com[0] - prima[ip][2]) / .1, (d->subtree_com[1] - prima[ip][3]) / .1}; prima[ip][0] = x; prima[ip][1] = y; prima[ip][2] = d->subtree_com[0]; prima[ip][3] = d->subtree_com[1]; ip = (ip + 1) % 10;
    auto q = [](double z) { return z * z; }; double ez = d->subtree_com[2] - u[11]; bool male_ = false;
    if (f == JA_GOMITI && u[1] < .015 && ja_prona_scarto(a) > 2.5) return 0;      // da una posizione storta (un braccio sotto, una coscia accavallata) non si comincia a spingere
    if (f >= JA_GOMITI) costo = q(hypot(x + .25 * vx, y + .25 * vy) / (f < JA_ALTE ? .1 : .05)) + q(u[6] / .25);
    if (f == JA_BAMBINA || f == JA_RACCOLTA) { double g = ja_gomiti(a); costo += q(g / .5); male_ = (g > GOM_MAX || ez < -CALA_MAX) && (f == JA_RACCOLTA || u[1] > .8); }
    if (f >= JA_ALTE) { costo += q(ez / .08); male_ = e > .12 || u[6] > .33 || fabs(ez) > .16; }
    if (f >= JA_PIEDE) { double sa = ja_scarto_appoggi(a); costo += q(fmin(sa, .3) / .08); male_ = male_ || sa > (f == JA_SU ? .16 : .33) || (f == JA_SU && (fabs(ez) > .11 || e > .10)); }
    if (f == JA_MEZZA || f == JA_SU) { double o[2]; ja_piede_davanti(a, o); costo += q(fmax(fabs(o[0] + .33) - .10, 0) / .06) + q(fmax(fabs(o[1] + .20) - .08, 0) / .06); }      // il piede davanti dev'essere davvero davanti
    if (f == JA_MEZZA || (f == JA_SU && u[1] < .6)) { linea = ja_linea(a, vc); costo += q(fmin(linea, 0) / .03) + (f == JA_SU ? 1 : fmin(1, u[1] / .6)) * q(fmax(linea, 0) / .03); }      // dove il corpo sta andando deve cadere sulla riga fra i due piedi: di fianco non c'è altro che regga
    if (male_) { if (++male > 15) return 0; } else male = 0;
    if (f == JA_FATTO) { joi_a_terra(s, 0); jp_parti(pm, d->qpos); pmc = 1; fermo = 0; } return 1; }
  bool arrivato_() { double u[12]; ja_stato(a, u); return u[0] >= JA_MEZZA || pmc; }
  // una variante: poche manopole o molte, di poco o di molto; ogni tanto si riparte dai valori di sempre
  Scelta cambia(const Scelta& u0) { static const double S[4] = {.25, .5, 1, 2}; Scelta u = u0; double k = S[(int)(caso.u() * 4)], p = .1 + .5 * caso.u(); bool capo = caso.u() < .3; for (int i = 0; i < (jt_attivo ? NV : NV - SOLO_T); i++) { if (capo) u.par[i] = 0; if (caso.u() > p) continue; u.par[i] += caso.n() * k * LEVE[i].s; } for (int i = 0; i < NS; i++) { if (capo) u.viva[i] = 0; if (caso.u() < p) u.viva[i] = .5 * u.viva[i] + caso.n() * k * SV[i]; } return u; }
  // comincia una prova: dall'inizio del tratto, oppure (metà delle volte) da un po' prima del punto in cui è fallita la migliore
  void prova() {
    butta(via, 0); const Nodo* da = &strada.back(); Scelta u = da->u; prima_u = u; if (quale > 0) {
      int n = (int)rotta.size(); if (vale > 1e8 && n > 2 && caso.u() < .5) { double f = caso.u(); int i = n - 2 - (int)(f * f * (n - 1)); if (i < 0) i = 0; prima_u = rotta_u; for (int z = 0; z <= i; z++) { Nodo c = rotta[z]; c.al = ja_copia_di(rotta[z].al); via.push_back(std::move(c)); } da = &via.back(); u = cambia(da->u); }
      else prima_u = u = cambia(vale < 1e8 ? buona_u : caso.u() < .5 && n ? rotta_u : da->u); }
    torna(*da); metti(u); if (!via.empty()) via.back().u = u; somma = ult = lontano = 0; contati = 0; entrato = false; prove++; quale++; }
  int fermo = 0; Scelta prima_u;      // la scelta fatta all'inizio del tratto, in questa prova
  void tratto(bool daccapo) { quale = daccapo; rotto = 0; vale = 1e9; butta(buona, 0); butta(rotta, 0); inizi.push_back((int)strada.size() - 1); prova(); }
};
extern "C" {
JoiPensa* jr_crea(const mjModel* m, JoiMotore* s, JoiAlzata* a, JoiPmc* pm) { JoiPensa* r = new JoiPensa(); r->m = m; 
#ifdef JOI_PROVE
  { const char* z; if ((z = getenv("BASTA"))) BASTA = atoi(z); if ((z = getenv("MOLTE"))) MOLTE = atoi(z); if ((z = getenv("GOM_MAX"))) GOM_MAX = atof(z); if ((z = getenv("CALA_MAX"))) CALA_MAX = atof(z); if ((z = getenv("MOLTE_SU"))) MOLTE_SU = atoi(z); if ((z = getenv("BENE"))) BENE = atof(z); }
#endif
  r->s = s; r->a = a; r->pm = pm; for (int i = 0; i < NV; i++) { r->leva[i] = -1; for (int j = 0; j < ja_npar(); j++) if (!strcmp(ja_nome(j), LEVE[i].n)) r->leva[i] = j; if (r->leva[i] < 0) { delete r; return NULL; } } r->vergine = ja_copia(a); return r; }
void jr_libera(JoiPensa* r) { r->butta(r->buona, 0); r->butta(r->rotta, 0); r->butta(r->strada, 0); r->butta(r->via, 0); ja_butta(r->vergine); delete r; }
void jr_inizia(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, unsigned seme, double secondi) {
  const mjModel* m = r->m; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->fase0 = fase; r->verso = verso; r->caso.z = seme * 7919ull + 1; r->max_ = (long)(secondi * 100); r->butta(r->strada, 0); r->butta(r->via, 0);
  r->butta(r->buona, 0); r->butta(r->rotta, 0); r->parti(); Scelta u; memset(u.par, 0, sizeof u.par); memset(u.viva, 0, sizeof u.viva); r->metti(u); r->punto(&r->strada, 0); r->meglio = 0; r->falliti = 0; r->prove = 0; r->esito = 0; r->fatti = 0; r->fine = 0; r->rami = 0; r->inizi.clear(); r->tratto_ = -1; r->tratto(false); }
// per addestrare fuori dalla pagina: un tentativo solo, senza pensare, e quanto vale (0 perfetto, sopra 1 caduta).  dopo: secondi da reggere nella fase d'arrivo
static double vota(JoiPensa* r, int n0, int fase, int meta, double dopo, double* durata) {
  int mm = r->meta_; r->meta_ = 99; double somma = 0, ult = 0, pr = 0, alto = 0; int n = 0, bene = 0;
  for (; n < 6000; n++) { double av, u[12]; if (!r->pmc && r->passo % OGNI == 0) r->punto(NULL, 0); int v = r->avanti(&av); if (v == 0) break; if (!r->pmc) { double w[12]; ja_stato(r->a, w); if ((int)w[0] == JA_DRITTA) { const double* c = joi_dati(r->s)->subtree_com; alto = fmax(alto, fmin((c[2] - jt_quota(c[0], c[1], NULL) - .41) / .12, 1)); } } if (r->pmc) pr = JA_FATTO - fase + .02 * r->pmc; else { ja_stato(r->a, u); pr = u[0] - fase + fmin(u[1] / fmax(ja_durata(r->a), .01), 1); } somma += fmin(r->costo, 20); ult = .97 * ult + .03 * fmin(r->costo, 20); if (v == 2) { bene = 1; break; } if (meta <= JA_FATTO && !r->pmc) { ja_stato(r->a, u); if ((int)u[0] >= meta && u[1] >= dopo) { bene = 1; n++; break; } } }
  r->meta_ = mm; if (durata) *durata = .01 * (n + n0); double dove = 0; { double o[2]; ja_piede_davanti(r->a, o); auto q = [](double z) { return fmin(z * z, 2.); }; if (meta == JA_GOMITI && bene) dove += .1 * ja_prona_scarto(r->a) + .01 * .01 * n; if (meta == JA_SU && bene) dove += .3 * q(r->linea / .03); if (fase <= JA_PIEDE && r->arrivato_()) dove += .15 * (q(fmax(fabs(o[0] + .34) - .05, 0) / .08) + q(fmax(fabs(o[1] + .18) - .06, 0) / .08)); }
  return dove + (bene ? .02 * somma / (n ? n : 1) + .04 * ult : 1 + 1 / (1 + pr) - .3 * alto + .03 * fmin(somma / (n + 1), 8)); }
static void posto(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso) { const mjModel* m = r->m; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->fase0 = fase; r->verso = verso; r->butta(r->strada, 0); r->butta(r->via, 0); r->butta(r->buona, 0); r->butta(r->rotta, 0); r->parti(); }
double jr_voto(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, int meta, double dopo, double* durata) { posto(r, qpos, qvel, act, fase, verso); return vota(r, 0, fase, meta, dopo, durata); }
// la prima parte, uguale per tutti i tentativi, si fa una volta: fino a poco prima della fase `da`.  Rende quanti prefissi ci sono, 0 se cade
int jr_prefisso(JoiPensa* r, const double* qpos, const double* qvel, const double* act, int fase, double verso, int da) { posto(r, qpos, qvel, act, fase, verso); Scelta u; memset(&u, 0, sizeof u); r->metti(u); int mm = r->meta_; r->meta_ = 99; int ok = 0;
  for (int n = 0; n < 2000; n++) { double av, v[12]; if (r->passo % OGNI == 0) r->punto(&r->via, 0); if (r->avanti(&av) != 1) break; ja_stato(r->a, v); if (v[0] >= da) { r->prefissi.push_back(std::move(r->via.back())); r->via.pop_back(); ok = (int)r->prefissi.size(); break; } }
  r->meta_ = mm; r->butta(r->via, 0); return ok; }
double jr_voto_da(JoiPensa* r, int i, int fase, int meta, double dopo, double* durata) { r->torna(r->prefissi[i]); return vota(r, r->passo, fase, meta, dopo, durata); }
void jr_meta(JoiPensa* r, int fase) { r->meta_ = fase; }
int jr_giro(JoiPensa* r, int passi) {
  for (; passi > 0 && !r->esito; passi--) {
    if (!r->pmc && r->passo % OGNI == 0 && (r->via.empty() ? r->passo > r->strada.back().passo : r->passo > r->via.back().passo)) { r->punto(&r->via, 0); }
    double av; int v = r->avanti(&av); r->fatti++; r->somma += fmin(r->costo, 20); r->contati++; r->ult = .95 * r->ult + .05 * fmin(r->costo, 20); if (av > r->lontano) r->lontano = av;
    int qui = TR[r->fase0 < 0 ? 0 : r->fase0]; if (v == 1 && !r->pmc) { double u[12]; ja_stato(r->a, u); qui = TR[(int)u[0]]; if (r->tratto_ < 0) r->tratto_ = qui; } else if (r->pmc) qui = TR[JA_FATTO];
    if (v && qui >= r->tratto_) r->entrato = true;
    bool fatto = v == 2 || (v == 1 && qui > r->tratto_), caduta = v == 0 || (v == 1 && r->entrato && qui < r->tratto_) || r->passo >= 9000;
    if (!fatto && !caduta) { if (r->fatti >= r->max_) { r->esito = -1; break; } continue; }
    if (fatto) { double J = v == 2 ? 0 : .3 * r->somma / r->contati + r->ult; if (J < r->vale) { r->vale = J; r->butta(r->buona, 0); r->buona.swap(r->via); r->buona_u = r->prima_u; r->buona_passo = r->passo; }
      if (av > r->meglio) r->meglio = av; }
    else if (!r->via.empty() && (r->rotta.empty() || r->lontano > r->rotto)) { r->rotto = r->lontano; if (r->lontano > r->meglio) r->meglio = r->lontano; r->butta(r->rotta, 0); r->rotta.swap(r->via); r->rotta_u = r->prima_u; }
    if (r->vale < BENE || (r->vale < 1e8 && r->quale >= BASTA)) {      // tratto riuscito: si tiene, e il prossimo comincia dall'ultimo punto prima del confine (così la fase nuova nasce già con le sue scelte)
      r->strada.back().u = r->buona_u; for (Nodo& n : r->buona) r->strada.push_back(std::move(n)); r->buona.clear(); if (v == 2 || r->tratto_ == TR[JA_SU]) { r->esito = 1; r->fine = r->buona_passo; break; }
      r->tratto_++; { Scelta z; memset(&z, 0, sizeof z); r->strada.back().u = z; } r->tratto(false); }
    else if (r->quale >= (r->tratto_ >= TR[JA_PIEDE] ? MOLTE_SU : MOLTE)) { r->rami++; int n = r->inizi.back(); r->inizi.pop_back(); if (!r->inizi.empty()) { n = r->inizi.back(); r->inizi.pop_back(); r->tratto_--; } r->butta(r->strada, n + 1); r->tratto(true); }
    else r->prova();
    if (r->fatti >= r->max_ && !r->esito) { r->esito = -1; break; } }
  return r->esito; }
void jr_conti(const JoiPensa* r, double* u) { double v[8] = {.01 * r->fatti, (double)r->prove, r->meglio, .01 * r->fine, (double)r->strada.size(), (double)r->rami, r->vale, (double)r->esito}; memcpy(u, v, sizeof v); }
int jr_piano(const JoiPensa* r, double* o, int max) { int k = 0; auto W = [&](double x) { if (o && k < max) o[k] = x; k++; }; W(r->fase0); W(r->verso); W(r->fine); int nc = 0; std::vector<const Nodo*> c; for (const Nodo& n : r->strada) { if (c.empty() || memcmp(&n.u, &c.back()->u, sizeof(Scelta))) { c.push_back(&n); nc++; } } W(nc); for (const Nodo* n : c) { W(n->passo); for (int i = 0; i < NV; i++) W(n->u.par[i]); for (int i = 0; i < NS; i++) W(n->u.viva[i]); } return k; }
int jr_esegui(JoiPensa* r, const double* qpos, const double* qvel, const double* act, const double* piano, int n) { const mjModel* m = r->m; if (n < 4) return 0; r->q0.assign(qpos, qpos + m->nq); r->v0.assign(qvel, qvel + m->nv); r->a0.assign(act, act + m->na); r->piano.assign(piano, piano + n); r->fase0 = (int)piano[0]; r->verso = piano[1]; r->pn = (int)piano[3]; r->pp = 0; r->parti(); Scelta u; memset(u.par, 0, sizeof u.par); memset(u.viva, 0, sizeof u.viva); r->metti(u); return 1; }
// solo per le prove: quanto lo stato di adesso è lontano da quello pensato allo stesso passo (-1: non c'era un punto)
double jr_scarto(const JoiPensa* r) { int ns = mj_stateSize(r->m, mjSTATE_INTEGRATION); std::vector<double> z(ns); mj_getState(r->m, joi_dati(r->s), z.data(), mjSTATE_INTEGRATION); for (const Nodo& n : r->strada) if (n.passo == r->passo) { const double* w = (const double*)n.mot.data(); double m_ = 0; for (int i = 0; i < ns; i++) m_ = fmax(m_, fabs(z[i] - w[i])); return m_; } return -1; }
int jr_passo(JoiPensa* r) {
  if (!r->pmc && r->passo % OGNI == 0) { r->punto(NULL, 0); const double* p = r->piano.data() + 4 + r->pp * (1 + NV + NS); if (r->pp < r->pn && (int)p[0] == r->passo) { Scelta u; memcpy(u.par, p + 1, sizeof u.par); memcpy(u.viva, p + 1 + NV, sizeof u.viva); r->metti(u); r->pp++; } }
  double av; int v = r->avanti(&av); return v; }
}
