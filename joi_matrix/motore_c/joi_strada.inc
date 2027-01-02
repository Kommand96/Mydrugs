// Joi 6.9.8 — pensare un tratto di strada prima di farlo (vedi joi_strada.h). GPL-3.0. È incluso in fondo a joi_pmc.cpp, perché lavora sullo stato interno del passo.
#include "joi_strada.h"
struct JoiStrada {
  struct Nodo { int passo; std::vector<char> mot; JoiPmc pm; };
  JoiPmc* pm; JoiMotore* s; unsigned long long caso; std::vector<Nodo> via, buona;      // i punti dove comincia ogni passo: della prova di adesso e di quella arrivata più lontano
  int passo, male, fermo, prove, di_fila, chiesti, resto0; double primo_, lontano, ferma_t; long fatti, max_; bool trovato; std::vector<V2> punti; double L, G;
#ifdef JOI_DIAGNOSI
  std::vector<std::array<double, 3>> orma; int ieri = 0, da = 0; bool detto = false;
#endif
  double u() { caso += 0x9E3779B97F4A7C15ull; unsigned long long x = caso; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull; x = (x ^ (x >> 27)) * 0x94D049BB133111EBull; x ^= x >> 31; return (x >> 11) * (1. / 9007199254740992.); }
  double n() { double a = u(), b = u(); return sqrt(-2 * log(a + 1e-300)) * cos(2 * M_PI * b); }
  void punto(std::vector<Nodo>& v) { v.push_back(Nodo{passo, std::vector<char>(joi_istantanea(s, NULL)), *pm}); joi_istantanea(s, v.back().mot.data()); }
  void torna(const Nodo& q) { joi_ripristina(s, q.mot.data()); *pm = q.pm; passo = q.passo; male = fermo = 0; }
  bool sceglie() const { return pm->tf >= pm->fase_T - 1e-9 && pm->fase == JF_PASSO; }      // al prossimo istante comincia un altro passo
  // 1 va, 2 è arrivata in fondo al tratto e sta ferma, 0 cade
  int avanti() {
    int r = joi_passo(s); passo++; fatti++;
#ifdef JOI_DIAGNOSI
    orma.resize(passo - 1); { const double* q = joi_dati(s)->qpos; orma.push_back({q[0], q[1], q[2]}); }
#endif
    if (!r) return 0; double e = sqrt(pm->xe.x * pm->xe.x + pm->xe.y * pm->xe.y), a = pm->com[2] - pm->cro;
    if (pm->urgente || e > .22 || a < -.16) return 0; if (e > .11 || a < -.09) { if (++male > 12) return 0; } else male = 0;
    if (pm->fase == JF_FERMA && pm->coda.empty() && !pm->vai) { if (e < .03) fermo++; if (fermo > 60) return 2; } return 1; }
  static JoiPmc::Variante varia(JoiStrada& r, const JoiPmc::Variante& v0) { static const double S[7] = {.03, .04, .35, .35, .02, .015, .06}, K[3] = {.4, 1, 1.8}; JoiPmc::Variante v = v0; double k = K[(int)(r.u() * 3)], p = .25 + .5 * r.u(); bool capo = r.u() < .5; for (int i = 0; i < 7; i++) { if (capo) v.v[i] = 0; if (r.u() < p) v.v[i] += k * S[i] * r.n(); } v.v[2] = lim(v.v[2], -1.3, .5); v.v[3] = lim(v.v[3], -1.3, .6); v.v[0] = lim(v.v[0], -.08, .08); v.v[1] = lim(v.v[1], -.10, .10); return v; }
  // una prova: da uno degli ultimi passi prima della caduta più lontana, con quel passo (e a volte i seguenti) cambiato; più prove vanno male, più si torna indietro
  void prova() {
    prove++; di_fila++; int n_ = (int)buona.size(), indietro = (int)(u() * u() * (1.99 + di_fila / 5.)), i = n_ - 1 - indietro; if (i < 0) i = 0;
    via.assign(buona.begin(), buona.begin() + i + 1); torna(via.back());
#ifdef JOI_DIAGNOSI
    da = passo;
#endif
    std::vector<JoiPmc::Variante>& V = pm->varianti; int j = pm->iv; V.resize(j + 1 + (u() < .3)); for (int z = j; z < (int)V.size(); z++) V[z] = varia(*this, z < (int)buona.back().pm.varianti.size() ? buona.back().pm.varianti[z] : JoiPmc::Variante{}); via.back().pm.varianti = V; }
};
#ifdef JOI_DIAGNOSI
extern "C" void js_confronta(JoiStrada* r, int nuovo) { if (nuovo) { r->ieri = 0; r->detto = false; return; } const double* q = joi_dati(r->s)->qpos; if (r->ieri < (int)r->orma.size()) { const auto& o = r->orma[r->ieri++]; double e = fabs(q[0] - o[0]) + fabs(q[1] - o[1]) + fabs(q[2] - o[2]); if (e > 0 && r->ieri > r->da && !r->detto) { r->detto = true; printf("\n  DIVERSO dopo %d, al passo %d di %d: %.2e (fase %d tf %.2f iv %d)\n", r->da, r->ieri, (int)r->orma.size(), e, r->pm->fase, r->pm->tf, r->pm->iv); } } }
#endif
extern "C" {
JoiStrada* js_crea(JoiPmc* pm) { JoiStrada* r = new JoiStrada(); r->pm = pm; r->s = pm->s; r->prove = 0; r->fatti = 0; return r; }
void js_libera(JoiStrada* r) { delete r; }
int js_inizia(JoiStrada* r, int n, const double* punti, double lungo, double gira_, int passi, unsigned seme, double secondi) {
  if (n < 1) return 0; JoiPmc* x = r->pm; x->varianti.clear(); x->iv = 0; x->ora = JoiPmc::Variante{}; x->seguito.clear(); for (int i = 1; i < n; i++) x->seguito.push_back({punti[2 * i], punti[2 * i + 1]}); x->resto = passi;
  r->punti.clear(); for (int i = 0; i < n; i++) r->punti.push_back({punti[2 * i], punti[2 * i + 1]}); r->L = lungo; r->G = gira_; r->chiesti = passi;
  if (!jp_vai(x, punti[0], punti[1], lungo, gira_)) { x->seguito.clear(); x->resto = 1 << 30; return 0; }
  r->caso = seme * 0x9E3779B97F4A7C15ull + 1; r->passo = r->male = r->fermo = r->prove = r->di_fila = 0; r->primo_ = 0; r->lontano = -1; r->fatti = 0; r->max_ = (long)(secondi * 100); r->trovato = false; r->via.clear(); r->buona.clear(); r->punto(r->via); r->prove = 1; return 1; }
void js_annulla(JoiStrada* r) { if (r->via.empty() && r->buona.empty()) return; JoiPmc* x = r->pm; JoiStrada::Nodo z = !r->buona.empty() ? r->buona[0] : r->via[0]; r->torna(z); x->varianti.clear(); x->vai = false; x->coda.clear(); x->seguito.clear(); x->resto = 1 << 30; r->via.clear(); r->buona.clear(); }
int js_giro(JoiStrada* r, int passi) {
  JoiPmc* x = r->pm; if (r->trovato) return 1;
  for (int k = 0; k < passi; k++) {
    if (r->sceglie()) r->punto(r->via); int e = r->avanti();
    if (e == 1 && r->fatti < r->max_) continue;
    if (e == 2) { std::vector<JoiPmc::Variante> V = x->varianti; JoiStrada::Nodo z = r->via[0]; r->buona.assign(1, z); r->buona[0].pm.varianti = V; r->torna(r->buona[0]); r->via.clear(); r->trovato = true; return 1; }
    if (r->prove == 1) r->primo_ = r->passo * .01;
    if (r->fatti >= r->max_ || r->di_fila > 60) {      // non c'è riuscita: un tratto più corto, poi si arrende
      js_annulla(r); return -1; }
    if (r->passo * .01 > r->lontano + .25) { if (r->lontano >= 0) r->di_fila = r->di_fila > 8 && r->passo * .01 < r->lontano + 1 ? r->di_fila - 4 : 0; r->lontano = r->passo * .01; r->buona.swap(r->via); r->buona.back().pm.varianti.resize(fmax(r->buona.back().pm.varianti.size(), x->varianti.size())); }
    r->prova();
  } return 0; }
void js_passo(JoiStrada* r) { if (r->sceglie()) { std::vector<char> b(joi_istantanea(r->s, NULL)); joi_istantanea(r->s, b.data()); } }
int js_resta(const JoiStrada* r, double* p) { const JoiPmc* x = r->pm; if (x->seguito.empty() && hypot(x->dove.x - x->com[0], x->dove.y - x->com[1]) < .15) return 0; int n = 0; p[0] = x->dove.x; p[1] = x->dove.y; n = 1; for (const V2& q : x->seguito) { p[2 * n] = q.x; p[2 * n + 1] = q.y; n++; } return n; }
void js_conti(const JoiStrada* r, double* u) { int c = 0; const JoiPmc* x = r->pm; for (const auto& v : x->varianti) { double z = 0; for (double a : v.v) z += fabs(a); c += z > 0; } u[0] = r->fatti * .01; u[1] = r->prove; u[2] = (double)x->coda.size(); u[3] = c; u[4] = r->primo_; u[5] = (double)x->seguito.size(); }
}
