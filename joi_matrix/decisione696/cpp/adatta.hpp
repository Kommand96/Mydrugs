// Joi 6.9.6 — adatta.hpp: dai dati (contesto, scelta, tempo, premio) ai parametri di RL-ARD e delle varianti. Solo per le prove, non va nella pagina. GPL-3.0.
// Massimo a posteriori con le distribuzioni a priori (vaghe) dell'articolo, pp. 22-23, cercato con l'evoluzione differenziale (Storn e Price). Gli autori stimano invece l'intera distribuzione con un modello gerarchico (DE-MCMC).
#pragma once
#include "rlard.hpp"
namespace joi {
struct Prova { int cont, scelta; double tempo, premio; int blocco; int nOpz; int cond = 0; };
/** parametri in ordine: alfa (scala probit), a, t0, V0, w o wd, ws */
inline double Phi(double x) { return .5 * std::erfc(-x * M_SQRT1_2); }
inline Parametri da(const double* x, Variante v) { Parametri p; p.alfa = Phi(x[0]); p.a = x[1]; p.t0 = x[2]; p.V0 = v == DDM ? 0 : x[3]; p.wd = v == DDM ? x[3] : x[4]; p.ws = v == ARD ? x[5] : 0; return p; }
inline int quanti(Variante v) { return v == ARD ? 6 : v == DDM ? 4 : 5; }
inline double lnVero(const std::vector<Prova>& D, const Parametri& p, Variante v, std::vector<double>* punti = nullptr) {
  int nc = 0, no = 0; for (auto& d : D) nc = std::max(nc, d.cont + 1), no = std::max(no, d.nOpz); std::vector<double> Q(size_t(nc) * no, 0.0); int bl = -1; double L = 0; Gara g; std::vector<int> K;
  for (auto& d : D) { if (d.blocco != bl) std::fill(Q.begin(), Q.end(), 0.0), bl = d.blocco; double* q = &Q[size_t(d.cont) * no]; double t = d.tempo - p.t0, f = 0; if (t > 0) {
      if (v == DDM) f = ddm(t, p.wd * (q[d.scelta] - q[1 - d.scelta]), p.a);
      else if (d.nOpz == 2) { double a = q[d.scelta], b = q[1 - d.scelta], v1 = v == RD ? p.V0 + p.wd * a : p.V0 + p.wd * (a - b) + p.ws * (a + b), v2 = v == RD ? p.V0 + p.wd * b : p.V0 + p.wd * (b - a) + p.ws * (a + b); f = Wald::pdf(t, v1, p.a) * (1 - Wald::cdf(t, v2, p.a)); }
      else { K.clear(); for (int i = 0; i < d.nOpz; i++) K.push_back(i); g.prepara(q, K, p, v); f = g.densita(d.scelta, t); } }
    double l = std::log(std::max(f, 1e-10)); L += l; if (punti) punti->push_back(l); q[d.scelta] += p.alfa * (d.premio - q[d.scelta]); } return L; }
inline double lnPriori(const double* x, Variante v) { auto N = [](double x, double m, double s) { double z = (x - m) / s; return -.5 * z * z; }; if (x[1] <= .05 || x[2] < .025 || x[2] > 1) return -1e18; double L = N(x[0], -1.6, 5) + N(x[1], 3, 5) + N(x[2], .3, .5); if (v == DDM) return x[3] < 0 ? -1e18 : L + N(x[3], 2, 5); if (x[3] < 0 || x[4] < 0) return -1e18; L += N(x[3], 2, 5) + N(x[4], 9, 5); if (v == ARD) L += N(x[5], 0, 3); return L; }
inline double massimo(const std::vector<Prova>& D, Variante v, double* meglio, Sorte& c, int gen = 220) {
  int n = quanti(v), P = 7 * n; static const double lo[6] = {-3, .5, .03, 0, .1, -1.5}, hi[6] = {1, 4, .4, 5, 7, 2.5}, dl[4] = {-3, .4, .03, .1}, dh[4] = {1, 3, .5, 9}; std::vector<double> X(P * n), F(P), y(n); auto val = [&](const double* x) { double p = lnPriori(x, v); return p < -1e17 ? p : p + lnVero(D, da(x, v), v); };
  for (int i = 0; i < P; i++) { for (int j = 0; j < n; j++) { double a = v == DDM ? dl[j] : lo[j], b = v == DDM ? dh[j] : hi[j]; X[i * n + j] = a + (b - a) * c.u(); } F[i] = val(&X[i * n]); }
  for (int g = 0; g < gen; g++) { int b = std::max_element(F.begin(), F.end()) - F.begin(); for (int i = 0; i < P; i++) { int r1 = c.u() * P, r2 = c.u() * P, k = c.u() * n; double f = .5 + .4 * c.u(); bool ver = c.u() < .5; for (int j = 0; j < n; j++) { double z = X[i * n + j]; y[j] = j == k || c.u() < .9 ? z + (ver ? f * (X[b * n + j] - z) : 0) + f * (X[r1 * n + j] - X[r2 * n + j]) : z; } double q = val(y.data()); if (q >= F[i]) F[i] = q, std::copy(y.begin(), y.end(), &X[i * n]); } }
  int b = std::max_element(F.begin(), F.end()) - F.begin(); std::copy(&X[b * n], &X[b * n] + n, meglio); return lnVero(D, da(meglio, v), v); }
}
