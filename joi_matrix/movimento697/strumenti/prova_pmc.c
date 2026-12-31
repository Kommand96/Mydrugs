// prove del PMC nel motore nativo. Legge comandi da stdin, uno per riga:  par i v | posa T v0..v13 | cammina n L g | vai x y L g | spinta fx fy t0 dur | gira secondi | basta | azzera
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "joi_motore.h"
#include "joi_energia.h"
#include "joi_pmc.h"
#include "joi_tendini.h"
#ifdef JOI_TEMPI
static mjtNum ora_(void){ return 1e3*joi_orologio(); }
#endif
#ifdef JOI_CAMPIONI
#include "/dev/shm/tmp/camp.h"
#endif
int main(int n,char** v){
#ifdef JOI_TEMPI
 mjcb_time=ora_; long nit=0,nso=0;
#endif
#ifdef JOI_DIAGNOSI
  { extern int joi_giri; if(getenv("JOI_GIRI")) joi_giri=atoi(getenv("JOI_GIRI")); extern double joi_tol; extern int joi_misto; if(getenv("JOI_MISTO")) joi_misto=atoi(getenv("JOI_MISTO")); if(getenv("JOI_TOL")) joi_tol=atof(getenv("JOI_TOL")); }
#endif
 const char* D=n>1?v[1]:"/dev/shm/corpo_dati"; int vedi=n>2?atoi(v[2]):0; char f[400]; sprintf(f,"%s/joi_cmc.mjb",D); mjModel* m=mj_loadModel(f,0); if(getenv("JOI_TOLF")) m->opt.tolerance=atof(getenv("JOI_TOLF")); if(getenv("JOI_LSI")) m->opt.ls_iterations=atoi(getenv("JOI_LSI")); if(getenv("JOI_NOIS")) m->opt.disableflags|=mjDSBL_ISLAND; if(getenv("JOI_NOSENS")) m->opt.disableflags|=mjDSBL_SENSOR; JoiParametri p; sprintf(f,"%s/parametri.bin",D); joi_carica_parametri(f,&p); JoiMotore* s=joi_motore_crea(m,&p); JoiPmc* x=jp_crea(m,&p,s); JoiEpisodio e; memset(&e,0,sizeof e); e.n=2;e.dt=1;e.nq=m->nq;e.nv=m->nv;e.Q=calloc(2*m->nq,8);e.QD=calloc(2*m->nv,8);e.QDD=calloc(2*m->nv,8); double* q0=calloc(m->nq,8); mju_copy(q0,jp_posa_voluta(x),m->nq); JoiEnergia* en=NULL;
  double t=0,sp[4]={0}; char c[32],riga[1000]; double somma_ms=0; int vivo=1,passi_t=0; double ms[60000]; int nms=0;
#define AVVIA { joi_guida(s,NULL,NULL); mju_copy(e.Q,q0,m->nq); mju_copy(e.Q+m->nq,q0,m->nq); e.durata=1e9; joi_avvia(s,&e); jp_parti(x,q0); if(!en) en=je_crea(m,&p,joi_dati(s)); je_azzera_conti(en); t=0; vivo=1; nms=0; memset(sp,0,sizeof sp); }
  AVVIA
#ifdef JOI_CAMPIONI
 campiona();
#endif
  while(fgets(riga,sizeof riga,stdin)){ if(sscanf(riga,"%31s",c)!=1) continue; char* r=strstr(riga,c)+strlen(c); double a[20]={0}; int k=0; char* fine; for(;k<20;k++){ a[k]=strtod(r,&fine); if(fine==r) break; r=fine; }
    if(!strcmp(c,"par")) jp_par(x)[(int)a[0]]=a[1]; else if(!strcmp(c,"posa")) jp_posa(x,a+1,a[0]); else if(!strcmp(c,"cammina")) jp_cammina(x,(int)a[0],a[1],a[2]); else if(!strcmp(c,"vai")) printf("passi previsti %d\n",jp_vai(x,a[0],a[1],a[2],a[3])); else if(!strcmp(c,"basta")) jp_basta(x); else if(!strcmp(c,"spinta")) { sp[0]=a[0];sp[1]=a[1];sp[2]=t+a[2];sp[3]=t+a[2]+a[3]; } else if(!strcmp(c,"azzera")) AVVIA
    else if(!strcmp(c,"angoli")) { const double* qr=jp_posa_voluta(x); const char* n[]={"flex_extension","lat_bending","axial_rotation","hip_flexion_r","hip_adduction_r","hip_rotation_r","knee_angle_r","ankle_angle_r","subtalar_angle_r","mtp_angle_r","hip_flexion_l","hip_adduction_l","hip_rotation_l","knee_angle_l","ankle_angle_l","subtalar_angle_l","mtp_angle_l"}; for(int i=0;i<17;i++) printf("%5.0f",57.3*qr[m->jnt_qposadr[mj_name2id(m,mjOBJ_JOINT,n[i])]]); double u[16]; jp_stato(x,u); printf("  fase %.0f com %.3f %.3f\n",u[0],u[3],u[4]); }
    else if(!strcmp(c,"cinematica")) { double z[10]; jp_cinematica(x,a[0],z); double u[16]; jp_stato(x,u); printf("acc eff %.1f max %.0f (art %d a %.2f s) vel max %.1f piedi %.1f mm com %.1f mm fine corsa %.0f%% appoggio %.1f max %.0f mm | passi %.0f fatti in %.2f m dcm %.1f mm\n",z[0],z[1],(int)z[6],z[7],z[2],1e3*z[3],1e3*z[4],100*z[5],1e3*z[8],1e3*z[9],u[1],hypot(u[3],u[4]-.0),1e3*u[7]); }
    else if(!strcmp(c,"gira")) { double fino=t+(a[0]>0?a[0]:1e9); int fermi=0; while(t<fino-1e-9&&vivo&&nms<60000){ mjData* d=joi_dati(s); double* fr=d->xfrc_applied+6*p.torso; int at=t>=sp[2]&&t<sp[3]; fr[0]=at?sp[0]:0; fr[1]=at?sp[1]:0; double t0=joi_orologio(); vivo=joi_passo(s);
#ifdef JOI_TEMPI
 {mjData* dd=joi_dati(s); for(int i=0;i<dd->nisland||i<1;i++) nit+=dd->solver_niter[i]; nso++; }
#endif
 ms[nms++]=joi_orologio()-t0; je_osserva(en,joi_dati(s),.01); t+=.01; double u[16]; jp_stato(x,u); if(vedi&&(int)(t*100+.5)%vedi==0) printf("%.2f fase %d passi %d com %.3f %.3f dir %.2f dcm %.1f mm z %.1f mm piedi (%.3f %.3f) (%.3f %.3f)\n",t,(int)u[0],(int)u[1],u[3],u[4],u[5],1000*u[6],1000*u[10],u[12],u[13],u[14],u[15]); 
#ifdef JOI_DIAGNOSI
      if(vedi&&(int)(t*100+.5)%vedi==0){ extern double joi_diag[],joi_forza[]; const double* qr=jp_posa_voluta(x); double* dq=calloc(m->nv,8); mj_differentiatePos(m,dq,1,d->qpos,qr); double c2[2]; joi_carico(s,c2); printf("     giri %.0f scarto %.0e J %.0f (att %.0f ins %.0f cont %.0f) carico %.0f/%.0f vuole %.0f/%.0f promette %.0f/%.0f; pressioni N·m %.1f %.1f %.1f %.1f; F %.0f %.0f %.0f>%.0f %.0f %.0f errori:",joi_diag[4],joi_diag[5],joi_diag[0],joi_diag[1],joi_diag[2],joi_diag[3],c2[0],c2[1],joi_forza[3],joi_forza[4],joi_forza[15],joi_forza[16],joi_forza[17],joi_forza[18],joi_forza[19],joi_forza[20],joi_forza[0],joi_forza[1],joi_forza[2],joi_forza[12],joi_forza[13],joi_forza[14]); for(int g=0;g<6;g++){ int b=-1; for(int i=6;i<m->nv;i++){ int ok=0; for(int w=0;w<p.ntrk;w++) ok|=p.trk[w]==i; if(ok&&dq[i]==dq[i]&&(b<0||fabs(dq[i])>fabs(dq[b]))) b=i; } printf(" %s %.0f",mj_id2name(m,mjOBJ_JOINT,m->dof_jntid[b]),57.3*dq[b]); dq[b]=0; } int sat=0; for(int j=0;j<p.nmus;j++) sat+=d->act[m->actuator_actadr[p.mus[j]]]>.95; printf(" | peggiori righe:"); { extern double joi_voluta[],joi_prevista[],joi_wq[]; char us[256]={0}; for(int g=0;g<6;g++){ int b=-1; double bv=0; for(int w=0;w<p.ntrk;w++){ double v=joi_wq[w]*(joi_voluta[w]-joi_prevista[w]); if(!us[w]&&fabs(v)>fabs(bv)){ bv=v; b=w; } } if(b<0) break; us[b]=1; printf(" %s%s %.0f (vuole %.0f)",mj_id2name(m,mjOBJ_JOINT,m->dof_jntid[p.trk[b]]),p.trk[b]<6?(p.trk[b]==3?"Rx":p.trk[b]==4?"Ry":p.trk[b]==5?"Rz":"T"):"",bv,joi_voluta[b]); } }
        printf(" | al massimo %d; fine corsa:",sat); for(int i=6;i<m->nv;i++){ int j=m->dof_jntid[i],ok=0; for(int w=0;w<p.ntrk;w++) ok|=p.trk[w]==i; double v=qr[m->jnt_qposadr[j]]; const char* nn=mj_id2name(m,mjOBJ_JOINT,j); if(ok&&m->jnt_limited[j]&&!strstr(nn,"should")&&!strstr(nn,"elv")&&!strstr(nn,"cm")&&!strstr(nn,"ip_")&&!strstr(nn,"mc")&&(v<m->jnt_range[2*j]+.065||v>m->jnt_range[2*j+1]-.065)) printf(" %s %.0f",nn,57.3*v); } printf("\n"); free(dq); }
#endif
 if(a[0]<=0){ fermi=u[0]==JF_FERMA&&u[2]==0&&u[11]<=0?fermi+1:0; if(fermi>100) break; } }
      double u[16],w[32]; jp_stato(x,u); je_leggi(en,w); JoiEsito r=joi_esito(s); for(int i=1;i<nms;i++){ double z=ms[i]; int j=i-1; while(j>=0&&ms[j]>z){ ms[j+1]=ms[j]; j--; } ms[j+1]=z; }
      
#ifdef JOI_TEMPI
  { extern double joi_t[]; extern double joi_n[]; int np=(int)(joi_dati(s)->time*100+.5); fprintf(stderr,"ms per passo: maestro %.2f riflessi+pmc(rif) %.2f fisica %.2f |",r.ms_maestro,r.ms_riflessi,r.ms_fisica); for(int i=0;i<8;i++) fprintf(stderr," [%d] %.2f",i,1e3*joi_t[i]/np); { mjData* dd=joi_dati(s); fprintf(stderr," | mujoco:"); for(int i=0;i<mjNTIMER;i++) if(dd->timer[i].number) fprintf(stderr," %s %.3f(%.1f)",mjTIMERSTRING[i],dd->timer[i].duration/np,(double)dd->timer[i].number/np); } fprintf(stderr," | niter %.2f isole %d nefc %d",(double)nit/nso,joi_dati(s)->nisland,joi_dati(s)->nefc); fprintf(stderr," | giri %.1f righe %.0f/%.0f libere %.0f cambi %.1f\n",joi_n[3]/np,joi_n[1]/joi_n[0],joi_n[2]/joi_n[0],joi_n[4]/joi_n[3],joi_n[5]/joi_n[3]); }
#endif
  printf("{\"piedi\":%d,\"t\":%.2f,\"passi\":%d,\"x\":%.3f,\"y\":%.3f,\"dir\":%.3f,\"dcm\":%.1f,\"errore\":%.2f,\"W\":%.0f,\"iter\":%.1f,\"mediana\":%.2f,\"p99\":%.2f}\n",vivo,t,(int)u[1],u[3],u[4],u[5],1000*u[7],r.errore_rms_gradi,w[1],r.iterazioni_medie,1000*ms[nms/2],1000*ms[(int)(nms*.99)]); fflush(stdout); }
  } 
#ifdef JOI_CAMPIONI
 scrivi("/dev/shm/tmp/rip.txt");
#endif
return 0; }
