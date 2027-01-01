// Joi 6.9.6 — previsione cieca: la gara con i parametri usati in Joi (tabella 1, esperimento 1, media e scarto fra persone) contro 28 persone vere di un altro studio (dati HDDM). Nessun parametro adattato a loro. GPL-3.0.
// Uso: cieca_hddm <hddm.csv>      stampa risposte giuste e tempi per coppia e per terzi della prova
#include "../cpp/adatta.hpp"
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
#include <algorithm>
using namespace joi;
struct R { int c, s; double t, y; };
static double med(std::vector<double> v) { if (v.empty()) return 0; std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end()); return v[v.size() / 2]; }
struct Conto { std::vector<double> g[3][3], t[3][3]; void metti(const std::vector<R>& P) { int n[3] = {0, 0, 0}, k[3] = {0, 0, 0}; for (auto& r : P) n[r.c]++; for (auto& r : P) { int b = std::min(2, 3 * k[r.c]++ / std::max(1, n[r.c])); g[r.c][b].push_back(r.s == 0); t[r.c][b].push_back(r.t); } }
  void stampa(const char* n) { const char* C[] = {"80/20", "70/30", "60/40"}; printf("%-28s", n); for (int c = 0; c < 3; c++) { printf(" | %s", C[c]); for (int b = 0; b < 3; b++) { double m = 0; for (double x : g[c][b]) m += x; printf(" %.3f", m / g[c][b].size()); } printf(" ; %.2f %.2f %.2f s", med(t[c][0]), med(t[c][1]), med(t[c][2])); } puts(""); } };
int main(int, char** v) { std::map<int, std::vector<R>> D; FILE* f = fopen(v[1], "r"); char b[200]; while (fgets(b, 200, f)) { int p, bl, c, s, o; double t, y; if (sscanf(b, "%d,%d,%d,%d,%lf,%lf,%d", &p, &bl, &c, &s, &t, &y, &o) == 7) D[p].push_back({c, s, t, y}); } fclose(f);
  Conto H; for (auto& d : D) H.metti(d.second); H.stampa("persone vere"); std::mt19937_64 r(1); Sorte q; q.seme(1); const double pr[3] = {.8, .7, .6}; auto U = [&](double m, double s, double lo) { std::normal_distribution<double> G(m, s); double x; do x = G(r); while (x < lo); return x; };
  for (int come = 0; come < 2; come++) { Conto S; for (int giro = 0; giro < 200; giro++) for (auto& d : D) { Parametri p = come ? Parametri{std::min(.9, U(.13, .11, .005)), U(2.14, .26, .5), U(.11, .04, .03), U(2.46, .59, .3), U(2.25, .78, .1), U(.36, .79, -9)} : Parametri{.13, 2.14, .11, 2.46, 2.25, .36}; RLARD M(2, 3); M.p = p; std::vector<R> P; for (auto& x : d.second) { M.g.prepara(M.q(x.c), {0, 1}, p); auto z = M.g.corri(q, M.q(x.c)); double y = q.u() < (z.scelta ? 1 - pr[x.c] : pr[x.c]); M.impara(x.c, z.scelta, y); P.push_back({x.c, z.scelta, z.tempo, y}); } S.metti(P); } S.stampa(come ? "Joi, persone diverse" : "Joi, parametri medi"); } }
