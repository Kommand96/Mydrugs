// Joi 6.9.8 — vedi joi_terreno.h.  GPL-3.0.
#include "joi_terreno.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <mujoco/mujoco.h>
#include "engine/engine_collision_driver.h"
int jt_attivo = 0;
static struct { int nx, ny; double x0, y0, c, gx, gy; float* h; unsigned char* m; int uno; } T;
// attrito di un piede con la suola, o della pelle, sui materiali di un'isola: valori medi da manuale; cedimento: tempo (s) con cui il suolo riprende, 0,02 = duro
static struct { const char* nome; double mu, cede; } MAT[JT_MATERIALI] = {
  {"roccia", 1.0, .02}, {"erba", .75, .025}, {"terra", .8, .025}, {"sabbia", .6, .045}, {"sabbia bagnata", .7, .03}, {"fango", .4, .05}, {"roccia bagnata", .5, .02}, {"legno", .7, .02}, {"neve", .3, .05}};
const char* jt_nome(int k) { return k >= 0 && k < JT_MATERIALI ? MAT[k].nome : ""; }
void jt_attrito_di(int k, double mu, double cede) { if (k >= 0 && k < JT_MATERIALI) { MAT[k].mu = mu; MAT[k].cede = cede; } }

static inline double fino(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
static inline void pesi(double t, double* w, double* d) {      // Catmull–Rom: passa per i punti, derivata continua
  double t2 = t * t, t3 = t2 * t;
  w[0] = -.5 * t + t2 - .5 * t3; w[1] = 1 - 2.5 * t2 + 1.5 * t3; w[2] = .5 * t + 2 * t2 - 1.5 * t3; w[3] = -.5 * t2 + .5 * t3;
  d[0] = -.5 + 2 * t - 1.5 * t2; d[1] = -5 * t + 4.5 * t2; d[2] = .5 + 4 * t - 4.5 * t2; d[3] = -t + 1.5 * t2;
}
double jt_quota(double x, double y, double* n) {
  double z = 0, gx = 0, gy = 0;
  if (jt_attivo == 1) { gx = T.gx; gy = T.gy; z = gx * x + gy * y; }
  else if (jt_attivo == 2) {
    double u = fino((x - T.x0) / T.c, 0, T.nx - 1.000001), v = fino((y - T.y0) / T.c, 0, T.ny - 1.000001); int i = (int)u, j = (int)v; double a[4], da[4], b[4], db[4]; pesi(u - i, a, da); pesi(v - j, b, db);
    for (int r = 0; r < 4; r++) { int jj = j - 1 + r; jj = jj < 0 ? 0 : jj >= T.ny ? T.ny - 1 : jj; const float* h = T.h + (size_t)jj * T.nx; double s = 0, ds = 0;
      for (int k = 0; k < 4; k++) { int ii = i - 1 + k; ii = ii < 0 ? 0 : ii >= T.nx ? T.nx - 1 : ii; s += a[k] * h[ii]; ds += da[k] * h[ii]; }
      z += b[r] * s; gx += b[r] * ds; gy += db[r] * s; }
    gx /= T.c; gy /= T.c;
  }
  if (n) { double k = 1 / sqrt(1 + gx * gx + gy * gy); n[0] = -gx * k; n[1] = -gy * k; n[2] = k; }
  return z;
}
double jt_media(double x, double y, double r, double* g) {
  if (jt_attivo < 2) { if (g) { g[0] = jt_attivo ? T.gx : 0; g[1] = jt_attivo ? T.gy : 0; } return jt_attivo ? T.gx * x + T.gy * y : 0; }
  // dodici punti su due cerchi più il centro, con peso che cala verso il bordo; pendenza ai minimi quadrati
  double z = 1.5 * jt_quota(x, y, NULL), w = 1.5, a = 0, b = 0, q = 0;
  for (int c = 1; c <= 2; c++) for (int k = 0; k < 6; k++) { double t = M_PI / 3 * k + (c == 2) * M_PI / 6, d = r * c / 2, p = c == 1 ? 1 : .6, dx = d * cos(t), dy = d * sin(t), h = jt_quota(x + dx, y + dy, NULL); z += p * h; w += p; a += p * dx * h; b += p * dy * h; q += p * dx * dx; }
  if (g) { g[0] = a / q; g[1] = b / q; } return z / w;
}
static int materiale(double x, double y) {
  if (jt_attivo != 2 || !T.m) return T.uno;
  int i = (int)fino((x - T.x0) / T.c + .5, 0, T.nx - 1), j = (int)fino((y - T.y0) / T.c + .5, 0, T.ny - 1), k = T.m[(size_t)j * T.nx + i]; return k < JT_MATERIALI ? k : 0;
}
double jt_attrito(double x, double y) { return jt_attivo ? MAT[materiale(x, y)].mu : 1; }

// ---- i contatti: ogni figura del corpo è fatta di sfere e ellissoidi; ognuno tocca il piano tangente al suolo nel punto più vicino
static mjfCollision era_sfera = 0, era_capsula = 0, era_ellisse = 0;
static int palla(mjPreContact* con, double margine, const double* c, double r) {
  double n[3], z = jt_quota(c[0], c[1], n), d = (c[2] - z) * n[2];
  if (d > r + margine + .12) return 0;                       // lontana comunque sia fatto il suolo qui sotto
  if (jt_attivo == 2) for (int g = 0; g < 2; g++) { double x = c[0] - d * n[0], y = c[1] - d * n[1]; z = jt_quota(x, y, n); d = (c[0] - x) * n[0] + (c[1] - y) * n[1] + (c[2] - z) * n[2]; }
  if (d > r + margine) return 0;
  con->dist = d - r; double k = -con->dist / 2 - r; for (int i = 0; i < 3; i++) { con->normal[i] = n[i]; con->tangent[i] = 0; con->pos[i] = c[i] + k * n[i]; } return 1;
}
static int sfera(const mjModel* m, mjData* d, mjPreContact* con, int g1, int g2, mjtNum margine) {
  return jt_attivo ? palla(con, margine, d->geom_xpos + 3 * g2, m->geom_size[3 * g2]) : era_sfera(m, d, con, g1, g2, margine); }
static int capsula(const mjModel* m, mjData* d, mjPreContact* con, int g1, int g2, mjtNum margine) {
  if (!jt_attivo) return era_capsula(m, d, con, g1, g2, margine);
  const double *p = d->geom_xpos + 3 * g2, *R = d->geom_xmat + 9 * g2, *s = m->geom_size + 3 * g2, a[3] = {R[2], R[5], R[8]}; double c[3]; int n = 0;
  if (jt_attivo == 2) {                                      // su un dosso la parte di mezzo tocca prima delle punte: al massimo due contatti, i più profondi
    mjPreContact v[3]; int ok[3], q = 0; for (int k = 0; k < 3; k++) { for (int i = 0; i < 3; i++) c[i] = p[i] + (1 - k) * s[1] * a[i]; ok[k] = palla(v + k, margine, c, s[0]); q += ok[k]; }
    if (q == 3) { double x = .5 * (v[0].dist + v[2].dist); if (v[1].dist < x - .002) ok[v[0].dist > v[2].dist ? 0 : 2] = 0; else ok[1] = 0; }
    for (int k = 0; k < 3; k++) if (ok[k]) con[n++] = v[k];
  } else for (int k = 1; k >= -1; k -= 2) { for (int i = 0; i < 3; i++) c[i] = p[i] + k * s[1] * a[i]; n += palla(con + n, margine, c, s[0]); }
  for (int k = 0; k < n; k++) for (int i = 0; i < 3; i++) con[k].tangent[i] = a[i];
  return n;
}
static int ellisse(const mjModel* m, mjData* d, mjPreContact* con, int g1, int g2, mjtNum margine) {
  if (!jt_attivo || m->geom_type[g2] != mjGEOM_ELLIPSOID) return era_ellisse(m, d, con, g1, g2, margine);
  const double *p = d->geom_xpos + 3 * g2, *R = d->geom_xmat + 9 * g2, *s = m->geom_size + 3 * g2; double n[3], v[3] = {p[0], p[1], p[2]}, z = jt_quota(p[0], p[1], n), dist = 0;
  if ((p[2] - z) * n[2] > m->geom_rbound[g2] + margine + .12) return 0;
  for (int g = 0; g < (jt_attivo == 2 ? 3 : 1); g++) {       // il punto dell'ellissoide più affondato rispetto al piano tangente, poi il piano tangente sotto quel punto
    double l[3], k = 0; for (int i = 0; i < 3; i++) { l[i] = s[i] * (R[i] * n[0] + R[3 + i] * n[1] + R[6 + i] * n[2]); k += l[i] * l[i]; } k = 1 / sqrt(k); for (int i = 0; i < 3; i++) l[i] *= -k * s[i];
    for (int i = 0; i < 3; i++) v[i] = p[i] + R[3 * i] * l[0] + R[3 * i + 1] * l[1] + R[3 * i + 2] * l[2];
    z = jt_quota(v[0], v[1], n); dist = (v[2] - z) * n[2];
  }
  if (dist > margine) return 0;
  con->dist = dist; for (int i = 0; i < 3; i++) { con->pos[i] = v[i] - .5 * dist * n[i]; con->normal[i] = n[i]; con->tangent[i] = 0; } return 1;
}
#ifndef JOI_SENZA_GANCI
extern double (*joi_gancio_suolo)(const mjtNum* pos);
extern void (*joi_gancio_contatto)(const mjModel* m, mjContact* con);
static double lontano(const mjtNum* p) { double g[3], z = jt_quota(p[0], p[1], g); return jt_attivo == 2 ? (p[2] - z) * .6 - .1 : (p[2] - z) * g[2]; }      // mai più della distanza vera (fino a pendenze di circa 50°)
static void tocco(const mjModel* m, mjContact* c) {
  if (m->geom_type[c->geom[0]] != mjGEOM_PLANE) return; int k = materiale(c->pos[0], c->pos[1]); double mu = MAT[k].mu; c->friction[0] = c->friction[1] = mu; c->solref[0] = MAT[k].cede > c->solref[0] ? MAT[k].cede : c->solref[0]; }
#endif
static void monta(void) {
  if (!era_sfera) { era_sfera = mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_SPHERE]; era_capsula = mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_CAPSULE]; era_ellisse = mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_ELLIPSOID];
    mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_SPHERE] = sfera; mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_CAPSULE] = capsula; mjCOLLISIONFUNC[mjGEOM_PLANE][mjGEOM_ELLIPSOID] = ellisse; }
#ifndef JOI_SENZA_GANCI
  joi_gancio_suolo = jt_attivo ? lontano : 0; joi_gancio_contatto = jt_attivo ? tocco : 0;
#endif
}
void jt_piano(void) { jt_attivo = 0; T.uno = 0; monta(); }
void jt_tutto(int k) { T.uno = k; free(T.m); T.m = NULL; }
void jt_inclinato(double p, double verso, int k) { double t = tan(p); T.gx = t * cos(verso); T.gy = t * sin(verso); T.uno = k; jt_attivo = 1; monta(); }
int jt_griglia(int nx, int ny, double x0, double y0, double cella, const float* h, const unsigned char* mat) {
  if (nx < 2 || ny < 2 || !(cella > 0)) return 0; size_t n = (size_t)nx * ny; float* a = (float*)malloc(4 * n); unsigned char* b = mat ? (unsigned char*)malloc(n) : NULL; if (!a || (mat && !b)) { free(a); free(b); return 0; }
  memcpy(a, h, 4 * n); if (b) memcpy(b, mat, n); free(T.h); free(T.m); T.h = a; T.m = b; T.nx = nx; T.ny = ny; T.x0 = x0; T.y0 = y0; T.c = cella; T.uno = 0; jt_attivo = 2; monta(); return 1;
}
