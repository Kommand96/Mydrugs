// Joi 6.9.4 — risposte.hpp: di che cosa parla un messaggio (un argomento per ciò che la persona racconta, uno per la domanda rivolta a Joi) e la risposta composta con frasi scritte a mano in sette lingue. GPL-3.0.
// La rete legge i numeri che la pagina calcola già (832: impronte e contesto 6.5.5, trovatore 6.5.9) e una correzione sulle parole; una frase alla volta. Gli stessi conti di strumenti/decidi694.py.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <map>
#include <set>
#include "varianti.hpp"
namespace joi {
struct Risposte {
  using S = std::string; int K = 0, D = 0, H = 0, B = 0; std::vector<S> C; std::vector<float> mu, sd, ab, bb, sa, sb, ss; std::vector<int8_t> a, b, s, pa; std::vector<float> ps_, pab, pb; int PH = 0; std::vector<char> dom, rich, vago;
  struct Testo { Varianti r, d; }; std::map<S, std::map<S, Testo>> T; struct Pezzo { std::vector<float> p; bool chiede; float brutta; }; std::vector<Pezzo> P; S tema, prima; int fila = 0;
  float TQ = .35f, TS = .4f, TR = .6f;      // soglie: domanda, racconto; quanto deve sembrare una domanda una frase senza punto interrogativo
  static bool in(const S& x, const char* l) { S q = l; size_t i = q.find(" " + x + " "); return i != S::npos; }
  // ---------- blocco: K D H B, nomi, mu sd ab bb, a b s (scale poi numeri in 8 bit), testi ----------
  void leggi(const uint8_t* p) {
    auto u = [&] { uint32_t x; memcpy(&x, p, 4); p += 4; return int(x); }; auto testo = [&] { int n = u(); S t((const char*)p, n); p += (n + 3) / 4 * 4; return t; }; auto f = [&](std::vector<float>& v, int n) { v.resize(n); memcpy(v.data(), p, 4 * n); p += 4 * n; }; auto q = [&](std::vector<int8_t>& v, int n) { v.resize(n); memcpy(v.data(), p, n); p += (n + 3) / 4 * 4; };
    K = u(); D = u(); H = u(); B = u(); C = taglia(testo(), '\n'); f(mu, D); f(sd, D); f(ab, H); f(bb, K); f(sa, H); q(a, H * D); f(sb, K); q(b, K * H); f(ss, B); q(s, B * K); dom.clear(); rich.clear(); vago.clear();
    for (auto& c : C) { rich.push_back(in(c, " sapere compito non_posso storia ")); dom.push_back(c.rfind("q_", 0) == 0 || rich.back()); vago.push_back(in(c, " racconto breve reazione accordo saluto sto_bene ridere grazie nome addio augurio ")); }
    T.clear(); for (auto& r : taglia(testo(), '\n')) { auto c = taglia(r, '\t'); if (c.size() < 4) continue; auto& t = T[c[0]][c[1]]; t.r = Varianti(taglia(c[2], '|', true)); t.d = Varianti(taglia(c[3], '|', true)); }
    PH = u(); f(ps_, PH); q(pa, PH * D); f(pab, PH); f(pb, PH + 1);      // «è davvero una frase problematica?»: 832 → 96 → 1
  }
  static std::vector<S> taglia(const S& t, char k, bool alto = false) {      // alto: il separatore dentro le graffe non conta
    std::vector<S> o{""}; int g = 0; for (char c : t) { if (alto) g += (c == '{') - (c == '}'); if (c == k && !g) o.push_back(""); else o.back() += c; } if (alto) { std::vector<S> q; for (auto& x : o) { size_t i = x.find_first_not_of(' '), j = x.find_last_not_of(' '); if (i != S::npos) q.push_back(x.substr(i, j - i + 1)); } return q; } return o;
  }
  // ---------- una frase del messaggio ----------
  void pezzo(const float* x, const int* I, int n, bool chiede) {
    std::vector<float> y(D), h(H), z(K); for (int i = 0; i < D; i++) y[i] = (x[i] - mu[i]) / sd[i];
    for (int i = 0; i < H; i++) { float v = 0; const int8_t* w = &a[size_t(i) * D]; for (int j = 0; j < D; j++) v += w[j] * y[j]; h[i] = std::max(0.f, v * sa[i] + ab[i]); }
    for (int i = 0; i < K; i++) { float v = 0; const int8_t* w = &b[size_t(i) * H]; for (int j = 0; j < H; j++) v += w[j] * h[j]; z[i] = v * sb[i] + bb[i]; }
    float v = 1 / std::sqrt(float(std::max(1, n))); for (int k = 0; k < n; k++) { int r = I[k] & (B - 1); if (float e = ss[r] * v) { const int8_t* w = &s[size_t(r) * K]; for (int j = 0; j < K; j++) z[j] += w[j] * e; } }
    float m = *std::max_element(z.begin(), z.end()), t = 0; for (auto& e : z) t += e = std::exp(e - m); for (auto& e : z) e /= t; float g = PH ? pb[PH] : 0; for (int i = 0; i < PH; i++) { float w = 0; const int8_t* r = &pa[size_t(i) * D]; for (int j = 0; j < D; j++) w += r[j] * y[j]; g += pb[i] * std::max(0.f, w * ps_[i] + pab[i]); } P.push_back({z, chiede, 1 / (1 + std::exp(-g))});
  }
  // ---------- tutto il messaggio ----------
  struct Mossa { S s, q; float ps = 0, pq = 0, sapere = 0, pena = 0, brutta = 0; int pezzi = 0; };
  Mossa decidi() const {
    Mossa M; M.pezzi = P.size(); float val = -1;
    for (auto& z : P) {
      float mq = 0, pena = 0; int jq = -1, js = -1; for (int j = 0; j < K; j++) { if (dom[j]) { mq += z.p[j]; if (jq < 0 || z.p[j] > z.p[jq]) jq = j; } else if (js < 0 || z.p[j] > z.p[js]) js = j; if (in(C[j], " triste stanco rabbia litigio ansia solo lutto ")) pena += z.p[j]; if (C[j] == "sapere") M.sapere = std::max(M.sapere, z.p[j]); }
      M.pena = std::max(M.pena, pena); M.brutta = std::max(M.brutta, z.brutta); if (z.chiede || mq > TR) { M.q = C[jq]; M.pq = z.p[jq] / std::max(mq, 1e-9f); } else { float v = z.p[js] / std::max(1 - mq, 1e-9f), w = v * (vago[js] ? .5f : 1.f); if (w > val) { val = w; M.s = C[js]; M.ps = v; } }
    }
    return M;
  }
  // ---------- la risposta ----------
  enum { FILO = 1, DISAGIO = 2, MINORE = 4, SALUTE = 8, NON_SO = 16, DI_ALTRI = 32, NESSUNA = 64, BRUTTA = 128, FORSE = 256, NEUTRA = 512 };      // FILO: poche parole subito dopo una domanda di Joi su un argomento
  bool c_e(const S& l, const S& k) const { auto i = T.find(l); return i != T.end() && i->second.count(k); }
  S di(const S& l, const S& k, bool domanda, double caso) { if (!c_e(l, k)) return ""; auto& t = T[l][k]; auto& v = domanda ? t.d : t.r; return v.forme() ? v.scegli(caso, prima.empty() ? std::vector<S>{} : std::vector<S>{prima}) : ""; }
  static S unisci(const S& a, const S& b) { return a.empty() ? b : b.empty() ? a : a + " " + b; }
  /** «Ho due gatti. E tu?»: la domanda riguarda l'argomento appena raccontato */
  static S e_tu(const S& s) { static const std::map<S, S> M = {{"lavoro", "q_lavoro"}, {"lavoro_fine", "q_lavoro"}, {"lavoro_cerca", "q_lavoro"}, {"studio", "q_studio"}, {"animale", "q_animali"}, {"famiglia", "q_famiglia"}, {"figli", "q_famiglia"}, {"partner", "q_partner"}, {"luogo", "q_dove"}, {"casa", "q_dove"}, {"cibo", "q_piace"}, {"cucina", "q_sai_fare"}, {"sport", "q_piace"}, {"tifo", "q_preferito"}, {"musica", "q_preferito"}, {"suono", "q_sai_fare"}, {"film", "q_preferito"}, {"libri", "q_preferito"}, {"giochi", "q_hobby"}, {"arte", "q_sai_fare"}, {"viaggio", "q_piani"}, {"viaggio_fatto", "q_mai"}, {"piani", "q_piani"}, {"relax", "q_cosafai"}, {"piace", "q_piace"}, {"aspetto", "q_aspetto"}, {"auto", "q_hai"}, {"sto_bene", "q_comestai"}, {"saluto", "q_comestai"}, {"lingue", "q_sai_fare"}, {"natura", "q_piace"}}; auto i = M.find(s); return i == M.end() ? "q_etu" : i->second; }
  struct Uscita { S mossa, s, q, testo; };
  Uscita componi(const S& l, int f, double c1, double c2, double c3) {
    Mossa M = decidi(); Uscita U; S s = M.ps >= TS ? M.s : "", q = M.pq >= TQ ? M.q : ""; bool chiede = !M.q.empty(), vs = s.empty() || in(s, " racconto breve reazione accordo saluto sto_bene ridere grazie nome addio augurio ");
    if (f & (BRUTTA | FORSE)) { U.mossa = U.s = f & BRUTTA ? "brutta" : "brutta_forse"; U.testo = unisci(di(l, U.s, false, c1), di(l, U.s, true, c2)); tema = ""; fila = 0; prima = U.testo; return U; }
    if (f & SALUTE) { if (!chiede) { if (s != "acciacco") s = "racconto"; } else q = "q_salute"; }
    if (f & DI_ALTRI) q = "sapere"; if (f & NESSUNA) q = "", chiede = false;      // «i cani possono mangiare l'uva?» non è una domanda sugli animali di Joi
    if (f & NEUTRA && !chiede) s = "racconto", vs = true;      // potrebbe essere una frase brutta: niente entusiasmo sull'argomento
    if (f & NON_SO && q == "sapere") q = "q_salute";      // chiede un'informazione che le conoscenze non hanno: «non lo so»
    if (f & DISAGIO && in(s, " bella successo ridere reazione accordo sto_bene compleanno piani viaggio partner insieme curioso relax piace ")) s = "racconto", vs = true;
    if (f & MINORE) { if (in(s, " partner insieme ")) s = "racconto", vs = true; if (q == "q_partner") q = "q_sei"; }
    if (q == "sapere") { U.mossa = "sapere"; U.q = q; return U; }
    if (chiede) {
      if (q == "q_etu") q = e_tu(s); if (q.empty()) q = "q_dettagli"; if (!c_e(l, q)) q = "q_dettagli"; bool rich_ = in(q, " compito non_posso storia ");
      if (!vs && !rich_ && q != "q_salute" && P.size() > 1) { U.mossa = "racconto+domanda"; U.testo = unisci(di(l, s, false, c1), di(l, q, false, c2)); tema = ""; }      // prima ciò che ha raccontato, poi la risposta onesta; niente domanda in coda
      else { U.mossa = "domanda"; if (in(s, " saluto sto_bene ")) s = ""; U.testo = unisci(di(l, q, false, c1), di(l, q, true, c2)); }
      U.s = s; U.q = q; fila = 0; if (U.mossa == "domanda") tema = "";
    } else {
      bool filo = f & FILO && vs && !tema.empty() && !in(s, " grazie addio augurio saluto nome "); if (s.empty()) s = f & FILO ? "breve" : "racconto";
      if (filo) { U.mossa = "filo"; U.testo = unisci(di(l, c3 < .5 ? "breve" : "racconto", false, c1), di(l, tema, true, c2)); tema = ""; } else { U.mossa = "racconto"; S r = di(l, s, false, c1), d = fila >= 3 && !vs ? "" : di(l, s, true, c2); fila = d.empty() ? 0 : fila + 1; U.testo = unisci(r, d); tema = vs || d.empty() ? "" : s; }
      U.s = s;
    }
    prima = U.testo; return U;
  }
  // ---------- stato: quali frasi ha già detto, l'ultimo argomento ----------
  S salva() const { S o = tema; for (auto& l : T) for (auto& k : l.second) for (int p = 0; p < 2; p++) { auto& v = p ? k.second.d : k.second.r; if (!v.conta) continue; o += "\n" + l.first + "\t" + k.first + "\t" + (p ? "1" : "0") + "\t" + std::to_string(v.conta); for (size_t q : v.quando) o += "," + std::to_string(q); } return o; }
  void carica(const S& t) { tema = prima = ""; fila = 0; for (auto& l : T) for (auto& k : l.second) for (auto* v : {&k.second.r, &k.second.d}) { v->conta = 0; std::fill(v->quando.begin(), v->quando.end(), 0); } auto R = taglia(t, '\n'); tema = R[0]; for (size_t i = 1; i < R.size(); i++) { auto c = taglia(R[i], '\t'); if (c.size() < 4 || !c_e(c[0], c[1])) continue; auto& x = T[c[0]][c[1]]; auto& v = c[2] == "1" ? x.d : x.r; auto n = taglia(c[3], ','); if (n.size() != v.quando.size() + 1) continue; v.conta = std::strtoul(n[0].c_str(), nullptr, 10); for (size_t j = 1; j < n.size(); j++) v.quando[j - 1] = std::strtoul(n[j].c_str(), nullptr, 10); } }
};
}
