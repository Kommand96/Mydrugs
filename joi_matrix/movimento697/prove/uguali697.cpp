// La rete in C++ prevede gli stessi numeri di Python?  uguali697 <rete> < righe delle esperienze   (vedi uguali697.py)
#include "../../motore_c/joi_previsione.h"
#include <cstdio>
#include <cstring>
#include <vector>
int main(int, char** v) { FILE* f = fopen(v[1], "rb"); std::vector<char> b(1 << 22); int n = (int)fread(b.data(), 1, b.size(), f); fclose(f); JoiPrevisione* q = jq_crea(b.data(), n, 1); if (!q) return 1; double x[44]; char r[4096];
  while (fgets(r, sizeof r, stdin)) { char* p = r; int k = 0, l; while (k < 44 && sscanf(p, "%lf%n", &x[k], &l) == 1) { p += l; k++; } if (k < 44) continue; JoiMovimento m; memset(&m, 0, sizeof m); m.tipo = (int)x[2]; for (int i = 0; i < JM_N; i++) m.meta[i] = x[17 + i]; m.T = x[31]; m.passi = (int)x[32]; m.lungo = x[33]; m.gira = x[34]; m.td = x[35]; m.tp = x[36]; double u[JQ_N]; jq_prevedi(q, x + 3, &m, x + 37, u, 0); for (double z : u) printf("%.7g ", z); puts(""); } return 0; }
