// Prove di ctcs.hpp: 1) gradiente di L_J contro le differenze finite; 2) un mondo a due risorse come quello dell'articolo (riposo, cammino, consumo, sonno), agente contro il caso. GPL-3.0.
#include "../cpp/ctcs.hpp"
#include <cstdio>
#include <algorithm>
using namespace joi;
double gradiente() {
  CTCS c(3, 1, 4, 32, 7); c.drop = 0; float z[4] = {.3f, -.5f, .8f, .1f}, f[4] = {.2f, .4f, -.3f, .1f}, zz[4] = {.5f, -.1f, .5f, .2f}, lg = std::log(c.gamma); auto L = [&] { float D; float y = c.valore(z, f, &D, nullptr); double r = c.spinta(zz) + D + lg * y; return r * r; };
  float D, u, du, y = c.valore(z, f, &D, nullptr, false, &u, &du), r = c.spinta(zz) + D + lg * y; c.gradJ(z, f, r, u, du, lg); auto G = c.J.G; double num = 0, den = 0; for (size_t i = 0; i < G.size(); i += 7) { float o = c.J.P[i], h = 2e-3f; c.J.P[i] = o + h; double a = L(); c.J.P[i] = o - h; double b = L(); c.J.P[i] = o; double g = (a - b) / (2 * h); num += (g - G[i]) * (g - G[i]); den += g * g; } return std::sqrt(num / den);
}
// mondo: stanza 5x5, due risorse; stato interno: due risorse, fatica dei muscoli, sonno; esterno: posizione. Azioni: riposo, 4 passi, consuma 1, consuma 2, vai a 1, vai a 2, dormi
struct Mondo { float r1 = 0, r2 = 0, m = 0, s = 0, x = 2, y = 2; float R1x = .5f, R1y = 4.25f, R2x = 3.5f, R2y = 1.5f; float dt = .1f;
  void z(float* o) const { o[0] = r1; o[1] = r2; o[2] = m; o[3] = s; o[4] = x / 2.5f - 1; o[5] = y / 2.5f - 1; }
  static float d(float a, float b, float c, float e) { return std::hypot(a - c, b - e); }
  uint32_t ammesse() const { uint32_t A = 1; if (s > 1.5f) return 1u << 9; A |= 1u << 9; if (m < 1.2f) A |= 0x1Eu | 1u << 7 | 1u << 8; if (d(x, y, R1x, R1y) < .3f) A |= 1u << 5; if (d(x, y, R2x, R2y) < .3f) A |= 1u << 6; return A; }
  void vai(float dx, float dy, float v) { float n = std::hypot(dx, dy); if (n > 1e-6f) { float k = std::min(v / n, 1.f); x = std::clamp(x + dx * k, 0.f, 5.f); y = std::clamp(y + dy * k, 0.f, 5.f); } m += .03f; }
  void agisci(int a) { r1 -= .008f * (r1 + 2); r2 -= .008f * (r2 + 2); s += .004f; m = std::max(0.f, m - .02f); if (a == 1) vai(1, 0, .2f); if (a == 2) vai(-1, 0, .2f); if (a == 3) vai(0, 1, .2f); if (a == 4) vai(0, -1, .2f); if (a == 5) r1 += .15f; if (a == 6) r2 += .15f; if (a == 7) vai(R1x - x, R1y - y, .3f); if (a == 8) vai(R2x - x, R2y - y, .3f); if (a == 9) s = std::max(0.f, s - .06f); r1 = std::clamp(r1, -3.f, 3.f); r2 = std::clamp(r2, -3.f, 3.f); s = std::min(s, 3.f); } };
double prova(CTCS* c, int politica, int T, uint64_t seme, bool sposta) { Caso k; k.seme(seme); Mondo w; if (sposta) { w.R1x = 1; w.R2y = 2; } w.x = k.u() * 5; w.y = k.u() * 5; double S = 0; float z[6]; for (int t = 0; t < T; t++) { w.z(z); uint32_t A = w.ammesse(); int a; if (politica == 0) { int q; do q = k.fra(10); while (!(A >> q & 1)); a = q; } else if (politica == 1) a = A & 1 ? 0 : 9; else a = c->scegli(z, A); w.agisci(a); w.z(z); S += std::sqrt(z[0] * z[0] + z[1] * z[1] + z[2] * z[2] + z[3] * z[3]); } return S / T; }
int main(int n, char** v) {
  printf("gradiente di L_J: scarto relativo dalle differenze finite %.4f\n", gradiente()); int K = n > 1 ? atoi(v[1]) : 60000; float dr = n > 2 ? atof(v[2]) : .1f, ga = n > 3 ? atof(v[3]) : .99f; int rip = n > 4 ? atoi(v[4]) : 0;
  for (int intero = 1; intero >= 0; intero--) for (int seme = 1; seme <= 3; seme++) { CTCS c(4, 2, 10, 128, seme); c.intero = intero; c.drop = dr; c.gamma = ga; Mondo w; float z[6], z2[6]; for (int t = 0; t < K; t++) { if (t % 1000 == 0) { w = Mondo(); w.x = c.caso.u() * 5; w.y = c.caso.u() * 5; } c.eps = .3f; w.z(z); int a = c.scegli(z, w.ammesse()); w.agisci(a); w.z(z2); c.impara(z, a, z2); if (rip) c.ripassa(rip); }
    c.eps = 0; double s = 0, m = 0, r = 0, q = 0; for (int e = 0; e < 5; e++) { s += prova(&c, 2, 2000, 100 + e, false); m += prova(&c, 2, 2000, 100 + e, true); r += prova(&c, 0, 2000, 100 + e, false); q += prova(&c, 1, 2000, 100 + e, false); } printf("%s seme %d: agente %.3f (risorse spostate %.3f)  caso %.3f  sempre fermo %.3f\n", intero ? "gradiente intero" : "semi-gradiente ", seme, s / 5, m / 5, r / 5, q / 5); }
}
