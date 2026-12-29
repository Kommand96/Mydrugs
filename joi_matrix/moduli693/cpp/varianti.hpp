// Joi 6.9.3 — varianti.hpp: le frasi di Joi come grafo di variazione. GPL-3.0.
// Il grafo e' bdsg::HashGraph (libbdsg, il formato di vg); i rami uguali si fondono con vg::algorithms::simplify_siblings; la forma da dire si sceglie con
// vg::algorithms::yens_k_widest_paths; il numero di forme si conta con handlegraph::algorithms::count_walks. Codice di vgteam in terzi/ (licenza MIT).
// Un modello di frase si scrive come una sequenza con siti di variazione: «Va bene{, {n}|}: te lo {ricordo|dico} {q}.» Come in «vg construct», ogni sito diventa una bolla.
// Ogni nodo e' una parola o un pezzo; le lettere diventano basi (2 bit per base), cosi' vg vede DNA vero. Ogni frase detta resta nel grafo come cammino (path): la copertura
// dei nodi dice che cosa e' stato usato, e il cammino piu' largo e' quello fatto di pezzi meno usati.
#pragma once
#include <bdsg/hash_graph.hpp>
#include "algorithms/k_widest_paths.hpp"
#include "algorithms/simplify_siblings.hpp"
#include <handlegraph/algorithms/count_walks.hpp>
#include <algorithm>
#include <cmath>
#include <deque>
#include <string>
#include <vector>
namespace joi {
using bdsg::HashGraph; using handlegraph::handle_t; using handlegraph::path_handle_t;
inline std::string in_basi(const std::string& s) { static const char* B = "ACGT"; std::string o; for (unsigned char c : s) for (int i = 6; i >= 0; i -= 2) o += B[(c >> i) & 3]; return o; }
inline std::string da_basi(const std::string& s) { auto v = [](char c) { return c == 'A' ? 0 : c == 'C' ? 1 : c == 'G' ? 2 : 3; }; std::string o; for (size_t i = 0; i + 3 < s.size(); i += 4) o += char(v(s[i]) << 6 | v(s[i + 1]) << 4 | v(s[i + 2]) << 2 | v(s[i + 3])); return o; }
struct Varianti {
  HashGraph g; handle_t inizio, fine; std::deque<std::string> detti; size_t memoria = 6, conta = 0; bool valido = false;
  // --- modello -> grafo
  std::vector<handle_t> parole(const std::string& t, std::vector<handle_t> da) {   // una sequenza senza siti: parole con lo spazio davanti
    size_t i = 0; while (i < t.size()) { size_t j = i + 1; if (t[i] == '{') { while (j < t.size() && t[j] != '}') j++; j++; } else while (j < t.size() && t[j] != ' ' && t[j] != '{') j++; handle_t h = g.create_handle(in_basi(t.substr(i, j - i))); for (auto& d : da) g.create_edge(d, h); da = {h}; i = j; } return da;
  }
  static bool segnaposto(const std::string& s) { if (s.empty() || s.size() > 8) return false; for (char c : s) if (!(c >= 'a' && c <= 'z')) return false; return true; }   // {n}: un valore da mettere dopo
  std::vector<handle_t> costruisci(const std::string& t, std::vector<handle_t> da) {
    size_t i = 0; std::string piano; auto versa = [&] { if (!piano.empty()) { da = parole(piano, da); piano.clear(); } };
    while (i < t.size()) {
      if (t[i] != '{') { piano += t[i++]; continue; }
      int p = 1; size_t j = i + 1; std::vector<std::string> alt{""}; while (j < t.size() && p) { if (t[j] == '{') p++; else if (t[j] == '}') { if (!--p) break; } if (t[j] == '|' && p == 1) alt.push_back(""); else alt.back() += t[j]; j++; }
      if (alt.size() == 1 && segnaposto(alt[0])) piano += "{" + alt[0] + "}";
      else { versa(); std::vector<handle_t> a; for (auto& x : alt) for (auto& h : x.empty() ? da : costruisci(x, da)) if (std::find(a.begin(), a.end(), h) == a.end()) a.push_back(h); da = a; }
      i = j + 1;
    }
    versa(); return da;
  }
  Varianti() {}
  explicit Varianti(const std::vector<std::string>& modelli) {
    inizio = g.create_handle(in_basi("\x01")); fine = g.create_handle(in_basi("\x02")); g.create_path_handle("capi"); auto capi = g.get_path_handle("capi"); g.append_step(capi, inizio); g.append_step(capi, fine);   // i capi stanno in un cammino: le fusioni li seguono
    for (auto& m : modelli) for (auto& h : costruisci(m, {inizio})) g.create_edge(h, fine);
    auto uguali = [&](const handle_t& a, const handle_t& b) { return g.get_sequence(a) == g.get_sequence(b); };
    for (int k = 0; k < 40 && vg::algorithms::simplify_siblings(&g, uguali); k++) {}
    inizio = g.get_handle_of_step(g.path_begin(g.get_path_handle("capi"))); fine = g.get_handle_of_step(g.path_back(g.get_path_handle("capi"))); valido = true;
  }
  size_t forme() const { return handlegraph::algorithms::count_walks(&g); }
  double copertura(const handle_t& h) const { double n = 0; g.for_each_step_on_handle(h, [&](const handlegraph::step_handle_t& s) { std::string p = g.get_path_name(g.get_path_handle_of_step(s)); if (p[0] == 'd') n += std::pow(.8, double(conta - 1 - atol(p.c_str() + 1))); }); return n; }   // i passaggi recenti pesano di piu'
  std::string testo(const std::vector<handle_t>& w) const { std::string o; for (auto& h : w) { std::string s = da_basi(g.get_sequence(h)); if (s != "\x01" && s != "\x02") o += s; } return o; }
  /** la forma piu' fresca: fra i k cammini piu' larghi (larghezza = freschezza del pezzo piu' usato) quello con meno pezzi gia' detti; caso decide i pari */
  std::string scegli(double caso, const std::vector<std::string>& vieta = {}, size_t K = 8) {   // vieta: segnaposto senza un valore («{n}» se il nome non si sa)
    std::vector<std::string> no; for (auto& x : vieta) no.push_back(in_basi(x));
    auto peso = [&](const handle_t& h) { double c = copertura(h); auto s = g.get_sequence(h); for (auto& x : no) if (s.find(x) != std::string::npos) return 1e-9; return s == in_basi("\x01") || s == in_basi("\x02") ? 1e6 : 1.0 / (1 + c); };
    // il minimo da solo non distingue i pari: un'increspatura decisa dal caso, piccola rispetto a un passaggio in piu'
    uint32_t seme = uint32_t(caso * 4294967295.0); auto incr = [&](const handle_t& h) { uint32_t x = (uint32_t)g.get_id(h) * 2654435761u ^ seme; x ^= x >> 13; x *= 1274126177u; x ^= x >> 16; return 1 + 0.02 * (x / 4294967296.0); };
    auto V = vg::algorithms::yens_k_widest_paths(&g, inizio, fine, K, [&](const handle_t& h) { return peso(h) * incr(h); }, [](const handlegraph::edge_t&) { return 1e6; });
    if (V.empty() || V[0].first < 1e-6) return ""; size_t b = 0; double mb = -1e9; bool uno = false; std::string ieri; if (!detti.empty()) { g.for_each_step_in_path(g.get_path_handle(detti.back()), [&](const handlegraph::step_handle_t& s) { ieri += da_basi(g.get_sequence(g.get_handle_of_step(s))); }); }
    for (size_t i = 0; i < V.size(); i++) { if (V[i].first < 1e-6 || (V.size() > 1 && testo(V[i].second) == ieri)) continue; double s = 0;   // mai due volte di fila la stessa
      for (auto& h : V[i].second) { double p = peso(h); if (p < 1e5) s += std::log(p * incr(h)); } s /= V[i].second.size(); if (!uno || s > mb) { mb = s; b = i; uno = true; } }
    std::string nome = "d" + std::to_string(conta++); auto p = g.create_path_handle(nome); for (auto& h : V[b].second) if (da_basi(g.get_sequence(h)) != "\x01" && da_basi(g.get_sequence(h)) != "\x02") g.append_step(p, h);
    detti.push_back(nome); if (detti.size() > memoria) { g.destroy_path(g.get_path_handle(detti.front())); detti.pop_front(); }
    return testo(V[b].second);
  }
  /** tutte le forme possibili (per controllarle una per una) */
  void tutte(std::vector<std::string>& out, size_t max = 5000) const { std::vector<handle_t> w{inizio}; giro(w, out, max); }
  void giro(std::vector<handle_t>& w, std::vector<std::string>& out, size_t max) const { if (out.size() >= max) return; if (w.back() == fine) { out.push_back(testo(w)); return; } g.follow_edges(w.back(), false, [&](const handle_t& n) { w.push_back(n); giro(w, out, max); w.pop_back(); }); }
};
}
