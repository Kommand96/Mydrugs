// che cosa succede nei secondi dopo l'arrivo: dopo x y L g
#define EMSCRIPTEN_KEEPALIVE
#include "pagina_nat.c"
#include <stdio.h>
int main(int n, char** v) { if (jp_carica() <= 0) return 1; double giro = getenv("GIRO") ? atof(getenv("GIRO")) : 0; jv_avvia(0, 0, giro); for (int i = 0; i < 50; i++) jv_passo(); if (v[1][0] == 'c') jv_cammina(atoi(v[2]), atof(v[3]), atof(v[4])); else jv_vai(atof(v[1]), atof(v[2]), .22, .2);
  double u[16]; int fine = 0, r = 1; for (int k = 0; k < 6000; k++) { r = jv_passo(); jp_stato(PM, u); if (r == 2) { printf("arrivata a %.2f s\n", k * .01); fine = k; } if (r == 0) { printf("CADUTA a %.2f s (%.2f dopo l'arrivo)\n", k * .01, fine ? (k - fine) * .01 : -1); return 0; }
    if (fine && (k - fine) % 25 == 0) printf("  +%.2f stato %g passo %g restano %g xy %.3f %.3f giro %.3f dcm %.4f\n", (k - fine) * .01, u[0], u[1], u[2], u[3], u[4], u[5], u[6]); if (fine && k - fine > 800) break; } return 0; }
