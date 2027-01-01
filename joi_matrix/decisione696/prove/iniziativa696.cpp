// Joi 6.9.6 — iniziativa in chat: la scelta di oggi (agente CTCS-HRRL, punteggio migliore, 5 % a caso) contro RL-ARD, su persone simulate.  GPL-3.0.
// Uso: iniziativa696 <pesi iniziativa.bin> <seme gente> <persone> <turni> [K alfa a V0 wd ws]       Tre popolazioni: come quella dell'addestramento; con gusti (gradisce solo le domande o solo i pensieri); con gusti che si invertono a meta'.
#include "../../risposte694/cpp/iniziativa.hpp"
#include "../cpp/rlard.hpp"
#include <cstdio>
#include <cstdlib>
#include <memory>
using namespace joi;
struct Conti { double sp = 0, n = 0, sp2 = 0, n2 = 0; int prop = 0, ign = 0, prop2 = 0, ign2 = 0, dom = 0, pen = 0; double t = 0; };
int main(int n, char** v) {
  std::vector<int16_t> W; { FILE* f = fopen(v[1], "rb"); int16_t x; while (fread(&x, 2, 1, f) == 1) W.push_back(x); fclose(f); } uint64_t seme = atoi(v[2]); int gente = atoi(v[3]), T = atoi(v[4]); auto opz = [&](int i, double d) { return n > i ? atof(v[i]) : d; }; double K = opz(5, 1); Parametri P; P.alfa = opz(6, .13); P.a = opz(7, 2.14); P.V0 = opz(8, 2.46); P.wd = opz(9, 2.25); P.ws = opz(10, .36);
  const char* NP[] = {"come nell'addestramento", "con gusti", "gusti che si invertono"}, * NM[] = {"oggi", "gara, senza imparare Q", "RL-ARD", "regola delta senza gara"};
  for (int pop = 0; pop < 3; pop++) for (int m = 0; m < 4; m++) { Conti R; for (int g = 0; g < gente; g++) {
      Caso c; c.seme(seme * 100003 + g); Persona U(c); Iniziativa I; float r1 = U.risp, r2 = U.risp; if (pop) { r1 = .75f + .2f * c.u(); r2 = .02f + .15f * c.u(); if (c.u() < .5f) std::swap(r1, r2); } bool pens = false; Caso scelte; scelte.seme(seme * 7 + g * 31 + 1); Sorte s; s.seme(seme * 9176 + g);
      CTCS A(4, 6, 3, 64, 5); { size_t i = 0; for (auto* q : {&A.F, &A.J}) for (float& x : q->P) x = W[i++] / 4096.f; } A.gamma = .9f; A.lrF = A.lrJ = 5e-4f; A.drop = 0; A.eps = m == 0 ? .05f : 0; A.caso = scelte; RLARD M(3, 1); M.p = P; float z0[10], pt[3]; int a0 = -1; double d0 = 0, J0 = 0, att = 0;
      for (int t = 0; t < T; t++) { if (pop == 2 && t == T / 2) std::swap(r1, r2); if (!pens && c.u() < .08f) pens = true; U.risp = I.ultima == 2 ? r2 : r1; int ua = I.ultima; Segnali S = U.turno(I.ultima, I.z[9], pens); I.passo(S); if (ua == 2) pens = false; if (a0 >= 0) A.impara(z0, a0, I.z);
        double d = A.spinta(I.z); if (a0 >= 0 && m >= 2) M.impara(0, a0, .5 + (d0 - (d + A.valore(I.z, nullptr, nullptr, nullptr) - J0)) / K - att); R.sp += d; R.n++; if (t >= T / 2) R.sp2 += d, R.n2++; if (ua) { bool ig = S.risposta < 0; R.prop++; R.ign += ig; if (t >= T / 2) R.prop2++, R.ign2 += ig; }
        bool lib = c.u() < .65f; uint32_t am = 1 | (lib ? 2 : 0) | (lib && pens ? 4 : 0); int a = A.scegli(I.z, am, pt); double val[3], q[3]; for (int i = 0; i < 3; i++) val[i] = .5 + (d - pt[i]) / K, q[i] = val[i] + M.q(0)[i];
        if (m) { std::vector<int> L; for (int i = 0; i < 3; i++) if (am >> i & 1) L.push_back(i); if (m == 3) { a = 0; for (int i : L) if (q[i] > q[a]) a = i; } else { M.g.prepara(q, L, P); auto e = M.g.corri(s, q); a = e.scelta; R.t += e.tempo; } } J0 = A.valore(I.z, nullptr, nullptr, nullptr); d0 = d; att = val[a]; std::memcpy(z0, I.z, sizeof z0); a0 = a; I.ultima = a; R.dom += a == 1; R.pen += a == 2; } }
    printf("%-24s | %-24s | spinta %.4f (seconda meta' %.4f) | ogni 10 turni: domande %.2f pensieri %.2f, ignorate %.3f, accolte %.3f (seconda meta': %.3f, %.3f) | tempo %.2f\n", NP[pop], NM[m], R.sp / R.n, R.sp2 / R.n2, 10 * R.dom / R.n, 10 * R.pen / R.n, 10 * R.ign / R.n, 10 * (R.prop - R.ign) / R.n, 10 * R.ign2 / R.n2, 10 * (R.prop2 - R.ign2) / R.n2, R.t / R.n); }
}
