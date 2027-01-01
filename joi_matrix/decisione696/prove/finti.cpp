// Joi 6.9.6 — persone finte con i parametri della tabella 1 (esperimento 1), per provare gerarchico.cpp.  Uso: finti <persone> <seme> <dati.csv> <veri.csv>   GPL-3.0.
#include "../cpp/adatta.hpp"
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace joi;
int main(int, char** v) { int N = atoi(v[1]); std::mt19937_64 r(atoi(v[2])); Sorte c; c.seme(atoi(v[2])); FILE *f = fopen(v[3], "w"), *g = fopen(v[4], "w"); auto U = [&](double m, double d, double lo) { std::normal_distribution<double> G(m, d); double x; do x = G(r); while (x < lo); return x; };
  for (int s = 0; s < N; s++) { Parametri p{Phi(U(-1.25, .5, -9)), U(2.14, .26, .5), U(.11, .04, .03), U(2.46, .59, .3), U(2.25, .78, .1), U(.36, .79, -9)}; fprintf(g, "%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n", s, p.alfa, p.a, p.t0, p.V0, p.wd, p.ws); RLARD M(2, 4); M.p = p; double pr[4] = {.8, .7, .65, .6}; std::vector<int> O; for (int k = 0; k < 208; k++) O.push_back(k % 4); std::shuffle(O.begin(), O.end(), r); for (int w : O) { M.g.prepara(M.q(w), {0, 1}, p); auto z = M.g.corri(c, M.q(w)); double y = c.u() < (z.scelta ? 1 - pr[w] : pr[w]); M.impara(w, z.scelta, y); fprintf(f, "%d,0,%d,%d,%.5f,%g,2\n", s, w, z.scelta, z.tempo, y); } } fclose(f); fclose(g); }
