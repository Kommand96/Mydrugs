// Tutte le forme di ogni testo, dal grafo di vg, da leggere una per una. Uso: forme <lingua>     GPL-3.0.
#include "../cpp/varianti.hpp"
#include "../cpp/frasi.hpp"
#include <cstdio>
using namespace joi;
int main(int n, char** v) { size_t tot = 0, mal = 0; for (auto& L : frasi()) { if (n > 1 && L.first != v[1]) continue; for (auto& k : L.second) { Varianti V(k.second); std::vector<std::string> O; V.tutte(O); size_t f = V.forme(); tot += O.size(); if (f != O.size()) { mal++; printf("!! conta %zu, elenco %zu: %s %s\n", f, O.size(), L.first.c_str(), k.first.c_str()); } std::string u, r; int rip = 0; for (int i = 0; i < 40 && O.size() > 1; i++) { r = V.scegli((i * 7919 % 1000) / 1000.); rip += r == u; u = r; } if (rip) { mal++; printf("!! ripetuta di fila %d volte: %s %s\n", rip, L.first.c_str(), k.first.c_str()); } if (n > 1) for (auto& o : O) printf("%s\t%s\n", k.first.c_str(), o.c_str()); } } printf("forme %zu, guasti %zu\n", tot, mal); }
