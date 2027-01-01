/* Joi 6.5.3 — ponte fra il corpo (FMU di JoiCorpo, co-simulazione FMI 2.0) e la pagina.
 * GPL-3.0, come tutto Joi.
 *
 * L'FMU statico esporta i suoi punti d'ingresso con il prefisso JoiCorpo_. Qui li avvolgiamo
 * in una manciata di funzioni semplici, che JS chiama con ccall/cwrap o direttamente dalla
 * tabella delle esportazioni. Niente master FMI in JavaScript: il passo, lo stato e le
 * letture/scritture per valueReference bastano a Joi.
 *
 * Gli slot di stato (joi_salva/joi_ripristina) servono a due cose:
 *   - il salvataggio del corpo fra una visita e l'altra (serializza/deserializza);
 *   - le prove di CTCS-HRRL: salva, fai un passo con un'azione, guarda dove sei finito, torna indietro.
 */
#define FMI2_FUNCTION_PREFIX JoiCorpo_
#include "fmi2Functions.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
/* Compilato anche in nativo, per confrontare i due corpi. */
#define EMSCRIPTEN_KEEPALIVE
#endif

#define JOI_SLOT 8

static fmi2Component comp = NULL;
static double tempo = 0.0;
static fmi2FMUstate slot[JOI_SLOT];
static char errore[1024] = "";
static int passi_falliti = 0;

static void joi_log(fmi2ComponentEnvironment env, fmi2String instanceName, fmi2Status status,
                    fmi2String category, fmi2String message, ...)
{
  char testo[1024];
  va_list ap;
  (void)env; (void)instanceName; (void)category;
  va_start(ap, message);
  vsnprintf(testo, sizeof(testo), message ? message : "(senza messaggio)", ap);
  va_end(ap);
  if (status != fmi2OK && status != fmi2Pending) {
    /* Solo l'ultimo messaggio: la pagina lo legge con joi_ultimo_errore(). */
    snprintf(errore, sizeof(errore), "%s", testo);
  }
  if (status == fmi2Error || status == fmi2Fatal) fprintf(stderr, "[corpo] %s\n", testo);
}

static fmi2CallbackFunctions richiami = {
  joi_log, calloc, free, NULL, NULL
};

EMSCRIPTEN_KEEPALIVE
const char* joi_ultimo_errore(void) { return errore; }

EMSCRIPTEN_KEEPALIVE
const char* joi_versione_fmi(void) { return fmi2GetVersion(); }

/* guid: quello di modelDescription.xml, graffe comprese.
 * risorse: cartella dove stanno JoiCorpo_init.bin e i JoiCorpo_Jac*.bin (di solito "/risorse").
 * Ritorna 0 se il corpo e' vivo e inizializzato. */
EMSCRIPTEN_KEEPALIVE
int joi_crea(const char* guid, const char* risorse, double t0, double tolleranza)
{
  fmi2Status s;
  if (comp) return -99;
  errore[0] = '\0';
  /* Il runtime accetta la cartella delle risorse solo come URI: gliela diamo come file://... */
  {
    char uri[512];
    if (strncmp(risorse, "file:", 5) == 0) snprintf(uri, sizeof(uri), "%s", risorse);
    else snprintf(uri, sizeof(uri), "file://%s", risorse);
    comp = fmi2Instantiate("JoiCorpo", fmi2CoSimulation, guid, uri, &richiami, fmi2False, fmi2False);
  }
  if (!comp) return -1;
  tempo = t0;
  s = fmi2SetupExperiment(comp, fmi2True, tolleranza, t0, fmi2False, 0.0);
  if (s > fmi2Warning) return -2;
  s = fmi2EnterInitializationMode(comp);
  if (s > fmi2Warning) return -3;
  s = fmi2ExitInitializationMode(comp);
  if (s > fmi2Warning) return -4;
  return 0;
}

/* Un passo di dt secondi fisiologici. Ritorna lo stato FMI (0 = ok, 1 = avviso). */
EMSCRIPTEN_KEEPALIVE
int joi_passo(double dt)
{
  fmi2Status s;
  if (!comp) return -1;
  s = fmi2DoStep(comp, tempo, dt, fmi2True);
  if (s <= fmi2Warning) tempo += dt; else passi_falliti++;
  return (int)s;
}

EMSCRIPTEN_KEEPALIVE double joi_tempo(void) { return tempo; }
EMSCRIPTEN_KEEPALIVE int joi_passi_falliti(void) { return passi_falliti; }

EMSCRIPTEN_KEEPALIVE
double joi_leggi(unsigned int vr)
{
  double v = 0.0;
  fmi2ValueReference r = vr;
  if (!comp) return 0.0;
  if (fmi2GetReal(comp, &r, 1, &v) > fmi2Warning) return 0.0;
  return v;
}

EMSCRIPTEN_KEEPALIVE
int joi_scrivi(unsigned int vr, double v)
{
  fmi2ValueReference r = vr;
  if (!comp) return -1;
  return (int)fmi2SetReal(comp, &r, 1, &v);
}

EMSCRIPTEN_KEEPALIVE
int joi_leggi_molti(const unsigned int* vr, double* fuori, int n)
{
  if (!comp || n <= 0) return -1;
  return (int)fmi2GetReal(comp, (const fmi2ValueReference*)vr, (size_t)n, fuori);
}

EMSCRIPTEN_KEEPALIVE
int joi_scrivi_molti(const unsigned int* vr, const double* val, int n)
{
  if (!comp || n <= 0) return -1;
  return (int)fmi2SetReal(comp, (const fmi2ValueReference*)vr, (size_t)n, val);
}

/* ---- stato del corpo ---- */

EMSCRIPTEN_KEEPALIVE
int joi_salva(int i)
{
  if (!comp || i < 0 || i >= JOI_SLOT) return -1;
  return (int)fmi2GetFMUstate(comp, &slot[i]);
}

EMSCRIPTEN_KEEPALIVE
int joi_ripristina(int i)
{
  if (!comp || i < 0 || i >= JOI_SLOT || !slot[i]) return -1;
  return (int)fmi2SetFMUstate(comp, slot[i]);
}

EMSCRIPTEN_KEEPALIVE
int joi_libera(int i)
{
  if (!comp || i < 0 || i >= JOI_SLOT || !slot[i]) return -1;
  { fmi2Status s = fmi2FreeFMUstate(comp, &slot[i]); slot[i] = NULL; return (int)s; }
}

EMSCRIPTEN_KEEPALIVE
int joi_dimensione_stato(int i)
{
  size_t n = 0;
  if (!comp || i < 0 || i >= JOI_SLOT || !slot[i]) return -1;
  if (fmi2SerializedFMUstateSize(comp, slot[i], &n) > fmi2Warning) return -2;
  return (int)n;
}

EMSCRIPTEN_KEEPALIVE
int joi_serializza(int i, char* buf, int n)
{
  if (!comp || i < 0 || i >= JOI_SLOT || !slot[i]) return -1;
  return (int)fmi2SerializeFMUstate(comp, slot[i], buf, (size_t)n);
}

EMSCRIPTEN_KEEPALIVE
int joi_deserializza(int i, const char* buf, int n)
{
  if (!comp || i < 0 || i >= JOI_SLOT) return -1;
  if (slot[i]) { fmi2FreeFMUstate(comp, &slot[i]); slot[i] = NULL; }
  return (int)fmi2DeSerializeFMUstate(comp, buf, (size_t)n, &slot[i]);
}

/* Il tempo non fa parte dello stato dell'FMU: la pagina lo rimette a posto da se'. */
EMSCRIPTEN_KEEPALIVE
void joi_imposta_tempo(double t) { tempo = t; }

EMSCRIPTEN_KEEPALIVE
void joi_termina(void)
{
  int i;
  if (!comp) return;
  for (i = 0; i < JOI_SLOT; i++) if (slot[i]) { fmi2FreeFMUstate(comp, &slot[i]); slot[i] = NULL; }
  fmi2Terminate(comp);
  fmi2FreeInstance(comp);
  comp = NULL;
}
