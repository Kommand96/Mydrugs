// Joi 6.9.3 — testo.hpp: parole di un messaggio (minuscole, senza accenti, con la posizione nel testo originale) e confronto con modelli scritti a parole. GPL-3.0.
#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <map>
#include <set>
#include <string>
#include <vector>
namespace joi {
struct Parola { std::string n; int a, b; bool punto; };
inline std::string liscia(uint32_t c) {      // un carattere -> lettere semplici
  if (c < 128) return std::string(1, c >= 'A' && c <= 'Z' ? c + 32 : c); if (c == 0x2019 || c == 0x2018 || c == 0xB4 || c == 0x2BC) return "'"; if (c == 0xBF || c == 0xA1) return "";
  static const char* L1 = "aaaaaa*ceeeeiiiidnooooo*ouuuuy**"; if (c >= 0xC0 && c <= 0xFF) { if (c == 0xDF) return "ss"; if (c == 0xC6 || c == 0xE6) return "ae"; char q = L1[(c - 0xC0) & 31]; return q == '*' ? "" : std::string(1, q); } if (c == 0x152 || c == 0x153) return "oe"; if (c == 0xBA || c == 0xAA) return ""; return c > 0x2000 && c < 0x2070 ? "\"" : c == 0xAB || c == 0xBB ? "\"" : "";
}
inline uint32_t leggi_u8(const std::string& s, size_t& i) { unsigned char c = s[i++]; if (c < 128) return c; int n = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : 1; uint32_t v = c & (0x3F >> n); while (n-- && i < s.size()) v = v << 6 | (s[i++] & 63); return v; }
inline std::vector<Parola> parole(const std::string& s) {
  std::vector<Parola> o; std::string p; int a = 0; char tipo = 0; auto chiudi = [&](int b) { if (!p.empty()) o.push_back({p, a, b, false}); p.clear(); tipo = 0; }; size_t i = 0;
  while (i < s.size()) { int da = i; uint32_t c = leggi_u8(s, i); for (char q : liscia(c)) { bool l = q >= 'a' && q <= 'z', d = q >= '0' && q <= '9'; if (l || d) { char t = d ? 'd' : 'l'; if (tipo && t != tipo) chiudi(da); if (p.empty()) a = da; p += q; tipo = t; } else if (q == '\'' && tipo == 'l') { p += q; chiudi(i); } else { chiudi(da); if (q != ' ' && q != '\n' && q != '\t' && q != '"' && q != '\'' && q != '\r') o.push_back({std::string(1, q), da, (int)i, true}); } } if (liscia(c).empty() && c > 0x2000) chiudi(da); }
  chiudi(s.size()); return o;
}
// modelli: alternative separate da «|»; ogni parola puo' finire con * (inizia per), «_» = una parola qualunque, «#» = un numero in cifre
struct Modello { std::vector<std::vector<std::string>> alt; Modello() {} Modello(const char* s) { std::string t; for (const char* c = s;; c++) { if (*c == '|' || !*c) { std::vector<std::string> v; std::string w; for (char q : t + " ") { if (q == ' ') { if (!w.empty()) { size_t k; while ((k = w.find('\'')) != std::string::npos && k + 1 < w.size()) { v.push_back(w.substr(0, k + 1)); w = w.substr(k + 1); } v.push_back(w); } w.clear(); } else w += q; } if (!v.empty()) alt.push_back(v); t.clear(); if (!*c) break; } else t += *c; } std::stable_sort(alt.begin(), alt.end(), [](auto& a, auto& b) { return a.size() > b.size(); }); } };
inline bool vale(const std::string& m, const Parola& p) { if (m == "_") return !p.punto; if (m == "#") return p.n[0] >= '0' && p.n[0] <= '9'; if (m.size() > 1 && m[0] == '*') return p.n.size() >= m.size() - 1 && p.n.compare(p.n.size() - m.size() + 1, m.size() - 1, m, 1, m.size() - 1) == 0; if (m.size() > 1 && m.back() == '*') return p.n.compare(0, m.size() - 1, m, 0, m.size() - 1) == 0; return p.n == m; }
inline int qui(const std::vector<Parola>& P, size_t i, const Modello& M) { for (auto& a : M.alt) { if (i + a.size() > P.size()) continue; size_t k = 0; while (k < a.size() && vale(a[k], P[i + k])) k++; if (k == a.size()) return k; } return 0; }
inline bool trova(const std::vector<Parola>& P, const Modello& M, int* a = nullptr, int* n = nullptr, size_t da = 0) { for (size_t i = da; i < P.size(); i++) if (int k = qui(P, i, M)) { if (a) *a = i; if (n) *n = k; return true; } return false; }
}
