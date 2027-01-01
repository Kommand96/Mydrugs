// 👎 su una frase: quanto scende il giudizio delle frasi simili e di quelle lontane. Uso: fungiforme_valore <vettori.f32> <d>   GPL-3.0.
#include "../cpp/fungiforme.hpp"
#include <cstdio>
using namespace joi;
int main(int, char** v) {
  FILE* f = fopen(v[1], "rb"); int d = atoi(v[2]); fseek(f, 0, SEEK_END); long N = ftell(f) / 4 / d; rewind(f); std::vector<float> X(N * d); fread(X.data(), 4, N * d, f); fclose(f); Fungiforme F(d); std::fill(F.sd.begin(), F.sd.end(), 0); for (long i = 0; i < N; i++) for (int j = 0; j < d; j++) F.mu[j] += X[i * d + j] / N; for (long i = 0; i < N; i++) for (int j = 0; j < d; j++) F.sd[j] += (X[i * d + j] - F.mu[j]) * (X[i * d + j] - F.mu[j]) / N; for (auto& s : F.sd) s = std::sqrt(s) + 1e-6f;
  Caso c; c.seme(3); double S[6] = {0}, Q[6] = {0}; const double T[7] = {-2, .3, .5, .7, .8, .9, 1.01}; for (int g = 0; g < 150; g++) { long p = c.fra(N); Valore V(2000); V.dopamina(F.etichetta(&X[p * d]), -1); double giu = V.giudizio(F.etichetta(&X[p * d])); for (long i = 0; i < N; i++) { if (i == p) continue; double s = 0; for (int j = 0; j < d; j++) s += X[i * d + j] * X[p * d + j]; int b = 0; while (b < 5 && s >= T[b + 1]) b++; if (b < 2 && c.u() > .003f) continue; if (b == 2 && c.u() > .05f) continue; S[b] += V.giudizio(F.etichetta(&X[i * d])) / giu; Q[b]++; } }
  for (int b = 0; b < 6; b++) printf("coseno %.1f…%.1f: %.3f del calo della frase giudicata (%.0f frasi)\n", std::max(-1., T[b]), T[b + 1], Q[b] ? S[b] / Q[b] : 0, Q[b]);
}
