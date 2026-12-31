// Le piste per tarare il cammino: pista "<comando>" con i parametri in PARS (indice=valore,…). Stampa: sopravvissuto (frazione), riuscito, media di log10 dello scarto massimo del DCM a finestre di mezzo secondo
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include <stdio.h>
#include <string.h>
int main(int n, char** v) { if (jp_carica() <= 0) return 1; double giro = getenv("GIRO") ? atof(getenv("GIRO")) : 0; jv_avvia(0, 0, giro); double* par = jp_par(PM); char* e = getenv("PARS"); if (e) for (char* t = strtok(strdup(e), ","); t; t = strtok(NULL, ",")) { int i; double w; if (sscanf(t, "%d=%lf", &i, &w) == 2) par[i] = w; }
  for (int i = 0; i < 50; i++) jv_passo(); char c[8]; double a[4], T; if (v[1][0] == 'c') { sscanf(v[1], "c %lf %lf %lf", a, a + 1, a + 2); jv_cammina((int)a[0], a[1], a[2]); T = 2.5 + .8 * a[0]; } else { sscanf(v[1], "%lf %lf %lf %lf", a, a + 1, a + 2, a + 3); int k = jv_vai(a[0], a[1], a[2], a[3]); T = 2.5 + .8 * k; }
  double z = 0, m = 0, u[16], T0 = 0; int nz = 0, r = 1, k = 0, arrivo = 0, salvi = 0, prima = 0; T += 4;      // dopo l'arrivo si guardano altri 4 secondi: restare in piedi conta quanto arrivare
  for (; k < 4500; k++) { r = jv_passo(); jp_stato(PM, u); if (arrivo && u[0] == 2 && prima != 2) salvi++; prima = (int)u[0]; m = fmax(m, u[6]); if (k % 50 == 49) { z += log10(fmin(fmax(m, .003), .3)); nz++; m = 0; } if (r == 2 && !arrivo) { arrivo = k; T0 = k * .01; } if (!r || (arrivo && k - arrivo >= 400)) break; }
  double t = k * .01; int ok = r && arrivo; if (!ok) { int resta = (int)((T - t) / .5); for (int i = 0; i < resta; i++) { z += log10(.3); nz++; } } printf("%.3f %d %.4f %.1f\n", ok ? 1 : fmin(t / T, .97), ok, z / nz, t); fprintf(stderr, "arrivo %.2f passi di recupero dopo %d %s\n", T0, salvi, ok ? "" : arrivo ? "CADUTA DOPO" : "CADUTA"); return 0; }
