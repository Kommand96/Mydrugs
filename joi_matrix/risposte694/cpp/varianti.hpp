// Joi 6.9.4 — varianti.hpp: un modello con le alternative fra graffe diventa la lista delle sue forme; si dice quella detta da più tempo, i pari li decide il caso. Prende il posto della versione 6.9.3 sul grafo di vg. GPL-3.0.
#pragma once
#include <algorithm>
#include <cstdlib>
#include <string>
#include <vector>
namespace joi {
struct Varianti {
  std::vector<std::string> F; std::vector<size_t> quando; size_t conta = 0; bool valido = false;
  static bool segnaposto(const std::string& s) { if (s.empty() || s.size() > 8) return false; for (char c : s) if (!(c >= 'a' && c <= 'z')) return false; return true; }
  static std::vector<std::string> espandi(const std::string& t) {
    std::vector<std::string> o{""}; size_t i = 0; auto metti = [&](const std::vector<std::string>& a) { std::vector<std::string> q; for (auto& x : o) for (auto& y : a) q.push_back(x + y); o = q; };
    while (i < t.size()) { if (t[i] != '{') { for (auto& x : o) x += t[i]; i++; continue; }
      int p = 1; size_t j = i + 1; std::vector<std::string> alt{""}; while (j < t.size() && p) { if (t[j] == '{') p++; else if (t[j] == '}') { if (!--p) break; } if (t[j] == '|' && p == 1) alt.push_back(""); else alt.back() += t[j]; j++; }
      if (alt.size() == 1 && segnaposto(alt[0])) metti({"{" + alt[0] + "}"}); else { std::vector<std::string> a; for (auto& x : alt) for (auto& y : espandi(x)) a.push_back(y); metti(a); } i = j + 1; }
    return o;
  }
  Varianti() {}
  explicit Varianti(const std::vector<std::string>& modelli) { for (auto& m : modelli) for (auto& f : espandi(m)) if (std::find(F.begin(), F.end(), f) == F.end()) F.push_back(f); quando.assign(F.size(), 0); valido = true; }
  size_t forme() const { return F.size(); }
  std::string scegli(double caso, const std::vector<std::string>& vieta = {}) {
    std::vector<size_t> I; for (size_t i = 0; i < F.size(); i++) { bool no = false; for (auto& x : vieta) no |= F[i].find(x) != std::string::npos; if (!no) I.push_back(i); } if (I.empty()) return "";
    std::vector<size_t> N; for (size_t i : I) if (!quando[i]) N.push_back(i);                                    // prima quelle mai dette
    if (N.empty()) { std::sort(I.begin(), I.end(), [&](size_t a, size_t b) { return quando[a] < quando[b]; }); N.assign(I.begin(), I.begin() + std::max<size_t>(1, I.size() / 3)); }   // poi una fra le piu' vecchie: l'ordine non resta sempre lo stesso
    size_t s = N[std::min(N.size() - 1, size_t(caso * N.size()))]; quando[s] = ++conta; return F[s];
  }
  void tutte(std::vector<std::string>& out, size_t max = 5000) const { for (auto& f : F) if (out.size() < max) out.push_back(f); }
};
}
