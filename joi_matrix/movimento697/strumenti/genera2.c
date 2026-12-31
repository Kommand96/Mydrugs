// Joi 6.9.7 — esperienza per il modello interno del PMC: il corpo fa movimenti a caso e si annota che cosa è successo.
// genera <dati> <seme da> <quante sessioni> <uscita>   una riga di numeri per movimento, vedi intestazione()
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "joi_motore.h"
#include "joi_energia.h"
#include "joi_pmc.h"
#include "joi_previsione.h"
// genera2: come genera, ma sette movimenti su dieci li sceglie la rete (quarto argomento in più: i pesi), così impara dove le sue scelte sbagliano
static unsigned long long st; static double U(void){ st+=0x9E3779B97F4A7C15ULL; unsigned long long z=st; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return ((z^(z>>31))>>11)*(1.0/9007199254740992.0); }
static double F(double a,double b){ return a+(b-a)*U(); }
static const double LO[JM_N]={-.08,-.03,0,-.25,-.4,-.8,-.4,0,-1,0,-.4,0,-1,0}, HI[JM_N]={.08,.05,.35,1.0,.4,.8,1.5,2.0,1,2.0,1.5,2.0,1,2.0};
int main(int n,char** v){
  char f[400]; sprintf(f,"%s/joi_cmc.mjb",v[1]); mjModel* m=mj_loadModel(f,0); JoiParametri p; sprintf(f,"%s/parametri.bin",v[1]); joi_carica_parametri(f,&p); JoiMotore* s=joi_motore_crea(m,&p); JoiPmc* x=jp_crea(m,&p,s); JoiEpisodio e; memset(&e,0,sizeof e); e.n=2;e.dt=1;e.nq=m->nq;e.nv=m->nv;e.Q=calloc(2*m->nq,8);e.QD=calloc(2*m->nv,8);e.QDD=calloc(2*m->nv,8); double* q0=calloc(m->nq,8); mju_copy(q0,jp_posa_voluta(x),m->nq); JoiEnergia* en=NULL; int torso=p.torso; double* ferma=calloc(p.nmus,8);
  { mju_copy(e.Q,q0,m->nq); mju_copy(e.Q+m->nq,q0,m->nq); e.durata=1e9; joi_avvia(s,&e); jp_parti(x,q0); en=je_crea(m,&p,joi_dati(s)); for(int i=0;i<160;i++){ joi_passo(s); if(i>=60) for(int j=0;j<p.nmus;j++) ferma[j]+=joi_dati(s)->act[m->actuator_actadr[p.mus[j]]]/100; } je_continua(en,ferma,10./62); }      // come nella pagina: quanto lavora a stare ferma
  int solo=getenv("SOLO")!=NULL; static char pesi[1<<22]; FILE* fp=fopen(v[5],"rb"); int np=(int)fread(pesi,1,sizeof pesi,fp); fclose(fp); JoiPrevisione* pv=jq_crea(pesi,np,atoi(v[2])); if(!pv) return 3; jq_correggi(pv,0);
  double TD0=jp_par(x)[JP_TD],TP0=jp_par(x)[JP_TP]; FILE* o=fopen(v[4],"a"); int da=atoi(v[2]),quante=atoi(v[3]);
  for(int se=da;se<da+quante;se++){ st=(unsigned long long)se*7919+12345; for(int i=0;i<4;i++) U();
    joi_guida(s,NULL,NULL); mju_copy(e.Q,q0,m->nq); mju_copy(e.Q+m->nq,q0,m->nq); e.durata=1e9; joi_avvia(s,&e); jp_parti(x,q0); if(!en) en=je_crea(m,&p,joi_dati(s)); double fa[JE_REGIONI]={0}; if(U()<.5) for(int r=0;r<JE_REGIONI;r++) fa[r]=F(0,.6)*(U()<.6); if(getenv("SOLO")&&U()<.5) for(int r=0;r<JE_REGIONI;r++) fa[r]=F(0,.35); je_metti_fatica(en,fa); joi_tetto(s,je_tetto(en)); je_azzera_conti(en);
    double qui[JM_N]={0}; int vivo=1; for(int i=0;i<40&&vivo;i++){ vivo=joi_passo(s); je_osserva(en,joi_dati(s),.01); }
    for(int g=0;g<9&&vivo;g++){
      double w[JE_USCITE],w0[JE_USCITE],meta[JM_N],T=0,L=0,gi=0,td=TD0,tp=TP0; int passi=0,tipo; je_leggi(en,w0); je_azzera_conti(en); memcpy(meta,qui,sizeof meta);
      double cosa=U(); int neutra=1; for(int i=0;i<JM_N;i++) if(fabs(qui[i])>.02) neutra=0;
      if(U()<(solo?.5:.75)){ double b[7],u0[JQ_N]; for(int i=0;i<7;i++) b[i]=U()<.5?0:U(); JoiMovimento mv; jq_scegli(pv,qui,w0+8,b,F(.2,1),F(.2,1.6),(neutra&&U()<(solo?2:.6)?2:U()<.6?3:1)|4,U()<.3?1:U()<.5?24:192,&mv,u0); tipo=mv.tipo; if(tipo){ passi=mv.passi; L=mv.lungo; gi=mv.gira; jp_par(x)[JP_TD]=td; jp_par(x)[JP_TP]=tp; jp_cammina(x,passi,L,gi); } else { T=mv.T; memcpy(meta,mv.meta,sizeof meta); jp_posa(x,meta,T); } }
      else if((solo||cosa<.35)&&neutra){ tipo=1; passi=2+(int)(U()*8); gi=U()<.5?0:F(-.35,.35); L=F(.03,.36)*(1-.7*fabs(gi)/.35); jp_par(x)[JP_TD]=td; jp_par(x)[JP_TP]=tp; jp_cammina(x,passi,L,gi); }
      else { tipo=0; if(cosa<.45){ T=F(.5,2.5); }                                                    // resta così
        else if(cosa<.6&&!neutra){ memset(meta,0,sizeof meta); T=F(.6,2.5); }                          // torna dritta
        else { double k=U(); T=F(.5,2.5); int gr=1+(int)(U()*15);                                    // quali parti si muovono: gambe, busto, braccio destro, sinistro
          for(int i=0;i<JM_N;i++){ int a=i<3?1:i<6?2:i<10?4:8; if(gr&a) meta[i]=U()<.25?0:F(LO[i],HI[i])*(k<.5?1:k); } if(U()<.4&&(gr&12)==12) for(int i=0;i<4;i++) meta[10+i]=meta[6+i]; }
        jp_posa(x,meta,T); }
      je_umana(en,tipo?(double)JE_CAMMINO_UMANO/JE_CAMMINO_SUO:1); double err=0,dc=0,t0=joi_dati(s)->time,umax=0,tau=0; int k=0; double u[16]; const double* qr;
      for(;vivo&&k<3000;k++){ vivo=joi_passo(s); mjData* d=joi_dati(s); je_osserva(en,d,.01); jp_stato(x,u); dc=fmax(dc,u[6]); qr=jp_posa_voluta(x); double z=0; for(int i=0;i<p.ntrk;i++){ int dof=p.trk[i]; if(dof<6) continue; int j=m->dof_jntid[dof]; double a=d->qpos[m->jnt_qposadr[j]]-qr[m->jnt_qposadr[j]]; z+=a*a; } err+=z/(p.ntrk-6);
        double t=joi_dati(s)->time-t0; if(tipo?u[0]==JF_FERMA&&u[2]==0&&t>1:u[11]<=0){ if(++tau>25) break; } }
      je_leggi(en,w); double durata=joi_dati(s)->time-t0;
      fprintf(o,"%d %d %d",se,g,tipo); for(int i=0;i<JM_N;i++) fprintf(o," %.4g",qui[i]); for(int i=0;i<JM_N;i++) fprintf(o," %.4g",meta[i]); fprintf(o," %.3f %d %.3f %.3f %.3f %.3f",T,passi,L,gi,td,tp); for(int i=0;i<JE_REGIONI;i++) fprintf(o," %.3f",w0[8+i]);
      fprintf(o," | %d %.2f %.4f %.3f %.1f",!vivo,durata,dc,57.2958*sqrt(err/(k+1)),w[1]); for(int i=0;i<JE_REGIONI;i++) fprintf(o," %.1f",w[15+i]); fprintf(o," %.3f %.2f %.2f %.3f\n",w[22],u[3],u[4],u[5]); fflush(o);
      memcpy(qui,meta,sizeof qui); } }
  return 0; }
