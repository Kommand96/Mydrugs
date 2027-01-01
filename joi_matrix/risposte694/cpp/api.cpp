// Joi 6.9.4 — api.cpp: le funzioni dei moduli che la pagina chiama dal WebAssembly. Testi in UTF-8; campi separati da \x1f, righe da \x1e. GPL-3.0.
#include "varianti.hpp"
#include "frasi.hpp"
#include "quando.hpp"
#include "curiosita.hpp"
#include "iniziativa.hpp"
#include "fungiforme.hpp"
#include "sonno.hpp"
#include "risposte.hpp"
#include <cmath>
#include <emscripten/emscripten.h>
#include <memory>
#define E extern "C" EMSCRIPTEN_KEEPALIVE
using namespace joi; using S = std::string; static S esce; static const char* da(S s) { esce = std::move(s); return esce.c_str(); }
static std::vector<S> dividi(const S& s, char c) { std::vector<S> v(1); for (char q : s) if (q == c) v.emplace_back(); else v.back() += q; return v; } static S unisci(const std::vector<S>& v, char c) { S o; for (size_t i = 0; i < v.size(); i++) { if (i) o += c; o += v[i]; } return o; } static S n(double x) { char b[32]; snprintf(b, 32, "%.10g", x); return b; }
// ---------- testi ----------
static std::map<S, std::unique_ptr<Varianti>> VA; static void cambia(S& s, const S& a, const S& b) { size_t i = 0; while ((i = s.find(a, i)) != S::npos) { s.replace(i, a.size(), b); i += b.size(); } }
E const char* j_frase(const char* l, const char* k, double caso, const char* valori) { auto& T = frasi(); auto L = T.count(l) ? T.find(l) : T.find("en"); auto K = L->second.find(k); if (K == L->second.end()) return da(""); auto& V = VA[L->first + S("/") + k]; if (!V) V.reset(new Varianti(K->second)); S s = V->scegli(caso); for (auto& r : dividi(valori, '\x1e')) { size_t i = r.find('='); if (i != S::npos) cambia(s, "{" + r.substr(0, i) + "}", r.substr(i + 1)); } cambia(s, "{n}", ""); return da(s); }
E const char* j_quando(const char* l, double t, double ora, int con) { return da(quando_testo(l, (long)t, (long)ora, con)); }
E int j_forme(const char* l) { int c = 0; auto& T = frasi(); for (auto& k : T.at(T.count(l) ? l : "en")) { Varianti v(k.second); c += v.forme(); } return c; }
// ---------- memoria prospettica ----------
static Prospettiva PR; static S riga(const Impegno& e) { return unisci({n(e.id), n(e.tipo), n(e.stato), n(e.quando), n(e.creato), e.lingua, e.etichetta, e.frase, unisci(e.stem, ' '), unisci(e.tema, ' '), n(e.spostato)}, '\x1f'); } static S righe(const std::vector<int>& I) { S o; for (int i : I) if (auto* e = PR.di(i)) o += (o.empty() ? "" : "\x1e") + riga(*e); return o; }
E const char* p_leggi(const char* t, const char* l, double ora) { Prospettiva::resto = ora > std::floor(ora); auto r = PR.leggi(t, l, (long)ora); S q = righe(r.id); if (r.che == "quando") q = PR.bozza; return da(r.che + "\x1d" + q); }
E const char* p_scaduti(double ora, int sess, const char* t, const char* l) { return da(righe(PR.scaduti((long)ora, sess, t, l))); }
E void p_segna(int id, int stato) { if (auto* e = PR.di(id)) e->stato = stato; }
E const char* p_vicini(double ora, double entro) { std::vector<int> v; for (auto& e : PR.R) if (e.stato == ATTIVO && e.tipo == DOPO && e.quando > ora && e.quando - 1200 <= ora + entro) v.push_back(e.id); return da(righe(v)); }
E const char* p_salva() { S o; for (auto& e : PR.R) o += (o.empty() ? "" : "\x1e") + riga(e); return da(o); }
E void p_carica(const char* s) { PR = Prospettiva(); if (!*s) return; for (auto& r : dividi(s, '\x1e')) { auto c = dividi(r, '\x1f'); if (c.size() < 11) continue; Impegno e{atoi(c[0].c_str()), atoi(c[1].c_str()), atoi(c[2].c_str()), atol(c[3].c_str()), atol(c[4].c_str()), c[5], c[6], c[7], {}, {}}; for (auto& x : dividi(c[8], ' ')) if (!x.empty()) e.stem.push_back(x); for (auto& x : dividi(c[9], ' ')) if (!x.empty()) e.tema.push_back(x); e.spostato = atoi(c[10].c_str()); PR.R.push_back(e); PR.prossimo = std::max(PR.prossimo, e.id + 1); } }
E int p_attivi() { int c = 0; for (auto& e : PR.R) c += e.stato == ATTIVO; return c; }
// ---------- curiosita' ----------
static Curiosita CU; static bool cper; static float cinfo;
E int c_leggi(const char* t, const char* l, double ora) { return CU.leggi(t, l, (long)ora); }
E int c_scegli(const char* t, const char* l, double ora, int minore, double caso) { return CU.scegli(t, l, (long)ora, minore, caso, &cper, &cinfo); }
E int c_pertinente() { return cper; } E double c_info() { return cinfo; } E double c_basta() { return CU.basta; } E const char* c_att(int a) { return CU_ATT[a]; } E void c_fatta(int a, double ora) { CU.fatta(a, (long)ora); } E void c_lascia() { CU.attesa = -1; } E int c_attesa() { return CU.attesa; } E int c_note() { int k = 0; for (int a = 0; a < 16; a++) k += CU.nota[a] != -1; return k; }
E double c_incertezza() { float H[16]; CU.entropie(H); double s = 0; for (int a = 0; a < 16; a++) if (CU.nota[a] == -1) s += H[a]; return s; }
E const char* c_salva() { std::vector<S> v; for (int a = 0; a < 16; a++) v.push_back(n(CU.nota[a]) + "," + n(CU.chiesta[a]) + "," + n(CU.volte[a])); v.push_back(n(CU.attesa)); v.push_back(n(CU.basta)); v.push_back(n(CU.fatte)); v.push_back(n(CU.risposte)); return da(unisci(v, '\x1f')); }
E void c_carica(const char* s) { CU.azzera(); auto v = dividi(s, '\x1f'); if (v.size() < 20) return; for (int a = 0; a < 16; a++) { auto q = dividi(v[a], ','); if (q.size() == 3) CU.nota[a] = atoi(q[0].c_str()), CU.chiesta[a] = atol(q[1].c_str()), CU.volte[a] = atoi(q[2].c_str()); } CU.attesa = atoi(v[16].c_str()); CU.basta = atol(v[17].c_str()); CU.fatte = atoi(v[18].c_str()); CU.risposte = atoi(v[19].c_str()); }
// ---------- agenti CTCS-HRRL ----------
static std::vector<std::unique_ptr<CTCS>> AG; static float Zp[64], Zd[64], Pt[32];
E int a_crea(int o, int e, int a, int h, double seme, double gamma, double eps, double lr, double drop) { auto* q = new CTCS(o, e, a, h, (uint64_t)seme); q->gamma = gamma; q->eps = eps; q->lrF = q->lrJ = lr; q->drop = drop; AG.emplace_back(q); return AG.size() - 1; }
E float* a_z() { return Zp; } E float* a_z2() { return Zd; } E float* a_punti() { return Pt; }
E int a_scegli(int i, int ammesse) { bool e; int a = AG[i]->scegli(Zp, ammesse, Pt, &e); return e ? a + 1000 : a; }
E void a_impara(int i, int a) { AG[i]->impara(Zp, a, Zd); } E double a_spinta(int i) { return AG[i]->spinta(Zp); } E double a_valore(int i) { return AG[i]->valore(Zp, nullptr, nullptr, nullptr); } E double a_perdita(int i, int j) { return j ? AG[i]->perdJ : AG[i]->perdF; } E float* a_peso(int i) { return AG[i]->peso.data(); } E void a_eps(int i, double e) { AG[i]->eps = e; } E void a_equa(int i) { AG[i]->prove.assign(AG[i]->nA, 0); } E int a_ripassa(int i, int q) { return AG[i]->ripassa(q); } E int a_vissute(int i) { return AG[i]->reg.size(); }
static std::vector<int16_t> PQ; E int a_numeri(int i) { return AG[i]->F.P.size() + AG[i]->J.P.size(); } E int16_t* a_pesi(int i) { PQ.clear(); for (auto* R : {&AG[i]->F, &AG[i]->J}) for (float x : R->P) PQ.push_back((int16_t)std::lround(std::max(-7.99f, std::min(7.99f, x)) * 4096)); return PQ.data(); }
E void a_carica(int i, const int16_t* p) { for (auto* R : {&AG[i]->F, &AG[i]->J}) for (float& x : R->P) x = *p++ / 4096.f; }
// ---------- iniziativa ----------
static Iniziativa IN; static float I0[10]; static bool Iha = false; static int Ivolte = 0;
E int i_turno(int ag, int domanda, int triste, double lung, int risposta, double pert, double nov, int pens, int ammesse, int impara) { std::memcpy(I0, IN.z, sizeof I0); int a0 = IN.ultima; Segnali s; s.domanda = domanda; s.triste = triste; s.lung = lung; s.risposta = risposta; s.pertinenza = pert; s.novita = nov; s.pensiero = pens; IN.passo(s); if (Iha && impara) AG[ag]->impara(I0, a0, IN.z); Iha = true; Ivolte++; IN.ultima = 0; std::memcpy(Zp, IN.z, sizeof I0); return AG[ag]->scegli(IN.z, ammesse | 1, Pt); }
E void i_fatto(int a) { IN.ultima = a; } E float* i_z() { return IN.z; } E int i_volte() { return Ivolte; } E void i_azzera() { IN.azzera(); Iha = false; Ivolte = 0; } E void i_carica(int ultima, int volte) { IN.ultima = ultima; Ivolte = volte; Iha = volte > 0; } E int i_ultima() { return IN.ultima; }
// ---------- corpo fungiforme ----------
static std::unique_ptr<Fungiforme> FU; static std::unique_ptr<Alfa3> FN[2]; static std::unique_ptr<Valore> FV; static std::vector<uint8_t> FB;
E void f_azzera() { FN[0].reset(new Alfa3(2000, 0, .02f)); FN[1].reset(new Alfa3(2000, 0, .005f)); FV.reset(new Valore(2000)); }
E void f_crea(int d, const float* mu, const float* sd) { FU.reset(new Fungiforme(d)); FU->mu.assign(mu, mu + d); FU->sd.assign(sd, sd + d); f_azzera(); }
/** per ogni vettore: novita' nel filtro k e giudizio. vista ≠ 0: lo registra come visto */
E void f_guarda(const float* X, int m, int k, float* nov, float* giu) { for (int i = 0; i < m; i++) { auto& t = FU->etichetta(X + size_t(i) * FU->d); if (nov) nov[i] = FN[k]->novita(t); if (giu) giu[i] = FV->giudizio(t); } }
E void f_vista(const float* x, int k) { FN[k]->vista(FU->etichetta(x)); } E void f_dopamina(const float* x, double r) { FV->dopamina(FU->etichetta(x), r); }
E uint8_t* f_salva() { FB.clear(); for (auto* w : {&FN[0]->w, &FN[1]->w, &FV->avv, &FV->evi}) for (float x : *w) FB.push_back((uint8_t)std::lround(std::max(0.f, std::min(1.f, x)) * 255)); return FB.data(); } E int f_byte() { return 8000; }
E void f_carica(const uint8_t* b) { for (auto* w : {&FN[0]->w, &FN[1]->w, &FV->avv, &FV->evi}) for (float& x : *w) x = *b++ / 255.f; }
// ---------- sonno ----------
/** X: n vettori di d numeri; sal: carica di ognuno. Torna il legame migliore (a, b, quanto regge, somiglianza diretta) e la varieta' dei tre stati */
E const char* s_notte(const float* X, int m, int d, const float* sal, double seme) { Sonno Z; Z.caso.seme((uint64_t)seme); for (int i = 0; i < m; i++) { Ricordo r; r.v.assign(X + size_t(i) * d, X + size_t(i + 1) * d); r.sal = sal[i]; Z.R.push_back(r); } Z.prepara(); auto L = Z.dormi(); S v; for (int s = 0; s < 3; s++) { auto G = Z.giro(s, 40); std::sort(G.begin(), G.end()); v += "\x1f" + n((std::unique(G.begin(), G.end()) - G.begin()) / (double)std::max(1, std::min(m, 40))); } return da(n(L.a) + "\x1f" + n(L.b) + "\x1f" + n(L.largo) + "\x1f" + n(L.diretto) + v); }
// ---------- 6.9.4: argomenti e risposte ----------
static Risposte RI; E int r_carica(const uint8_t* p) { RI.leggi(p); return RI.K; } E int r_ingressi() { return RI.D; } E void r_nuovo() { RI.P.clear(); } E void r_pezzo(const float* x, const int* i, int n, int chiede) { RI.pezzo(x, i, n, chiede); }
E const char* r_decidi() { auto m = RI.decidi(); return da(unisci({m.s, n(m.ps), m.q, n(m.pq), n(m.sapere), n(m.pena), n(m.brutta)}, '\x1f')); }
E const char* r_componi(const char* l, int f, double a, double b, double c) { auto u = RI.componi(l, f, a, b, c); return da(unisci({u.mossa, u.s, u.q, u.testo}, '\x1f')); }
E const char* r_salva() { return da(RI.salva()); } E void r_stato(const char* s) { RI.carica(s); } E void r_soglie(double q, double s, double f) { RI.TQ = q; RI.TS = s; RI.TR = f; }
E const char* r_forme(const char* l) { S o; for (auto& k : RI.T[l]) for (auto* v : {&k.second.r, &k.second.d}) for (auto& x : v->F) o += k.first + (v == &k.second.d ? "?" : "") + "\x1f" + x + "\x1e"; return da(o); }
