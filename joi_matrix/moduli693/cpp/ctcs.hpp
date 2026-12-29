// Joi 6.9.3 — ctcs.hpp: CTCS-HRRL (Continuous Time Continuous Space Homeostatically Regulated Reinforcement Learning; Laurençon e altri, IEEE TNNLS) in C++. GPL-3.0.
// Riscritto dalle formule dell'articolo (algoritmo 1), non dal codice degli autori. L'agente non insegue una ricompensa: tiene bassa la spinta d(δ) = ||x - x*||.
//   azione = argmin_a  d(ζ + f(ζ,a)·Δt) + ∂J/∂ζ · f(ζ,a)            (a caso con probabilita' ε)
//   L_f = || ζ' - ζ - f(ζ,a)·Δt ||²                                   (la dinamica si impara dall'esperienza)
//   L_J = ( d(ζ') + ∂J/∂ζ · f(ζ,a) + ln(γ)·J(ζ) )²                    (Hamilton-Jacobi-Bellman in tempo continuo)
// Due reti con due strati nascosti da 128 neuroni, ReLU, dropout; J esce da una softplus, quindi e' sempre positiva.
// Differenze dalla versione in JavaScript della 6.5.3: si puo' usare il gradiente intero di L_J (intero = true), compresa la parte che passa per ∂J/∂ζ (serve una derivata seconda mista:
// si calcola portando avanti insieme il valore e la sua derivata lungo f). Misurato: impara peggio, quindi di norma e' spento, come nel codice degli autori. Niente penalita' sul segno, che nell'articolo non c'e'; l'unita' di tempo e' la decisione.
// Aggiunta di Joi, dichiarata: un registro delle ultime transizioni, che si ripassano nel sonno (sonno.hpp). L'articolo non lo usa.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
namespace joi {
struct Caso { uint64_t s = 88172645463325252ull; void seme(uint64_t x) { s = x * 6364136223846793005ull + 1442695040888963407ull; if (!s) s = 1; for (int i = 0; i < 8; i++) u32(); } uint32_t u32() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return uint32_t(s >> 32); } float u() { return (u32() >> 8) * (1.0f / 16777216.0f); } int fra(int n) { return n > 0 ? int(u() * n) % n : 0; } };
struct Rete {      // in -> h -> h -> out, ReLU
  int in, h, out; std::vector<float> P, G, M, V; long passi = 0; float *W1, *b1, *W2, *b2, *W3, *b3; size_t o1, o2, o3, o4, o5;
  Rete(int i, int n, int o, Caso& c) : in(i), h(n), out(o) { o1 = size_t(h) * in; o2 = o1 + h; o3 = o2 + size_t(h) * h; o4 = o3 + h; o5 = o4 + size_t(out) * h; P.resize(o5 + out); G.assign(P.size(), 0); M = G; V = G; puntatori(); auto riempi = [&](size_t a, size_t b, int n) { float r = 1 / std::sqrt((float)n); for (size_t k = a; k < b; k++) P[k] = (2 * c.u() - 1) * r; }; riempi(0, o2, in); riempi(o2, o4, h); riempi(o4, P.size(), h); }
  Rete(const Rete&) = delete;
  void puntatori() { W1 = P.data(); b1 = W1 + o1; W2 = W1 + o2; b2 = W1 + o3; W3 = W1 + o4; b3 = W1 + o5; }
  static void per(const float* W, const float* b, const float* x, float* y, int r, int c) { for (int i = 0; i < r; i++) { float s = b ? b[i] : 0; const float* w = W + size_t(i) * c; for (int j = 0; j < c; j++) s += w[j] * x[j]; y[i] = s; } }
  static void perT(const float* W, const float* y, float* x, int r, int c) { std::memset(x, 0, sizeof(float) * c); for (int i = 0; i < r; i++) { float a = y[i]; if (a == 0) continue; const float* w = W + size_t(i) * c; for (int j = 0; j < c; j++) x[j] += a * w[j]; } }
  static void acc(float* W, const float* y, const float* x, int r, int c) { for (int i = 0; i < r; i++) { float a = y[i]; if (a == 0) continue; float* w = W + size_t(i) * c; for (int j = 0; j < c; j++) w[j] += a * x[j]; } }
  void azzera() { std::fill(G.begin(), G.end(), 0.f); }
  void adam(float lr) { passi++; const float c1 = 1 - std::pow(.9f, passi), c2 = 1 - std::pow(.999f, passi); for (size_t i = 0; i < P.size(); i++) { M[i] = .9f * M[i] + .1f * G[i]; V[i] = .999f * V[i] + .001f * G[i] * G[i]; P[i] -= lr * (M[i] / c1) / (std::sqrt(V[i] / c2) + 1e-8f); } }
};
struct CTCS {
  int nOmeo, nEst, nZ, nA, H; float dt = 1, gamma = .99f, eps = .3f, lrJ = 1e-3f, lrF = 1e-3f, drop = .1f; bool intero = false; Caso caso; std::vector<float> x0, scala, peso; Rete F, J;
  std::vector<long> prove;      // se non e' vuoto: quante volte ha provato ogni azione; quando esplora sceglie fra le meno provate (aggiunta di Joi: con 10 azioni e poche ore una poteva restare mai provata)
  struct Passo { std::vector<float> z, z2; int a; }; std::vector<Passo> reg; size_t maxReg = 2048, ireg = 0;
  std::vector<float> a1, h1, a2, h2, t1, t2, m1, m2, d1, d2, e1, e2, xf, uf;
  static Caso conSeme(uint64_t s) { Caso c; c.seme(s); return c; }
  CTCS(int omeo, int est, int az, int h, uint64_t seme) : nOmeo(omeo), nEst(est), nZ(omeo + est), nA(az), H(h), caso(conSeme(seme)), x0(omeo, 0), scala(omeo, 1), peso(omeo, 1), F(nZ + nA, h, nZ, caso), J(nZ, h, 1, caso) { for (auto* v : {&a1, &h1, &a2, &h2, &t1, &t2, &m1, &m2, &d1, &d2, &e1, &e2}) v->assign(H, 0); xf.assign(nZ + nA, 0); uf.assign(nZ, 0); }
  float spinta(const float* z) const { float s = 0; for (int i = 0; i < nOmeo; i++) s += peso[i] * z[i] * z[i]; return std::sqrt(s); }
  void maschera(std::vector<float>& m, bool si) { if (!si || drop <= 0) { std::fill(m.begin(), m.end(), 1.f); return; } float s = 1 / (1 - drop); for (auto& x : m) x = caso.u() < drop ? 0 : s; }
  void dinamica(const float* z, int a, float* f, bool impara = false) {      // Net_f
    std::memcpy(xf.data(), z, 4 * nZ); std::fill(xf.begin() + nZ, xf.end(), 0.f); xf[nZ + a] = 1; maschera(m1, impara); maschera(m2, impara);
    Rete::per(F.W1, F.b1, xf.data(), a1.data(), H, F.in); for (int i = 0; i < H; i++) h1[i] = a1[i] > 0 ? a1[i] * m1[i] : 0; Rete::per(F.W2, F.b2, h1.data(), a2.data(), H, H); for (int i = 0; i < H; i++) h2[i] = a2[i] > 0 ? a2[i] * m2[i] : 0; Rete::per(F.W3, F.b3, h2.data(), f, nZ, H);
  }
  // J, la sua derivata lungo una direzione v (portata avanti insieme al valore) e, se serve, il gradiente rispetto all'ingresso
  float valore(const float* z, const float* v, float* dv, float* gz, bool impara = false, float* pre = nullptr, float* preT = nullptr) {
    maschera(m1, impara); maschera(m2, impara); float u, du = 0; Rete::per(J.W1, J.b1, z, a1.data(), H, nZ); for (int i = 0; i < H; i++) h1[i] = a1[i] > 0 ? a1[i] * m1[i] : 0; Rete::per(J.W2, J.b2, h1.data(), a2.data(), H, H); for (int i = 0; i < H; i++) h2[i] = a2[i] > 0 ? a2[i] * m2[i] : 0; Rete::per(J.W3, J.b3, h2.data(), &u, 1, H);
    if (v) { Rete::per(J.W1, nullptr, v, t1.data(), H, nZ); for (int i = 0; i < H; i++) t1[i] = a1[i] > 0 ? t1[i] * m1[i] : 0; Rete::per(J.W2, nullptr, t1.data(), t2.data(), H, H); for (int i = 0; i < H; i++) t2[i] = a2[i] > 0 ? t2[i] * m2[i] : 0; Rete::per(J.W3, nullptr, t2.data(), &du, 1, H); }
    float sg = 1 / (1 + std::exp(-u)), y = u > 20 ? u : std::log1p(std::exp(u)); if (dv) *dv = sg * du; if (pre) *pre = u; if (preT) *preT = du;
    if (gz) { for (int i = 0; i < H; i++) d2[i] = a2[i] > 0 ? sg * J.W3[i] * m2[i] : 0; Rete::perT(J.W2, d2.data(), d1.data(), H, H); for (int i = 0; i < H; i++) d1[i] = a1[i] > 0 ? d1[i] * m1[i] : 0; Rete::perT(J.W1, d1.data(), gz, H, nZ); } return y;
  }
  // punteggi HJB di tutte le azioni ammesse; l'azione e' quella col punteggio piu' basso
  int scegli(const float* z, uint32_t ammesse, float* punti = nullptr, bool* esplora = nullptr) {
    std::vector<int> A; for (int a = 0; a < nA; a++) if (ammesse >> a & 1) A.push_back(a); if (A.empty()) return -1; std::vector<float> g(nZ), z2(nZ); valore(z, nullptr, nullptr, g.data()); int b = A[0]; float mb = INFINITY;
    for (int a : A) { dinamica(z, a, uf.data()); float s = 0; for (int i = 0; i < nZ; i++) { z2[i] = z[i] + uf[i] * dt; s += g[i] * uf[i]; } s += spinta(z2.data()); if (punti) punti[a] = s; if (s < mb) { mb = s; b = a; } }
    bool e = caso.u() < eps; if (esplora) *esplora = e; if (!e) return b; if (prove.empty()) return A[caso.fra(A.size())]; long m = prove[A[0]]; for (int a : A) m = std::min(m, prove[a]); std::vector<int> B; for (int a : A) if (prove[a] == m) B.push_back(a); return B[caso.fra(B.size())];
  }
  float perdF = 0, perdJ = 0;
  void passo(const float* z, int a, const float* z2) {      // un passo dell'algoritmo 1
    std::vector<float> f(nZ), e(nZ); dinamica(z, a, f.data(), true); perdF = 0; for (int i = 0; i < nZ; i++) { float r = z2[i] - z[i] - f[i] * dt; perdF += r * r; e[i] = -2 * r * dt; }
    F.azzera(); float* G = F.G.data(); Rete::acc(G + F.o4, e.data(), h2.data(), nZ, H); for (int i = 0; i < nZ; i++) G[F.o5 + i] += e[i]; Rete::perT(F.W3, e.data(), d2.data(), nZ, H); for (int i = 0; i < H; i++) d2[i] = a2[i] > 0 ? d2[i] * m2[i] : 0; Rete::acc(G + F.o2, d2.data(), h1.data(), H, H); for (int i = 0; i < H; i++) G[F.o3 + i] += d2[i]; Rete::perT(F.W2, d2.data(), d1.data(), H, H); for (int i = 0; i < H; i++) d1[i] = a1[i] > 0 ? d1[i] * m1[i] : 0; Rete::acc(G, d1.data(), xf.data(), H, F.in); for (int i = 0; i < H; i++) G[F.o1 + i] += d1[i]; F.adam(lrF);
    dinamica(z, a, f.data()); float D, u, du, y = valore(z, f.data(), &D, nullptr, true, &u, &du), lg = std::log(gamma), r = spinta(z2) + D + lg * y; perdJ = r * r; gradJ(z, f.data(), r, u, du, lg); J.adam(lrJ);
  }
  // gradiente di L_J: due correnti insieme, quella del valore (au) e quella della derivata lungo f (at)
  void gradJ(const float* z, const float* f, float r, float u, float du, float lg) {
    float sg = 1 / (1 + std::exp(-u)), au = 2 * r * (lg * sg + (intero ? sg * (1 - sg) * du : 0)), at = intero ? 2 * r * sg : 0; J.azzera(); float* G = J.G.data();
    for (int i = 0; i < H; i++) { G[J.o4 + i] += au * h2[i] + at * t2[i]; d2[i] = a2[i] > 0 ? au * J.W3[i] * m2[i] : 0; e2[i] = a2[i] > 0 ? at * J.W3[i] * m2[i] : 0; } G[J.o5] += au;
    Rete::acc(G + J.o2, d2.data(), h1.data(), H, H); Rete::acc(G + J.o2, e2.data(), t1.data(), H, H); for (int i = 0; i < H; i++) G[J.o3 + i] += d2[i]; Rete::perT(J.W2, d2.data(), d1.data(), H, H); Rete::perT(J.W2, e2.data(), e1.data(), H, H); for (int i = 0; i < H; i++) { d1[i] = a1[i] > 0 ? d1[i] * m1[i] : 0; e1[i] = a1[i] > 0 ? e1[i] * m1[i] : 0; } Rete::acc(G, d1.data(), z, H, nZ); Rete::acc(G, e1.data(), f, H, nZ); for (int i = 0; i < H; i++) G[J.o1 + i] += d1[i];
  }
  void impara(const float* z, int a, const float* z2) { Passo p{std::vector<float>(z, z + nZ), std::vector<float>(z2, z2 + nZ), a}; if (!prove.empty()) prove[a]++; if (reg.size() < maxReg) reg.push_back(p); else { reg[ireg] = p; ireg = (ireg + 1) % maxReg; } passo(z, a, z2); }
  int ripassa(int n) { if (reg.empty()) return 0; for (int i = 0; i < n; i++) { auto& p = reg[caso.fra(reg.size())]; passo(p.z.data(), p.a, p.z2.data()); } return n; }
};
}
