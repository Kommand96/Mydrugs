// Protocollo B2 e B4 (Joi 6.9.7), con il corpo vero e pagina_nat.c (vedi strumenti/vita_nat.sh). GPL-3.0.
// scelta697 scegli <rete> <seme da> <a> <politica 0 rete|1 a caso|2 fissa>        una riga per movimento: seme movimento politica caduta tolto joule durata errore
// QUALI=1 (predefinito, come nella pagina, dove si cammina solo verso una meta): pose; 3: anche camminate libere. PRUD: prudenza
// scelta697 correggi <rete> <seme da> <a> <kg in mano> <pendenza del pavimento, gradi>    una riga per movimento: seme movimento e gli errori di previsione con e senza la correzione
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include <stdio.h>
#include <stdlib.h>
static unsigned long long st; static double U(void) { st += 0x9E3779B97F4A7C15ULL; unsigned long long z = st; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return ((z ^ (z >> 31)) >> 11) * (1.0 / 9007199254740992.0); }
static char pesi[1 << 22];
int main(int n, char** v) {
  (void)n; int correggi = !strcmp(v[1], "correggi"); FILE* f = fopen(v[2], "rb"); int np = (int)fread(pesi, 1, sizeof pesi, f); fclose(f); if (jp_carica() <= 0) return 1; const int quali = getenv("QUALI") ? atoi(getenv("QUALI")) : 1; int da = atoi(v[3]), a = atoi(v[4]), pol = correggi ? 1 : atoi(v[5]);
  if (correggi) { double kg = atof(v[5]), g = atof(v[6]) * M_PI / 180; int b = mj_name2id(M, mjOBJ_BODY, "thirdmc_r"); double k = (M->body_mass[b] + kg) / M->body_mass[b]; M->body_mass[b] += kg; for (int i = 0; i < 3; i++) M->body_inertia[3 * b + i] *= k; mjData* d = mj_makeData(M); mj_setConst(M, d); mj_deleteData(d); M->opt.gravity[1] = -9.81 * sin(g); M->opt.gravity[2] = -9.81 * cos(g); }
  for (int s = da; s < a; s++) {
    st = (unsigned long long)s * 7919 + 99; for (int i = 0; i < 4; i++) U(); if (!jv_pesi(pesi, np, (unsigned)s)) return 2; if (!jv_avvia(0, 0, 0)) return 3; double b[7], fa[7] = {0}; if (U() < .5) for (int r = 0; r < 7; r++) fa[r] = .5 * U() * (U() < .6); je_metti_fatica(EN, fa); joi_tetto(S, je_tetto(EN)); for (int r = 0; r < 7; r++) b[r] = U() < .5 ? .1 * U() : .4 + .6 * U(); int vivo = 1; for (int i = 0; i < 40 && vivo; i++) vivo = jv_passo();
    for (int k = 0; k < (correggi ? 12 : 8) && vivo; k++) {
      JoiMovimento m; double senza[JQ_N]; memset(&m, 0, sizeof m); int neutra = 1; for (int i = 0; i < JM_N; i++) if (fabs(POSA[i]) > .02) neutra = 0;
      if (pol == 0) { mju_copy(punto_, b, 7); jv_decidi(.5, getenv("PRUD") ? atof(getenv("PRUD")) : 1.6, quali, 192); int t = 0; do vivo = jv_passo(); while (vivo && PE.attivo && ++t < 200); if (!MV.attivo) { if (!neutra) { memset(m.meta, 0, sizeof m.meta); m.T = 1.2; comincia(&m, NULL); } else { for (int i = 0; i < 50 && vivo; i++) vivo = jv_passo(); printf("%d %d %d niente\n", s, k, pol); continue; } } }
      else { if (pol == 1) jq_caso(PV, POSA, correggi ? 1 : quali, b, &m); else { int r = 0; for (int i = 1; i < 7; i++) if (b[i] > b[r]) r = i; m.T = 1.2; if (neutra) { if (r == 0 && (quali & 2)) { m.tipo = 1; m.passi = 6; m.lungo = .2; m.td = JP_DOPPIO; m.tp = JP_SINGOLO; } else if (r <= 2) m.meta[2] = .2; else if (r == 3) m.meta[3] = .5; else if (r == 4) m.meta[7] = m.meta[11] = 1.2; else m.meta[9] = m.meta[13] = 1.5; } }
        double e[JE_USCITE]; je_leggi(EN, e); if (correggi) { jq_correggi(PV, 0); jq_prevedi(PV, POSA, &m, e + 8, senza, NULL); jq_correggi(PV, 1); } comincia(&m, NULL); if (m.tipo) jp_cammina(PM, m.passi, m.lungo, m.gira); }
      int r = 1, t = 0; while (MV.attivo && t++ < 9500) { r = jv_passo(); if (!r) break; } vivo = r != 0; double* q = MV.vero;
      if (correggi) { if (vivo) { printf("%d %d", s, k); for (int i = 1; i < JQ_N; i++) { double c = i == JQ_FATICA ? 1 : 0; (void)c; printf(" %.4f %.4f", fabs(log((MV.prev[i] + .5) / (q[i] + .5))), fabs(log((senza[i] + .5) / (q[i] + .5)))); } printf("\n"); } }
      else { static const double RIPOSO[7] = {6, 6, 5, 12, 2, .5, .2}, E0[7] = {60, 60, 60, 60, 40, 15, 4}; double tolto = 0; for (int i = 0; i < 7; i++) tolto += b[i] * (1 - exp(-fmax(0, q[JQ_W0 + i] - RIPOSO[i]) * q[JQ_DURATA] / E0[i])); printf("%d %d %d %d %.4f %.1f %.2f %.2f %d\n", s, k, pol, !vivo, tolto, q[JQ_W] * q[JQ_DURATA], q[JQ_DURATA], q[JQ_ERRORE], MV.tipo); } fflush(stdout); } }
  return 0; }
