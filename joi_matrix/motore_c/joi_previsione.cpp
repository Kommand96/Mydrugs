// Joi 6.9.7 — vedi joi_previsione.h. GPL-3.0.
#include "joi_previsione.h"
#include <math.h>
#include <string.h>
#include <vector>
namespace {
const double LO[JM_N] = {-.08, -.03, 0, -.25, -.4, -.8, -.4, 0, -1, 0, -.4, 0, -1, 0}, HI[JM_N] = {.08, .05, .35, 1.0, .4, .8, 1.5, 2.0, 1, 2.0, 1.5, 2.0, 1, 2.0};
struct Rete { int n; std::vector<float> mx, sx, my, sy; struct Copia { std::vector<float> A, a, B, b, C, c; }; std::vector<Copia> k; };
inline double sig(double x) { return 1 / (1 + exp(-x)); }
}
struct JoiPrevisione {
  Rete R[2]; int H = 64, K = 4; unsigned long long s; bool corregge = true; double cor[2][JQ_N], peso[2]; std::vector<double> sal;
  double U() { s += 0x9E3779B97F4A7C15ULL; unsigned long long z = s; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return ((z ^ (z >> 31)) >> 11) * (1.0 / 9007199254740992.0); }
  double F(double a, double b) { return a + (b - a) * U(); }
  int ingressi(const double* q, const JoiMovimento* m, const double* f, float* x) const {
    int n = 0; if (!m->tipo) { double T = m->T, Ti = 1 / fmax(T, .3); for (int i = 0; i < JM_N; i++) x[n++] = (float)q[i]; for (int i = 0; i < JM_N; i++) x[n++] = (float)(m->meta[i] - q[i]); for (int i = 0; i < JM_N; i++) x[n++] = (float)(fabs(m->meta[i] - q[i]) * Ti); x[n++] = (float)(m->meta[2] * q[2]); x[n++] = (float)(m->meta[3] * q[3]); x[n++] = (float)T; x[n++] = (float)Ti; }
    else { double L = m->lungo, P = m->td + m->tp; const double v[9] = {(double)m->passi, L, m->gira, fabs(m->gira), m->td, m->tp, L / P, m->passi * L, m->passi * P}; for (double z : v) x[n++] = (float)z; }
    for (int i = 0; i < 7; i++) x[n++] = (float)f[i]; return n;
  }
  // uscite grezze (logit della caduta, logaritmi) di ogni copia
  void passa(int t, const float* x0, double z[][JQ_N]) const {
    const Rete& r = R[t]; float x[80], h1[128], h2[128]; for (int i = 0; i < r.n; i++) x[i] = (x0[i] - r.mx[i]) / r.sx[i];
    for (int c = 0; c < K; c++) { const Rete::Copia& k = r.k[c]; for (int j = 0; j < H; j++) { float a = k.a[j]; const float* w = &k.A[j * r.n]; for (int i = 0; i < r.n; i++) a += w[i] * x[i]; h1[j] = tanhf(a); } for (int j = 0; j < H; j++) { float a = k.b[j]; const float* w = &k.B[j * H]; for (int i = 0; i < H; i++) a += w[i] * h1[i]; h2[j] = tanhf(a); }
      for (int j = 0; j < JQ_N; j++) { float a = k.c[j]; const float* w = &k.C[j * H]; for (int i = 0; i < H; i++) a += w[i] * h2[i]; z[c][j] = j ? a * r.sy[j] + r.my[j] : a; } }
  }
  static void vere(const double* z, double* u) { u[0] = sig(z[0]); u[1] = exp(z[1]) - .1; u[2] = exp(z[2]) - .002; u[3] = exp(z[3]) - .3; u[4] = exp(z[4]); for (int i = 0; i < 7; i++) u[JQ_W0 + i] = fmax(0, exp(z[JQ_W0 + i]) - 1); u[JQ_FATICA] = z[JQ_FATICA]; }
  static void logaritmi(const double* u, double* z) { z[0] = u[0]; z[1] = log(u[1] + .1); z[2] = log(u[2] + .002); z[3] = log(u[3] + .3); z[4] = log(fmax(u[4], 20)); for (int i = 0; i < 7; i++) z[JQ_W0 + i] = log(fmax(u[JQ_W0 + i], .2) + 1); z[JQ_FATICA] = u[JQ_FATICA]; }
  void media(const double* q, const JoiMovimento* m, const double* f, double* z, double* inc, bool cor_) const {
    float x[80]; double Z[8][JQ_N]; ingressi(q, m, f, x); passa(m->tipo, x, Z); for (int j = 0; j < JQ_N; j++) { double a = 0, b = 0; for (int c = 0; c < K; c++) a += Z[c][j] / K; for (int c = 0; c < K; c++) b += (Z[c][j] - a) * (Z[c][j] - a) / K; z[j] = a + (cor_ && corregge ? cor[m->tipo][j] : 0); if (inc) inc[j] = sqrt(b); }
  }
};
extern "C" {
JoiPrevisione* jq_crea(const void* pesi, int byte, unsigned seme) {
  const int* t = (const int*)pesi; if (!pesi || byte < 16 || t[0] != 697 || t[2] < 8 || t[2] > 128 || t[3] != JQ_N || t[1] < 1 || t[1] > 8) return 0; JoiPrevisione* q = new JoiPrevisione; q->K = t[1]; q->H = t[2]; q->s = seme * 104729ULL + 7; memset(q->cor, 0, sizeof q->cor); q->peso[0] = q->peso[1] = 0; const float *w = (const float*)(t + 4), *fine = (const float*)((const char*)pesi + byte); const int H = q->H;
  auto prendi = [&](std::vector<float>& v, int n) { if (w + n > fine) { v.assign(n, 0); return; } v.assign(w, w + n); w += n; };
  for (Rete& r : q->R) { r.n = (int)*w++; if (r.n < 1 || r.n > 80) { delete q; return 0; } prendi(r.mx, r.n); prendi(r.sx, r.n); prendi(r.my, JQ_N); prendi(r.sy, JQ_N); r.k.resize(q->K); for (auto& k : r.k) { prendi(k.A, H * r.n); prendi(k.a, H); prendi(k.B, H * H); prendi(k.b, H); prendi(k.C, JQ_N * H); prendi(k.c, JQ_N); } }
  return q;
}
void jq_libera(JoiPrevisione* q) { delete q; }
void jq_prevedi(JoiPrevisione* q, const double* qui, const JoiMovimento* m, const double* f, double* u, double* inc) { double z[JQ_N]; q->media(qui, m, f, z, inc, true); JoiPrevisione::vere(z, u); }
void jq_caso(JoiPrevisione* q, const double* qui, int quali, const double* b, JoiMovimento* m) {
  memset(m, 0, sizeof *m); m->td = JP_DOPPIO; m->tp = JP_SINGOLO; bool neutra = true; for (int i = 0; i < JM_N; i++) neutra &= fabs(qui[i]) <= .02;
  if (neutra && (quali & 2) && (!(quali & 1) || q->U() < .3)) { m->tipo = 1; m->passi = 2 + (int)(q->U() * 8); m->gira = q->U() < .5 ? 0 : q->F(-.35, .35); m->lungo = q->F(.03, .36) * (1 - .7 * fabs(m->gira) / .35); return; }
  memcpy(m->meta, qui, sizeof m->meta); m->T = q->F(.6, 2.5); if (!neutra && (!(quali & 4) || q->U() < .35)) { memset(m->meta, 0, sizeof m->meta); return; }      // da una posa si torna dritti: da storta a storta cade una volta su tre, da dritta una su venti (bit 4: anche da storta, per imparare)
  double k = q->U() < .35 ? 1 : q->F(.15, 1), g[4] = {.5, .5, .5, .5}; if (b) { g[0] = .15 + b[0] + b[1] + b[2]; g[1] = .15 + b[3]; g[2] = g[3] = .15 + (b[4] + b[5] + b[6]) / 1.5; }
  bool muove = false; for (int j = 0; j < 4; j++) if (q->U() < fmin(.9, g[j])) { muove = true; for (int i = j == 0 ? 0 : j == 1 ? 3 : j == 2 ? 6 : 10, e = j == 0 ? 3 : j == 1 ? 6 : j == 2 ? 10 : 14; i < e; i++) m->meta[i] = q->U() < .25 ? 0 : q->F(LO[i], HI[i]) * k; }
  if (!muove) for (int i = 6; i < 14; i++) m->meta[i] = q->U() < .25 ? 0 : q->F(LO[i], HI[i]) * k; if (q->U() < .4) for (int i = 0; i < 4; i++) m->meta[10 + i] = m->meta[6 + i];
}
// Il bisogno di una regione cala con il lavoro che ci si fa sopra (metà effetto a E0 joule); costano il rischio di cadere, l'energia, la fatica e il tempo
double jq_valore(const double* u, const double* b, double vigore, double prudenza, double* tolto) {
  static const double RIPOSO[7] = {6, 6, 5, 12, 2, .5, .2}, E0[7] = {60, 60, 60, 60, 40, 15, 4}; double t = 0, somma = 1e-9, E = u[JQ_W] * u[JQ_DURATA]; for (int r = 0; r < 7; r++) { double e = fmax(0, u[JQ_W0 + r] - RIPOSO[r]) * u[JQ_DURATA]; t += b[r] * (1 - exp(-e / E0[r])); somma += b[r]; }
  if (tolto) *tolto = t; return t / sqrt(somma) - (2 + 6 * prudenza) * u[JQ_CADUTA] - (1.4 - vigore) * 2.5e-4 * E - .5 * fmax(0, u[JQ_FATICA] - .3) - .02 * u[JQ_DURATA] - .01 * u[JQ_ERRORE];
}
double jq_scegli(JoiPrevisione* q, const double* qui, const double* f, const double* b, double vigore, double prudenza, int quali, int n, JoiMovimento* m, double* u) {
  double best = -1e9; for (int i = 0; i < n; i++) {
    JoiMovimento c; jq_caso(q, qui, quali, b, &c); double z[JQ_N], inc[JQ_N], v[JQ_N], w, st = 0; bool dritta = true; q->media(qui, &c, f, z, inc, true); z[0] += prudenza * inc[0]; JoiPrevisione::vere(z, v);
    if (!c.tipo) for (int j = 0; j < JM_N; j++) { double h = c.meta[j] / HI[j]; st += h * h / JM_N; dritta &= fabs(c.meta[j]) <= .02; }
    if (c.tipo || dritta) w = jq_valore(v, b, vigore, prudenza, 0);
    else {                                                               // due mosse avanti: da quella posa saprà tornare dritta? Il rischio e la spesa del ritorno si contano prima di piegarsi
      JoiMovimento r = c; memset(r.meta, 0, sizeof r.meta); r.T = 1.4; double z2[JQ_N], i2[JQ_N], v2[JQ_N], t[JQ_N]; q->media(c.meta, &r, f, z2, i2, true); z2[0] += prudenza * i2[0]; JoiPrevisione::vere(z2, v2); memcpy(t, v, sizeof t); t[JQ_CADUTA] = 1 - (1 - v[JQ_CADUTA]) * (1 - v2[JQ_CADUTA]);
      w = jq_valore(t, b, vigore, prudenza, 0) - (1.4 - vigore) * 2.5e-4 * v2[JQ_W] * v2[JQ_DURATA] - .02 * v2[JQ_DURATA]; }
    w -= .3 * st;
    if (w > best) { best = w; *m = c; if (u) memcpy(u, v, sizeof v); } } return best;
}
double jq_impara(JoiPrevisione* q, const double* qui, const JoiMovimento* m, const double* f, const double* vero) {
  double z[JQ_N], v[JQ_N], e = 0; int t = m->tipo; q->media(qui, m, f, z, 0, true); JoiPrevisione::logaritmi(vero, v); bool vivo = vero[0] < .5; q->peso[t] = fmin(q->peso[t] + 1, 12); double k = 1 / (q->peso[t] + 1.5); const Rete& r = q->R[t]; int n = 0;
  if (vivo) for (int j = 1; j < JQ_N; j++) { double d = v[j] - z[j]; q->cor[t][j] += k * d; e += d * d / (r.sy[j] * r.sy[j]); n++; }
  double p = sig(z[0]), d = (vivo ? 0 : 1) - p; q->cor[t][0] = fmin(3, fmax(-1.5, q->cor[t][0] * .97 + .8 * d)); return (n ? sqrt(e / n) : 0) + 2 * fabs(d) * (vivo ? 0 : 1);
}
double* jq_correzione(JoiPrevisione* q, int* n) { q->sal.assign(&q->cor[0][0], &q->cor[0][0] + 2 * JQ_N); q->sal.push_back(q->peso[0]); q->sal.push_back(q->peso[1]); if (n) *n = (int)q->sal.size(); return q->sal.data(); }
void jq_rimetti(JoiPrevisione* q, const double* v) { for (int i = 0; i < 2 * JQ_N + 2; i++) { double x = v[i]; if (!(fabs(x) < 50)) return; } memcpy(&q->cor[0][0], v, 2 * JQ_N * sizeof(double)); q->peso[0] = v[2 * JQ_N]; q->peso[1] = v[2 * JQ_N + 1]; }
void jq_correggi(JoiPrevisione* q, int si) { q->corregge = si; }
}
