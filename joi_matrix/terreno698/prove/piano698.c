// stesse camminate e spinte in piano: stampa un riassunto esatto dello stato
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include <stdint.h>
int main(void) { if (jp_carica() <= 0) return 1; for (int s = 1; s <= 6; s++) { if (!jv_avvia(0, 0, 0)) return 2; srand(s); uint64_t h = 1469598103934665603ull; int r = 1, c = 0; mjData* d = joi_dati(S); for (; c < 100; c++) { jv_passo(); if (s == 1) fwrite(d->qpos, 8, M->nq, stderr); } double a = 6.28 * rand() / RAND_MAX, D = 1 + 1.5 * rand() / RAND_MAX; jv_vai(D * sin(a), -D * cos(a), s % 2 ? 0 : .17, .13); for (; c < 3000 && r; c++) { if (s == 6 && c == 400) { E.spinta = 1; E.t0 = d->time; E.dur = .2; E.f[0] = 400; } r = jv_passo(); if (s == 1 && c < 700) fwrite(d->qpos, 8, M->nq, stderr); for (int i = 0; i < M->nq; i++) { uint64_t u; memcpy(&u, &d->qpos[i], 8); h = (h ^ u) * 1099511628211ull; } } printf("%d r %d c %d %.17g %.17g %016llx\n", s, r, c, d->qpos[0], d->qpos[1], (unsigned long long)h); E.spinta = 0; } return 0; }
