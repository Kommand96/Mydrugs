#include "../cpp/varianti.hpp"
#include <iostream>
#include <map>
int main() {
  joi::Varianti v({"Va bene{, {n}|}: te lo {ricordo|dico io} {q}.", "Va bene{, {n}|}: {q} te lo ricordo io.", "D'accordo{, {n}|}, ci penso io: {q}."});
  std::vector<std::string> T; v.tutte(T); std::cout << "nodi " << v.g.get_node_count() << " archi " << v.g.get_edge_count() << " forme " << v.forme() << " elencate " << T.size() << "\n"; for (auto& t : T) std::cout << "  " << t << "\n";
  std::map<std::string, int> C; double c = .1; for (int i = 0; i < 24; i++) { c = std::fmod(c * 7.13 + .37, 1); auto s = v.scegli(c); C[s]++; if (i < 8) std::cout << i << " " << s << "\n"; } std::cout << "diverse in 24: " << C.size() << "\n"; int mx = 0; for (auto& x : C) mx = std::max(mx, x.second); std::cout << "la piu' ripetuta: " << mx << "\n";
}
