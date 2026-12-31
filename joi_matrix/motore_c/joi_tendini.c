// Joi 6.9.7 — i tendini, veloci. GPL-3.0.
// Sostituisce mj_tendon di MuJoCo 3.17 (Apache-2.0) per il corpo di Joi: stesse lunghezze e stessi bracci di leva, meno conti.
// Per ogni tratto fra due punti su due corpi, il braccio di leva di una articolazione è  ± (u, (p − c) × u) · cdof :
//  - conta solo per le articolazioni che stanno fra i due corpi (quelle in comune danno zero esatto, e MuJoCo le calcola lo stesso);
//  - quali siano, e dove cadano nella riga, si sa dal modello: si prepara una volta.
#include "joi_tendini.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

mjtNum mju_wrap(mjtNum wpnt[6], const mjtNum x0[3], const mjtNum x1[3], const mjtNum xpos[3], const mjtNum xmat[9], mjtNum radius,
                int type, const mjtNum side[3]);

typedef struct { int da, n; } Catena;                 // articolazioni fra due corpi: indici in `voce`
typedef struct { int dof, posto; double segno; } Voce;
typedef struct { int s0, s1, geom, tipo, lato, radice0; double raggio, inv; Catena diretta, prima, dopo; } Tratto;

static struct { const mjModel* m; int nt, nv; int* da; Tratto* t; Voce* v; int cap; } P;

static Catena catena(const mjModel* m, int ten, int b1, int b2) {
  Catena c = {P.nv, 0};
  b1 = m->body_weldid[b1]; b2 = m->body_weldid[b2];
  int d1 = m->body_dofnum[b1] ? m->body_dofadr[b1] + m->body_dofnum[b1] - 1 : -1, d2 = m->body_dofnum[b2] ? m->body_dofadr[b2] + m->body_dofnum[b2] - 1 : -1;
  while (d1 >= 0 || d2 >= 0) {
    if (d1 == d2) break;                              // da qui in giù le catene sono la stessa
    int secondo = d2 > d1, d = secondo ? d2 : d1, posto = -1;
    if (secondo) d2 = m->dof_parentid[d2]; else d1 = m->dof_parentid[d1];
    for (int k = 0; k < m->ten_J_rownnz[ten]; k++) if (m->ten_J_colind[m->ten_J_rowadr[ten] + k] == d) posto = m->ten_J_rowadr[ten] + k;
    if (posto < 0) mju_error("joi_tendini: articolazione fuori dalla riga");
    if (P.nv == P.cap) { P.cap = P.cap ? 2 * P.cap : 4096; P.v = (Voce*)realloc(P.v, sizeof(Voce) * (size_t)P.cap); }
    P.v[P.nv++] = (Voce){d, posto, secondo ? 1.0 : -1.0}; c.n++;
  }
  return c;
}

int joi_tendini_prepara(const mjModel* m) {
  if (P.m == m) return 1;
  free(P.da); free(P.t); free(P.v); memset(&P, 0, sizeof P);
  for (int b = 1; b < m->nbody; b++) if (m->body_rootid[b] != m->body_rootid[1]) return 0;      // un corpo solo
  P.da = (int*)malloc(sizeof(int) * (size_t)(m->ntendon + 1)); P.t = (Tratto*)calloc((size_t)m->nwrap + 1, sizeof(Tratto));
  for (int i = 0; i < m->ntendon; i++) {
    P.da[i] = P.nt;
    int a = m->tendon_adr[i], n = m->tendon_num[i], j = 0; double inv = 1;
    if (m->wrap_type[a] == mjWRAP_JOINT) return 0;
    while (j < n - 1) {
      int t0 = m->wrap_type[a + j], t1 = m->wrap_type[a + j + 1];
      if (t0 == mjWRAP_PULLEY || t1 == mjWRAP_PULLEY) { if (t0 == mjWRAP_PULLEY) inv = 1 / m->wrap_prm[a + j]; j++; continue; }
      Tratto* q = &P.t[P.nt++];
      q->s0 = m->wrap_objid[a + j]; q->s1 = m->wrap_objid[a + j + 1]; q->geom = -1; q->lato = -1; q->inv = inv;
      if (t1 == mjWRAP_SPHERE || t1 == mjWRAP_CYLINDER) {
        q->tipo = t1; q->geom = q->s1; q->s1 = m->wrap_objid[a + j + 2]; q->raggio = m->geom_size[3 * q->geom];
        q->lato = (int)lround(m->wrap_prm[a + j + 1]);
        q->prima = catena(m, i, m->site_bodyid[q->s0], m->geom_bodyid[q->geom]);
        q->dopo = catena(m, i, m->geom_bodyid[q->geom], m->site_bodyid[q->s1]);
      }
      q->diretta = catena(m, i, m->site_bodyid[q->s0], m->site_bodyid[q->s1]);
      j += q->geom >= 0 ? 2 : 1;
    }
  }
  P.da[m->ntendon] = P.nt; P.m = m;
  return 1;
}

static inline double tratto(const mjData* d, const double* c, const double* p, const double* q, Catena k, double inv, double* J) {
  double u[3] = {q[0] - p[0], q[1] - p[1], q[2] - p[2]}, L = sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]);
  if (!k.n) return L;
  if (L < mjMINVAL) { u[0] = 1; u[1] = u[2] = 0; } else { double s = 1 / L; u[0] *= s; u[1] *= s; u[2] *= s; }
  u[0] *= inv; u[1] *= inv; u[2] *= inv;
  double r[3] = {p[0] - c[0], p[1] - c[1], p[2] - c[2]};
  double t0 = r[1] * u[2] - r[2] * u[1], t1 = r[2] * u[0] - r[0] * u[2], t2 = r[0] * u[1] - r[1] * u[0];
  const Voce* v = P.v + k.da;
  for (int i = 0; i < k.n; i++) {
    const double* s = d->cdof + 6 * v[i].dof;
    J[v[i].posto] += v[i].segno * (t0 * s[0] + t1 * s[1] + t2 * s[2] + u[0] * s[3] + u[1] * s[4] + u[2] * s[5]);
  }
  return L;
}

int joi_tendini(const mjModel* m, mjData* d) {
  if (P.m != m) return 0;
  const double* c = d->subtree_com + 3 * m->body_rootid[1];
  double *J = d->ten_J, *sx = d->site_xpos;
  memset(J, 0, sizeof(double) * (size_t)m->nJten);
  for (int i = 0; i < m->ntendon; i++) {
    double L = 0;
    for (const Tratto *q = P.t + P.da[i], *f = P.t + P.da[i + 1]; q < f; q++) {
      const double *a = sx + 3 * q->s0, *b = sx + 3 * q->s1;
      double w[6], g = -1;
      if (q->geom >= 0) g = mju_wrap(w, a, b, d->geom_xpos + 3 * q->geom, d->geom_xmat + 9 * q->geom, q->raggio, q->tipo, q->lato >= 0 ? sx + 3 * q->lato : 0);
      if (g < 0) L += tratto(d, c, a, b, q->diretta, q->inv, J) * q->inv;
      else L += (tratto(d, c, a, w, q->prima, q->inv, J) + g + tratto(d, c, w + 3, b, q->dopo, q->inv, J)) * q->inv;
    }
    d->ten_length[i] = L; d->ten_wrapadr[i] = 0; d->ten_wrapnum[i] = 0;      // i percorsi servono solo a disegnare i tendini
  }
  return 1;
}

// Joi 6.9.7 — Cholesky di MuJoCo (matrici piene della dinamica dei contatti) con le stesse routine del maestro.
#include "joi_conti.h"
int joi_cholesky(mjtNum* A, int n, mjtNum mindiag) {
  static double* C = 0; static int cap = 0;
  if (n > cap) { free(C); C = (double*)malloc(sizeof(double) * (size_t)n * n); cap = n; }
  for (int i = 0; i < n; i++) memcpy(C + (size_t)i * n, A + (size_t)i * n, sizeof(double) * (size_t)(i + 1));
  if (!cholesky_da(C, n, n, 0)) return 0;
  double s = sqrt(mindiag);
  for (int i = 0; i < n; i++) if (!(C[(size_t)i * n + i] >= s)) return 0;       // rara: la fa MuJoCo, con le sue correzioni
  for (int i = 0; i < n; i++) memcpy(A + (size_t)i * n, C + (size_t)i * n, sizeof(double) * (size_t)(i + 1));
  return 1;
}
