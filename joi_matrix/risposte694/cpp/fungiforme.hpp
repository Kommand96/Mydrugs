// Joi 6.9.3 — fungiforme.hpp: replica del corpo fungiforme della drosofila (Dasgupta, Sheehan, Stevens, Navlakha, PNAS 2018), in C++. GPL-3.0.
// Il «odore» e' il vettore di una frase (codificatore 6.5.5, 192 numeri). Come nella mosca:
//   1. neuroni di proiezione: ogni numero, tolta la media, va in un canale «acceso» o «spento» (le frequenze di scarica non sono negative: 2·192 = 384 canali), poi la normalizzazione divisiva porta tutte le frasi alla stessa media;
//   2. cellule di Kenyon: 2000, ognuna somma il 10 % dei canali scelti a caso (matrice binaria sparsa, fissata dal seme: non occupa spazio);
//   3. inibizione globale: resta accesa solo la parte piu' attiva, il 5 % (100 cellule). E' l'etichetta della frase;
//   4. sinapsi verso il neurone d'uscita α'3 (filtro di Bloom): w = 1 all'inizio; dopo una frase le sinapsi accese diventano w·δ e le altre risalgono di ε. Novita' = media di w sulle cellule accese, fra 0 e 1.
// In piu', da Aso e altri (2014) e Hige e altri (2015), citati nell'articolo: due uscite di valore, «avvicinati» ed «evita». La dopamina indebolisce le sinapsi accese verso l'uscita opposta: 👍 indebolisce «evita», 👎 indebolisce «avvicinati».
// Il giudizio cosi' vale anche per le frasi simili a quella giudicata, non solo per lo stesso testo.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "ctcs.hpp"
namespace joi {
struct Fungiforme {
  int d, pn, m, s, k; std::vector<uint16_t> con; std::vector<float> mu, sd, P, A; std::vector<uint16_t> tag;
  Fungiforme(int d_, int m_ = 2000, float quota = .10f, int k_ = 100, uint64_t seme = 2018) : d(d_), pn(2 * d_), m(m_), s(std::max(2, int(2 * d_ * quota + .5f))), k(k_), mu(d_, 0), sd(d_, 1), P(2 * d_), A(m_) {
    Caso c; c.seme(seme); con.resize(size_t(m) * s); std::vector<uint16_t> t(pn); for (int i = 0; i < pn; i++) t[i] = i; for (int i = 0; i < m; i++) for (int j = 0; j < s; j++) { std::swap(t[j], t[j + c.fra(pn - j)]); con[size_t(i) * s + j] = t[j]; } }
  const std::vector<uint16_t>& etichetta(const float* x) {
    double t = 0; for (int i = 0; i < d; i++) { float v = (x[i] - mu[i]) / sd[i]; P[i] = v > 0 ? v : 0; P[d + i] = v < 0 ? -v : 0; t += std::fabs(v); } float n = t > 0 ? pn / t : 0; for (auto& p : P) p *= n;
    for (int i = 0; i < m; i++) { float a = 0; const uint16_t* c = &con[size_t(i) * s]; for (int j = 0; j < s; j++) a += P[c[j]]; A[i] = a; }
    std::vector<uint16_t> o(m); for (int i = 0; i < m; i++) o[i] = i; std::nth_element(o.begin(), o.begin() + k, o.end(), [&](int a, int b) { return A[a] > A[b] || (A[a] == A[b] && a < b); }); o.resize(k); std::sort(o.begin(), o.end()); return tag = o; }
};
struct Alfa3 { std::vector<float> w; float delta, eps; Alfa3(int m, float de = 0, float e = 0) : w(m, 1), delta(de), eps(e) {} float novita(const std::vector<uint16_t>& t) const { float s = 0; for (auto i : t) s += w[i]; return s / t.size(); } void vista(const std::vector<uint16_t>& t, float forza = 1) { std::vector<uint8_t> on(w.size(), 0); for (auto i : t) on[i] = 1; for (size_t i = 0; i < w.size(); i++) if (on[i]) w[i] *= 1 - forza * (1 - delta); else w[i] = std::min(1.f, w[i] + eps); } };
struct Valore { std::vector<float> avv, evi; float lr; Valore(int m, float l = .5f) : avv(m, 1), evi(m, 1), lr(l) {} float giudizio(const std::vector<uint16_t>& t) const { float s = 0; for (auto i : t) s += avv[i] - evi[i]; return s / t.size(); } void dopamina(const std::vector<uint16_t>& t, float r) { auto& w = r > 0 ? evi : avv; float q = lr * std::min(1.f, std::fabs(r)); for (auto i : t) w[i] *= 1 - q; } };
}
