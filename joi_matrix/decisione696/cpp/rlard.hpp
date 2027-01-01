// Joi 6.9.6 — rlard.hpp: RL-ARD, Reinforcement Learning – Advantage Racing Diffusion. GPL-3.0.
// Miletić, Boag, Trutti, Stevenson, Forstmann, Heathcote (2021), «A new model of decision processing in instrumental learning tasks», eLife 10:e63055 (CC BY).
// Riscritto dalle equazioni dell'articolo, non dal codice degli autori.
//   Eq. 1   Q[i] += α (r - Q[i])                                   solo per l'opzione scelta
//   Eq. 4   dx_ij = [V0 + wd (Q_i - Q_j) + ws (Q_i + Q_j)] dt + s W       un accumulatore per ogni coppia ordinata; soglia a, nessun limite in basso
//   Eq. 7   con piu' di due opzioni vince la prima che ha portato alla soglia TUTTI i suoi accumulatori (Win-All); il tempo e' quello del piu' lento
//   tempo di risposta = t0 + tempo della gara; il tempo di primo passaggio di un accumulatore ha la distribuzione di Wald (gaussiana inversa)
// Le varianti dell'articolo: RD (Eq. 3: V0 + w Q_i), lARD (ws = 0), soft-max (Eq. 5-6), DDM (Eq. 2, due soglie ±a, partenza a meta').
#pragma once
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <limits>
namespace joi {
constexpr double INFINITO = std::numeric_limits<double>::infinity();
struct Sorte { uint64_t s = 0x9E3779B97F4A7C15ull; double g = 0; bool ha = false;      // splitmix64: 53 bit
  void seme(uint64_t x) { s = x * 0xBF58476D1CE4E5B9ull + 0x94D049BB133111EBull; ha = false; }
  uint64_t n() { uint64_t z = (s += 0x9E3779B97F4A7C15ull); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); }
  double u() { return ((n() >> 11) + .5) * (1.0 / 9007199254740992.0); }
  double normale() { if (ha) { ha = false; return g; } double r = std::sqrt(-2 * std::log(u())), t = 6.283185307179586 * u(); g = r * std::sin(t); ha = true; return r * std::cos(t); } };
/** ln Φ(x), anche molto lontano nella coda */
inline double lnPhi(double x) { if (x > -30) return std::log(.5 * std::erfc(-x * M_SQRT1_2)); double q = 1 / (x * x); return -.5 * x * x - std::log(-x) - .9189385332046727 + std::log1p(-q + 3 * q * q - 15 * q * q * q); }
/** tempo di primo passaggio alla soglia a con deriva v e rumore s. Con v <= 0 la soglia si puo' non raggiungere mai: la ripartizione resta sotto 1 */
struct Wald {
  static double pdf(double t, double v, double a, double s = 1) { if (t <= 0) return 0; double e = a - v * t; return a / (s * std::sqrt(6.283185307179586 * t * t * t)) * std::exp(-e * e / (2 * s * s * t)); }
  static double cdf(double t, double v, double a, double s = 1) { if (t <= 0) return 0; double q = s * std::sqrt(t); return std::min(1.0, .5 * std::erfc((a - v * t) / q * M_SQRT1_2) + std::exp(2 * v * a / (s * s) + lnPhi((-v * t - a) / q))); }
  static double estrai(double v, double a, double s, Sorte& c) {      // Michael, Schucany, Haas 1976
    if (v < 0 && c.u() > std::exp(2 * v * a / (s * s))) return INFINITO; double y = c.normale(); y *= y; double l = a * a / (s * s); if (std::fabs(v) < 1e-9) return l / y;
    double m = a / std::fabs(v), k = m * y / (2 * l), x = m * (1 + k - std::sqrt(k * k + 2 * k)); return c.u() <= m / (m + x) ? x : m * m / x; }
};
enum Variante { ARD = 0, LARD = 1, RD = 2, SOFTMAX = 3, DDM = 4 };
struct Parametri { double alfa = .13, a = 2.14, t0 = .11, V0 = 2.46, wd = 2.25, ws = .36, s = 1, scadenza = INFINITO, beta = 2.82; };      // tabella 1, esperimento 1
struct Esito { int scelta = -1; double tempo = 0; bool scaduta = false; };
/** una scelta fra le opzioni in L (indici), con i valori Q. Le derive restano in V (per farle vedere) */
struct Gara {
  int n = 0; std::vector<int> L; std::vector<double> V;      // V[i*n+j]: deriva dell'accumulatore «i meglio di j»; nella RD c'e' solo i*n+i
  Variante che = ARD; Parametri p;
  void prepara(const double* Q, const std::vector<int>& quali, const Parametri& q, Variante c = ARD) { L = quali; n = L.size(); p = q; che = c; V.assign(size_t(n) * n, 0); double ws = c == LARD ? 0 : p.ws;
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { double a = Q[L[i]], b = Q[L[j]]; if (c == RD) { if (i == j) V[i * n + j] = p.V0 + p.wd * a; } else if (i != j) V[i * n + j] = c == DDM ? p.wd * (a - b) : p.V0 + p.wd * (a - b) + ws * (a + b); } if (n == 1) V[0] = p.V0 + ws * Q[L[0]]; }
  bool usa(int i, int j) const { return che == RD || n == 1 ? i == j : i != j; }
  /** la gara: tempi di arrivo estratti in modo esatto, senza discretizzare il tempo */
  Esito corri(Sorte& c, const double* Q) const {
    Esito e; double b = INFINITO; for (int i = 0; i < n; i++) { double t = 0; for (int j = 0; j < n; j++) if (usa(i, j)) { t = std::max(t, Wald::estrai(V[i * n + j], p.a, p.s, c)); if (t >= b) break; } if (t < b) b = t, e.scelta = i; }
    if (e.scelta < 0 || b + p.t0 > p.scadenza) { e.scaduta = true; e.scelta = 0; for (int i = 1; i < n; i++) if (Q[L[i]] > Q[L[e.scelta]]) e.scelta = i; b = std::isinf(p.scadenza) ? 0 : p.scadenza - p.t0; }      // scaduto il tempo: si prende il valore piu' alto
    e.scelta = L[e.scelta]; e.tempo = p.t0 + b; return e; }
  /** densita' di «vince i al tempo t» (senza t0): p. 26 dell'articolo; con n = 2 e' f1(t) (1 - F2(t)) */
  double densita(int i, double t) const {
    if (t <= 0) return 0; double f = 0, tutti = 1; std::vector<double> F(n, 1); for (int j = 0; j < n; j++) if (usa(i, j)) F[j] = Wald::cdf(t, V[i * n + j], p.a, p.s), tutti *= F[j];
    for (int j = 0; j < n; j++) if (usa(i, j)) { double k = 1; if (F[j] > 1e-300) k = tutti / F[j]; else for (int h = 0; h < n; h++) if (h != j && usa(i, h)) k *= F[h]; f += Wald::pdf(t, V[i * n + j], p.a, p.s) * k; }
    if (f <= 0) return 0; for (int k = 0; k < n; k++) if (k != i) { double c = 1; for (int h = 0; h < n; h++) if (usa(k, h)) c *= Wald::cdf(t, V[k * n + h], p.a, p.s); f *= 1 - c; } return f; }
  /** probabilita' di ogni opzione e tempo medio: integrale in ln t (Simpson) */
  double probabilita(double* P, int passi = 160) const {
    double l0 = std::log(p.a * p.a / (p.s * p.s) * 2e-3), l1 = std::log(60.0), h = (l1 - l0) / passi, m = 0, tot = 0; std::fill(P, P + n, 0.0);
    for (int k = 0; k <= passi; k++) { double t = std::exp(l0 + h * k), w = (k == 0 || k == passi ? 1 : k & 1 ? 4 : 2) * h / 3 * t; for (int i = 0; i < n; i++) { double d = densita(i, t) * w; P[i] += d; tot += d; m += d * t; } } for (int i = 0; i < n; i++) P[i] /= tot; return p.t0 + m / tot; }
};
inline void softmax(const double* Q, const std::vector<int>& L, double beta, double* P) { double m = -INFINITO, t = 0; for (int i : L) m = std::max(m, Q[i]); for (size_t i = 0; i < L.size(); i++) t += P[i] = std::exp(beta * (Q[L[i]] - m)); for (size_t i = 0; i < L.size(); i++) P[i] /= t; }
/** densita' del DDM: soglia di sopra (+a) al tempo t, partenza a meta', serie per tempi brevi o lunghi (Navarro e Fuss 2009). Distanza fra le soglie 2a */
inline double ddm(double t, double v, double a, double s = 1) {
  if (t <= 0) return 0; double A = 2 * a / s, u = v / s, q = t / (A * A), f = 0, w = .5; if (q < .25) { for (int k = -5; k <= 5; k++) f += (w + 2 * k) * std::exp(-(w + 2 * k) * (w + 2 * k) / (2 * q)); f /= std::sqrt(6.283185307179586 * q * q * q); } else { for (int k = 1; k <= 12; k++) f += k * std::exp(-k * k * M_PI * M_PI * q / 2) * std::sin(k * M_PI * w); f *= M_PI; }
  return std::max(0.0, f) * std::exp(u * A * w - u * u * t / 2) / (A * A); }      // u positivo spinge verso +a
/** chi sceglie: valori Q per contesto e opzione, imparati con la regola delta */
struct RLARD {
  int nOpz, nCont; Parametri p; std::vector<double> Q; std::vector<int> prove; Gara g; double errore = 0;
  RLARD(int opz, int cont) : nOpz(opz), nCont(cont), Q(size_t(opz) * cont, 0.0), prove(size_t(opz) * cont, 0) {}
  double* q(int c) { return Q.data() + size_t(c) * nOpz; }
  double impara(int c, int i, double r) { double& x = q(c)[i]; errore = r - x; x += p.alfa * errore; prove[size_t(c) * nOpz + i]++; return errore; }      // Eq. 1
};
}
