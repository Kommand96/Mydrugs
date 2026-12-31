// il motore per Python (ctypes): prove del PMC con i riferimenti decisi passo per passo
#include <stdlib.h>
#include <string.h>
#include "joi_motore.h"
#include "joi_energia.h"
void joi_motore_limiti(JoiMotore*,double*,double*,double*);
extern double joi_forza[];
typedef struct { mjModel* m; JoiParametri p; JoiMotore* s; JoiEnergia* en; JoiEpisodio e; double *q0,*qd0,*q1,*qd1,*qa1; JoiObiettivi o; } X;
static void guida(void* c, double t, double* q, double* qd, double* qdd, JoiObiettivi* o){ X* x=(X*)c; const mjModel* m=x->m; int dopo=qdd!=NULL; memcpy(q,dopo?x->q1:x->q0,8*m->nq); memcpy(qd,dopo?x->qd1:x->qd0,8*m->nv); if(qdd) memcpy(qdd,x->qa1,8*m->nv); if(o) *o=x->o; (void)t; }
X* jx_crea(const char* mjb,const char* par){ X* x=(X*)calloc(1,sizeof(X)); x->m=mj_loadModel(mjb,0); if(!x->m||!joi_carica_parametri(par,&x->p)) return 0; x->s=joi_motore_crea(x->m,&x->p); int nq=x->m->nq,nv=x->m->nv; x->q0=calloc(nq,8);x->q1=calloc(nq,8);x->qd0=calloc(nv,8);x->qd1=calloc(nv,8);x->qa1=calloc(nv,8);
  JoiEpisodio* e=&x->e; e->n=2;e->dt=1;e->nq=nq;e->nv=nv;e->Q=calloc(2*nq,8);e->QD=calloc(2*nv,8);e->QDD=calloc(2*nv,8); return x; }
void jx_avvia(X* x,const double* q,double durata){ int nq=x->m->nq; memcpy(x->e.Q,q,8*nq); memcpy(x->e.Q+nq,q,8*nq); x->e.durata=durata; joi_guida(x->s,NULL,NULL); joi_avvia(x->s,&x->e); if(!x->en) x->en=je_crea(x->m,&x->p,joi_dati(x->s)); je_azzera_conti(x->en); memcpy(x->q1,q,8*nq); memset(x->qd1,0,8*x->m->nv); memset(&x->o,0,sizeof x->o); joi_guida(x->s,guida,x); }
int jx_passo(X* x,const double* q,const double* qd,const double* qa,const double* ob,const double* peso){ int nq=x->m->nq,nv=x->m->nv; memcpy(x->q0,x->q1,8*nq);memcpy(x->qd0,x->qd1,8*nv);memcpy(x->q1,q,8*nq);memcpy(x->qd1,qd,8*nv);memcpy(x->qa1,qa,8*nv); memcpy(&x->o,ob,20*8); x->o.peso=peso; int v=joi_passo(x->s); je_osserva(x->en,joi_dati(x->s),.01); return v; }
void jx_rif(X* x,const double* q,const double* qd){ memcpy(x->q1,q,8*x->m->nq); memcpy(x->qd1,qd,8*x->m->nv); }   // il riferimento «di adesso», se il piano è cambiato
void jx_leggi(X* x,double* q,double* qd,double* com,double* carico){ mjData* d=joi_dati(x->s); int nq=x->m->nq,nv=x->m->nv; memcpy(q,d->qpos,8*nq); memcpy(qd,d->qvel,8*nv); mj_kinematics(x->m,d); mj_comPos(x->m,d); mj_subtreeVel(x->m,d); memcpy(com,d->subtree_com,24); memcpy(com+3,d->subtree_linvel,24); joi_carico(x->s,carico); }
void jx_energia(X* x,double* u){ je_leggi(x->en,u); }
void jx_forza(X* x,double fx,double fy,double fz){ mjData* d=joi_dati(x->s); double* f=d->xfrc_applied+6*x->p.torso; f[0]=fx;f[1]=fy;f[2]=fz; }
void jx_esito(X* x,double* u){ JoiEsito r=joi_esito(x->s); u[0]=r.caduta;u[1]=r.durata;u[2]=r.errore_rms_gradi;u[3]=r.ms_totale;u[4]=r.iterazioni_medie; }
double* jx_par(X* x){ return &x->p.kp; }
extern double joi_voluta[], joi_prevista[]; void jx_diagnosi(X* x,double* a,double* b){ memcpy(a,joi_voluta,8*x->p.ntrk); memcpy(b,joi_prevista,8*x->p.ntrk); } int jx_trk(X* x,int i){ return i<x->p.ntrk?x->p.trk[i]:-1; }
void jx_limiti(X* x,double* lo,double* hi,double* a,double* act){ int n=x->p.nmus; joi_motore_limiti(x->s,lo,hi,a); mjData* d=joi_dati(x->s); for(int j=0;j<n;j++) act[j]=d->act[x->m->actuator_actadr[x->p.mus[j]]]; }

void jx_forze(X* x,double* f){                     // spinta, momento attorno al baricentro e carichi veri, adesso; centro di pressione
  mjData* d=joi_dati(x->s); const mjModel* m=x->m; memset(f,0,10*8); double pz=0,px=0,py=0; for(int c=0;c<d->ncon;c++){ const mjContact* t=d->contact+c; if(t->efc_address<0) continue; if(m->geom_bodyid[t->geom[0]]&&m->geom_bodyid[t->geom[1]]) continue; double l[6],w[3]; mj_contactForce(m,d,c,l); double sg=m->geom_bodyid[t->geom[0]]==0?1:-1; for(int i=0;i<3;i++) w[i]=sg*(t->frame[i]*l[0]+t->frame[3+i]*l[1]+t->frame[6+i]*l[2]); double r[3]={t->pos[0]-d->subtree_com[0],t->pos[1]-d->subtree_com[1],t->pos[2]-d->subtree_com[2]}; for(int i=0;i<3;i++) f[i]+=w[i]; f[3]+=r[1]*w[2]-r[2]*w[1]; f[4]+=r[2]*w[0]-r[0]*w[2]; f[5]+=r[0]*w[1]-r[1]*w[0]; pz+=w[2];px+=w[2]*t->pos[0];py+=w[2]*t->pos[1]; }
  joi_carico(x->s,f+6); f[8]=pz>1?px/pz:0; f[9]=pz>1?py/pz:0; }
void jx_promesse(double* f){ memcpy(f,joi_forza,24*8); }
