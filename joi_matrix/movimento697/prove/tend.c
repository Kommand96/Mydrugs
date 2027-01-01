// confronto dei tendini con MuJoCo su pose a caso
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "joi_motore.h"
#include "joi_tendini.h"
int main(int c,char**v){ mjModel*m=mj_loadModel(v[1],0); mjData*a=mj_makeData(m),*b=mj_makeData(m); if(!joi_tendini_prepara(m)){puts("no");return 1;}
 double mL=0,mJ=0,nJ=0; srand(7); double ta=0,tb=0;
 for(int k=0;k<200;k++){ mj_resetDataKeyframe(m,a,0); for(int j=0;j<m->njnt;j++) if(m->jnt_type[j]>=2){double*r=m->jnt_range+2*j; double u=rand()/(double)RAND_MAX; int q=m->jnt_qposadr[j]; double z=m->jnt_limited[j]?r[0]+u*(r[1]-r[0]):a->qpos[q]+.3*(u-.5); a->qpos[q]+= (k%2?1:.3)*(z-a->qpos[q]);} 
  memcpy(b->qpos,a->qpos,sizeof(double)*m->nq); joi_gancio_tendini=0; mj_kinematics(m,a);mj_comPos(m,a);mj_kinematics(m,b);mj_comPos(m,b); double t=joi_orologio(); mj_tendon(m,a); ta+=joi_orologio()-t; t=joi_orologio(); joi_tendini(m,b); tb+=joi_orologio()-t;
  for(int i=0;i<m->ntendon;i++){double e=fabs(a->ten_length[i]-b->ten_length[i]); if(e>mL)mL=e;} for(int i=0;i<m->nJten;i++){double e=fabs(a->ten_J[i]-b->ten_J[i]); if(e>mJ)mJ=e; if(fabs(a->ten_J[i])>nJ)nJ=fabs(a->ten_J[i]);} }
 printf("200 pose: scarto massimo lunghezze %.1e m, bracci %.1e (massimo %.2f); MuJoCo %.3f ms, Joi %.3f ms\n",mL,mJ,nJ,5*ta,5*tb); }
