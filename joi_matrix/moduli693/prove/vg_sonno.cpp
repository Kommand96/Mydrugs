// Quanto conta il cammino di vg nel sonno: a parita' di seme, il legame scelto con il cammino piu' largo e quello scelto con la sola somiglianza diretta; per numero di ricordi. Uso: vg_sonno <ricordi.bin>     GPL-3.0.
#include "../cpp/sonno.hpp"
#include <cstdio>
using namespace joi;
struct Senza : Sonno { std::vector<Legame> valuta2(const std::vector<int>& s, float max = .55f) const { auto o = valuta(s, max); for (auto& l : o) { l.largo = l.diretto; l.punti = l.diretto * (1 - .5f * std::max(0.f, l.diretto)) + .5f * std::max(0.f, l.diretto); } std::sort(o.begin(), o.end(), [](auto& x, auto& y) { return x.punti > y.punti; }); return o; } };
int main(int, char** v) { int taglie[5] = {6, 10, 15, 20, 1000};
  for (int q : taglie) { FILE* f = fopen(v[1], "rb"); int P, d; fread(&P, 4, 1, f); fread(&d, 4, 1, f); int n = 0, div = 0, piu = 0, tn = 0, tp = 0; double dv = 0, ds = 0;
    for (int p = 0; p < P; p++) { int m; fread(&m, 4, 1, f); std::vector<float> X(m * d), S(m), Q(m); fread(X.data(), 4, m * d, f); fread(S.data(), 4, m, f); fread(Q.data(), 4, m, f); Senza Z; Z.caso.seme(p + 1); int mm = std::min(m, q); if (q < 1000 && m < q) continue;
      for (int i = 0; i < mm; i++) { Ricordo r; r.v.assign(&X[i * d], &X[i * d] + d); r.sal = S[i]; Z.R.push_back(r); } Z.prepara(); Sonno::Legame A{-1,-1,0,0,0}, B = A;
      for (int c = 0; c < 4; c++) { Z.giro(VEGLIA, 24); auto s = Z.giro(SOGNO, 24); auto a = Z.valuta(s), b = Z.valuta2(s); for (auto& l : a) tn++, tp += l.largo > l.diretto + 5e-4; if (a.size() && a[0].punti > A.punti) A = a[0]; if (b.size() && b[0].punti > B.punti) B = b[0]; }
      if (A.a < 0) continue; n++; div += A.a != B.a || A.b != B.b; piu += A.largo > A.diretto + 5e-4; dv += A.diretto; ds += B.diretto; }
    fclose(f); printf("ricordi %4d: persone %d; coppie valutate con cammino piu' largo della somiglianza diretta %.0f%%; legame scelto diverso con vg %d/%d (con cammino migliore %d); somiglianza diretta del legame %.2f con vg, %.2f senza\n", q, n, 100. * tp / tn, div, n, piu, dv / n, ds / n); } }
