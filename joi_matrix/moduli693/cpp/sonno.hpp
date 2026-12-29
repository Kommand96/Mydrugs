// Joi 6.9.3 — sonno.hpp: il pensiero spontaneo nel sonno (Andrews-Hanna, Irving, Fox, Spreng, Christoff; bioRxiv). GPL-3.0.
// L'articolo descrive il pensiero come un passaggio fra stati mentali, frenato da due tipi di vincoli: deliberati (uno scopo) e automatici (cio' che ha forte carica o salienza).
//   rimuginio: vincoli automatici forti, si torna sempre sulle stesse cose;  veglia riposata: vincoli medi;  sogno: i vincoli piu' deboli, passaggi rapidi e lontani.
// Qui gli stati sono i ricordi della persona, legati dalla somiglianza; il passaggio da i a j ha probabilita' ∝ exp(a·s_ij + b·salienza_j + c·s(scopo, j)), meno chi e' stato appena visitato.
// Poi, come nella creativita' (generare, poi valutare): dai ricordi incontrati vicini nel sogno si tengono i legami lontani ma sostenuti da un cammino solido, cercato con il cammino piu' largo di vg sul grafo dei ricordi.
// Il ripasso dell'ippocampo: ogni visita rafforza il ricordo; quando lo spazio finisce si perde il piu' debole, non il piu' vecchio. Il «pre-play»: gli impegni vicini entrano nel giro e possono tornare la mattina dopo.
#pragma once
#include "ctcs.hpp"
#include <algorithm>
#include <bdsg/hash_graph.hpp>
#include "algorithms/k_widest_paths.hpp"
namespace joi {
struct Vincoli { float assoc, automatici, deliberati, inibizione; }; enum { RIMUGINIO, VEGLIA, SOGNO };
inline Vincoli vincoli(int s) { static const Vincoli V[3] = {{5, 7, 0, .05f}, {6, 1.5f, 1, .5f}, {2.5f, .5f, 0, .95f}}; return V[s]; }
struct Ricordo { std::vector<float> v; float sal = 0, forza = 1; int visite = 0; };
struct Sonno {
  std::vector<Ricordo> R; std::vector<std::vector<float>> W; Caso caso; bdsg::HashGraph g; std::vector<handlegraph::handle_t> H; std::vector<std::vector<int>> vicini;
  static float cos(const std::vector<float>& a, const std::vector<float>& b) { float s = 0, x = 0, y = 0; for (size_t i = 0; i < a.size(); i++) s += a[i] * b[i], x += a[i] * a[i], y += b[i] * b[i]; return x > 0 && y > 0 ? s / std::sqrt(x * y) : 0; }
  void prepara(int kv = 4, float min = .08f) {      // grafo dei ricordi: ognuno con i suoi kv vicini
    size_t n = R.size(); W.assign(n, std::vector<float>(n, 0)); for (size_t i = 0; i < n; i++) for (size_t j = i + 1; j < n; j++) W[i][j] = W[j][i] = cos(R[i].v, R[j].v); H.clear(); vicini.assign(n, {}); for (size_t i = 0; i < n; i++) H.push_back(g.create_handle("A"));
    for (size_t i = 0; i < n; i++) { std::vector<int> o; for (size_t j = 0; j < n; j++) if (j != i && W[i][j] > min) o.push_back(j); std::sort(o.begin(), o.end(), [&](int a, int b) { return W[i][a] > W[i][b]; }); if ((int)o.size() > kv) o.resize(kv); for (int j : o) { vicini[i].push_back(j); g.create_edge(H[i], H[j]); g.create_edge(H[j], H[i]); } }
  }
  /** un giro di pensieri: torna la sequenza dei ricordi visitati */
  std::vector<int> giro(int stato, int passi, int da = -1, int scopo = -1) {
    std::vector<int> o; int n = R.size(); if (!n) return o; Vincoli k = vincoli(stato); std::vector<float> in(n, 0), p(n); int i = da >= 0 ? da : caso.fra(n); if (scopo < 0) scopo = i; o.push_back(i);
    for (int t = 1; t < passi && n > 1; t++) { in[i] = 1; float m = -1e9, z = 0; for (int j = 0; j < n; j++) { p[j] = j == i ? -1e9f : k.assoc * W[i][j] + k.automatici * R[j].sal + k.deliberati * (j == scopo ? 1 : W[scopo][j]) + std::log(1.0001f - k.inibizione * in[j]); m = std::max(m, p[j]); } for (auto& x : p) z += x = std::exp(x - m); float u = caso.u() * z; int b = i; for (int j = 0; j < n; j++) if (j != i && (b = j, (u -= p[j]) <= 0)) break; i = b; for (auto& x : in) x *= .8f; o.push_back(i); }
    return o;
  }
  /** quanto regge il cammino migliore fra due ricordi: il legame piu' debole del cammino piu' largo (vg) */
  float largo(int a, int b) const { auto V = vg::algorithms::yens_k_widest_paths(&g, H[a], H[b], 1, [](const handlegraph::handle_t&) { return 1e6; }, [&](const handlegraph::edge_t& e) { int i = g.get_id(e.first) - 1, j = g.get_id(e.second) - 1; return (double)std::max(1e-6f, W[i][j]); }); return V.empty() ? 0 : V[0].first; }
  struct Legame { int a, b; float punti, largo, diretto; };
  /** valutazione: coppie incontrate a non piu' di tre passi, non ovvie (somiglianza diretta sotto max) ma sostenute */
  std::vector<Legame> valuta(const std::vector<int>& s, float max = .55f) const { std::vector<Legame> o; std::vector<std::pair<int, int>> v; for (size_t i = 0; i < s.size(); i++) for (size_t j = i + 1; j < s.size() && j <= i + 3; j++) { int a = std::min(s[i], s[j]), b = std::max(s[i], s[j]); if (a == b || W[a][b] > max || std::find(v.begin(), v.end(), std::make_pair(a, b)) != v.end()) continue; v.push_back({a, b}); float l = largo(a, b); o.push_back({a, b, l * (1 - .5f * std::max(0.f, W[a][b])) + .5f * std::max(0.f, W[a][b]), l, W[a][b]}); } std::sort(o.begin(), o.end(), [](auto& x, auto& y) { return x.punti > y.punti; }); return o; }
  /** una notte: ripasso (avanti e all'indietro) che rafforza, poi sogno. Torna il legame migliore o {-1,-1} */
  Legame dormi(int cicli = 4, int passi = 24) { Legame m{-1, -1, 0, 0, 0}; if (R.empty()) return m; for (auto& r : R) r.visite = 0; for (int c = 0; c < cicli; c++) { auto N = giro(VEGLIA, passi); for (size_t t = 0; t < 2 * N.size(); t++) R[N[t < N.size() ? t : 2 * N.size() - 1 - t]].visite++; auto S = giro(SOGNO, passi); for (int i : S) R[i].visite++; auto V = valuta(S); if (!V.empty() && V[0].punti > m.punti) m = V[0]; }
    float tot = 0; for (auto& r : R) tot += r.visite; for (auto& r : R) r.forza = std::min(3.f, r.forza * .92f + .08f * r.visite * R.size() / tot + .04f * r.sal); return m; }
  int piu_debole() const { int b = -1; for (size_t i = 0; i < R.size(); i++) if (b < 0 || R[i].forza < R[b].forza) b = i; return b; }
};
}
