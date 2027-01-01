// Quando prendere l'iniziativa: agente CTCS-HRRL contro caso, ritmo fisso e «mai», su persone simulate mai viste. Uso: iniziativa_prova <seme> <passi> [pesi.bin]     GPL-3.0.
#include "../cpp/iniziativa.hpp"
#include <cstdio>
#include <cstdlib>
using namespace joi;
struct Conti { double sp = 0, dom[2] = {0, 0}, n = 0; int tn[2] = {0, 0}, pens = 0; };
template <class F> Conti gira(F politica, uint64_t seme, int persone, bool dura) { Caso c; c.seme(seme); Conti R; for (int p = 0; p < persone; p++) { Persona U(c, dura); Iniziativa I; bool pens = false; int g = U.risp > .5f; for (int t = 0; t < 40; t++) { if (!pens && c.u() < .08f) pens = true; I.passo(U.turno(I.ultima, I.z[9], pens)); if (I.ultima == 2) pens = false; float s = 0; for (int i = 0; i < 4; i++) s += I.z[i] * I.z[i]; R.sp += std::sqrt(s); R.n++; bool lib = c.u() < .65f; uint32_t m = 1 | (lib ? 2 : 0) | (lib && pens ? 4 : 0); int a = politica(I.z, m, t, c); I.ultima = a; R.tn[g]++; if (a == 1) R.dom[g]++; if (a == 2) R.pens++; } } R.sp /= R.n; return R; }
int main(int n, char** v) {
  uint64_t seme = atoi(v[1]); int N = atoi(v[2]), H = getenv("H") ? atoi(getenv("H")) : 32; CTCS A(4, 6, 3, H, seme); A.intero = false; A.drop = getenv("DROP") ? atof(getenv("DROP")) : .1f; A.gamma = getenv("GAMMA") ? atof(getenv("GAMMA")) : .9f; A.lrJ = A.lrF = getenv("LR") ? atof(getenv("LR")) : 1e-3f; Caso c; c.seme(seme + 1000);
  int k = 0; while (k < N) { Persona U(c); Iniziativa I; bool pens = false; float z0[10]; int a0 = -1; for (int t = 0; t < 40 && k < N; t++, k++) { if (!pens && c.u() < .08f) pens = true; I.passo(U.turno(I.ultima, I.z[9], pens)); if (I.ultima == 2) pens = false; if (a0 >= 0) A.impara(z0, a0, I.z); A.eps = .3f; { bool lib = c.u() < .65f; a0 = A.scegli(I.z, 1 | (lib ? 2 : 0) | (lib && pens ? 4 : 0)); } std::memcpy(z0, I.z, sizeof z0); I.ultima = a0; } if (k > N * 3 / 4) A.lrJ = A.lrF = 2e-4f; }
  A.eps = 0; auto dico = [](const char* s, const Conti& R) { printf("  %-22s spinta %.3f; domande ogni 10 turni: a chi risponde %.2f, a chi non risponde %.2f; pensieri %d\n", s, R.sp, 10 * R.dom[1] / R.tn[1], 10 * R.dom[0] / R.tn[0], R.pens); };
  for (int d = 0; d < 2; d++) { printf("seme %d, persone %s\n", (int)seme, d ? "mai viste e di un tipo piu' vario" : "mai viste"); uint64_t s = (getenv("GENTE") ? atoi(getenv("GENTE")) : 777) + d;
    dico("CTCS-HRRL", gira([&](float* z, uint32_t m, int, Caso&) { return A.scegli(z, m); }, s, 300, d)); dico("caso", gira([&](float*, uint32_t m, int, Caso& q) { int a; do a = q.fra(3); while (!(m >> a & 1)); return a; }, s, 300, d));
    for (int r : {3, 5, 8}) { char b[40]; sprintf(b, "ogni %d turni", r); dico(b, gira([&](float*, uint32_t m, int t, Caso&) { return t % r == r - 1 ? (m & 4 ? 2 : m & 2 ? 1 : 0) : 0; }, s, 300, d)); } dico("mai", gira([&](float*, uint32_t, int, Caso&) { return 0; }, s, 300, d)); }
  if (n > 3) { FILE* f = fopen(v[3], "wb"); for (auto* R : {&A.F, &A.J}) for (float x : R->P) { int16_t q = (int16_t)std::lround(std::max(-7.99f, std::min(7.99f, x)) * 4096); fwrite(&q, 2, 1, f); } fclose(f); printf("pesi: %zu numeri\n", A.F.P.size() + A.J.P.size()); }
}
