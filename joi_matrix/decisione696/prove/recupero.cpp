// Joi 6.9.6 — recupero dei parametri e dei modelli: si simulano persone con parametri noti e si ritrovano dai soli dati (come le figure supplementari dell'articolo).  Uso: recupero <esperimento 1|4> <persone> <parte> <parti>   GPL-3.0.
#include "../cpp/adatta.hpp"
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace joi;
int main(int, char** v) { int e = atoi(v[1]), N = atoi(v[2]), pa = atoi(v[3]), pp = atoi(v[4]); for (int s = 0; s < N; s++) if (s % pp == pa) { std::mt19937_64 r(s * 7 + e); Sorte c; c.seme(s * 13 + e); auto U = [&](double m, double d, double lo) { std::normal_distribution<double> G(m, d); double x; do x = G(r); while (x < lo); return x; };
    Parametri p; if (e == 1) p = {U(.13, .06, .03), U(2.14, .26, .5), U(.11, .04, .03), U(2.46, .59, .5), U(2.25, .78, .3), U(.36, .79, -9)}; else p = {U(.10, .04, .02), U(1.6, .33, .5), U(.07, .05, .03), U(1.14, .22, .2), U(1.6, .36, .3), U(.15, .26, -9)};
    std::vector<std::vector<double>> R = e == 1 ? std::vector<std::vector<double>>{{.8, .2}, {.7, .3}, {.65, .35}, {.6, .4}} : std::vector<std::vector<double>>{{.8, .25, .25}, {.7, .15, .15}, {.7, .3, .3}, {.6, .2, .2}}; int bl = e == 1 ? 1 : 3, per = e == 1 ? 52 : 36; std::vector<Prova> D;
    for (int b = 0; b < bl; b++) { RLARD M(R[0].size(), 4); M.p = p; std::vector<int> O, L; for (int k = 0; k < 4 * per; k++) O.push_back(k % 4); std::shuffle(O.begin(), O.end(), r); for (size_t i = 0; i < R[0].size(); i++) L.push_back(i); for (int w : O) { M.g.prepara(M.q(w), L, p); auto z = M.g.corri(c, M.q(w)); double y = c.u() < R[w][z.scelta]; M.impara(w, z.scelta, y); D.push_back({w, z.scelta, z.tempo, y, b, (int)R[w].size()}); } }
    printf("%d %.4f %.4f %.4f %.4f %.4f %.4f", s, p.alfa, p.a, p.t0, p.V0, p.wd, p.ws); double x[6]; for (Variante q : {ARD, LARD, RD, DDM}) { if (e == 4 && q == DDM) continue; double L = massimo(D, q, x, c, e == 1 ? 220 : 120); if (q == ARD) { auto z = da(x, q); printf(" %.4f %.4f %.4f %.4f %.4f %.4f", z.alfa, z.a, z.t0, z.V0, z.wd, z.ws); } printf(" %.2f", -2 * L + quanti(q) * std::log((double)D.size())); } puts(""); fflush(stdout); } }
