// Joi 6.9.6 — api.cpp: RL-ARD per la pagina e per il worker del corpo (WebAssembly). GPL-3.0.
#include "rlard.hpp"
#include <emscripten/emscripten.h>
#include <memory>
#define E extern "C" EMSCRIPTEN_KEEPALIVE
using namespace joi;
static std::vector<std::unique_ptr<RLARD>> R; static Sorte C; static double val[32], P[32]; static Esito es;
E void d_seme(double s) { C.seme((uint64_t)s); }
E int d_nuova(int opz, int cont, double alfa, double a, double t0, double V0, double wd, double ws, double scadenza) { auto* r = new RLARD(opz, cont); r->p.alfa = alfa; r->p.a = a; r->p.t0 = t0; r->p.V0 = V0; r->p.wd = wd; r->p.ws = ws; if (scadenza > 0) r->p.scadenza = scadenza; R.emplace_back(r); return R.size() - 1; }
E double* d_valori() { return val; } E double* d_prob() { return P; } E double* d_Q(int k) { return R[k]->Q.data(); } E int* d_prove(int k) { return R[k]->prove.data(); } E int d_quanti(int k) { return R[k]->Q.size(); }
/** gara fra le opzioni ammesse (bit). In valori: cio' che si sa gia' di ogni opzione; si somma Q del contesto. fa e fV: quanto cambiano soglia e urgenza (velocita' contro accuratezza) */
E int d_scegli(int k, int cont, int ammesse, double fa, double fV) { auto& r = *R[k]; std::vector<int> L; double q[32]; for (int i = 0; i < r.nOpz; i++) { q[i] = val[i] + r.q(cont)[i]; if (ammesse >> i & 1) L.push_back(i); } if (L.empty()) return -1; Parametri p = r.p; p.a *= fa; p.V0 *= fV; r.g.prepara(q, L, p); es = r.g.corri(C, q); return es.scelta; }
E double d_tempo() { return es.tempo; } E int d_scaduta() { return es.scaduta; }
/** dopo d_scegli: probabilita' di ogni opzione (in d_prob, nell'ordine delle ammesse) e tempo atteso */
E double d_attese(int k) { return R[k]->g.probabilita(P, 80); }
/** deriva dell'accumulatore piu' lento dell'opzione i-esima fra le ammesse: quello che decide quando arriva */
E double d_deriva(int k, int i) { auto& g = R[k]->g; double m = INFINITO; for (int j = 0; j < g.n; j++) if (g.usa(i, j)) m = std::min(m, g.V[i * g.n + j]); return m; }
E double d_impara(int k, int cont, int opz, double premio) { return R[k]->impara(cont, opz, premio); }
E void d_azzera(int k) { std::fill(R[k]->Q.begin(), R[k]->Q.end(), 0.0); std::fill(R[k]->prove.begin(), R[k]->prove.end(), 0); }
E void d_parametro(int k, int che, double x) { double* q[] = {&R[k]->p.alfa, &R[k]->p.a, &R[k]->p.t0, &R[k]->p.V0, &R[k]->p.wd, &R[k]->p.ws, &R[k]->p.scadenza}; *q[che] = x; }
