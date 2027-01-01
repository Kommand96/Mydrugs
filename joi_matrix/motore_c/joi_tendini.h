// Joi 6.9.7 — i tendini, veloci: vedi joi_tendini.c. GPL-3.0.
#ifndef JOI_TENDINI_H
#define JOI_TENDINI_H
#include <mujoco/mujoco.h>
#ifdef __cplusplus
extern "C" {
#endif
int joi_tendini_prepara(const mjModel* m);      // 1 se il modello è adatto (un solo corpo, tendini nello spazio)
int joi_tendini(const mjModel* m, mjData* d);   // 0: modello non preparato, faccia MuJoCo
extern int (*joi_gancio_tendini)(const mjModel*, mjData*);   // in MuJoCo, con mujoco_joi.patch
int joi_cholesky(mjtNum* A, int n, mjtNum mindiag);           // 0: matrice al limite, faccia MuJoCo
extern int (*joi_gancio_cholesky)(mjtNum*, int, mjtNum);
extern int joi_gancio_cinematica;                             // 0 tutto; 1 punti senza orientamento e solo le figure segnate; 2 solo i corpi
extern const unsigned char* joi_gancio_geomi;
#ifdef __cplusplus
}
#endif
#endif
