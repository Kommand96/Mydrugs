#!/usr/bin/env python3
"""Joi 6.5.3 — rattoppa le fonti C dell'FMU di JoiCorpo perche' si compilino in WebAssembly.

OpenModelica genera queste fonti da capo a ogni esportazione, quindi i rattoppi vanno
riapplicati ogni volta: li tiene questo script, non un file .diff.

Uso: python3 rattoppa_fmu.py /percorso/al/556.fmutmp/sources

I quattro rattoppi, con il perche':

1. CMakeLists.txt — Emscripten non e' una piattaforma FMI e il CMakeLists si ferma con
   "Unknown target system". Le fonti pero' si compilano benissimo: aggiungiamo il caso.

2. external_solvers/ilaenv.c e dtrtri.c — queste fonti tradotte da f2c dichiarano
   s_copy e s_cat come se tornassero un int, mentre in s_copy.c e s_cat.c tornano void.
   Con due firme diverse wasm-ld genera un ponte che fa "drop" di un valore che non c'e',
   e il modulo WebAssembly non si lascia nemmeno compilare ("not enough arguments on the
   stack for drop"). Nativamente la stessa discrepanza passa inosservata.

3. sundials_lapack_defs.h — stessa storia per dgetrf_ e dgetrs_, dichiarate void qui e
   int nelle fonti f2c. (SUNLinSol_LapackDense e' comunque codice morto: kinsol lo sceglie
   solo con -nlsLS=lapack.)

4. util/omc_init.h + fmi-export/fmu_model_interface.c.inc — senza pthreads (WebAssembly a
   un filo solo) pthread_getspecific torna sempre NULL e nessuno scrive il globale che
   dovrebbe sostituirla, cosi' il runtime non ritrova il suo threadData: ogni assert del
   modello diventa "Internal error ... the simulation is aborted" invece del longjmp che il
   risolutore non lineare prende per riprovare. Physiomodel di assert ne lancia parecchi
   durante l'inizializzazione, quindi senza questo il corpo non parte proprio.
"""
import sys, os

def sostituisci(percorso, vecchio, nuovo, quante=1):
    with open(percorso, encoding='utf-8') as f:
        s = f.read()
    if nuovo.split('\n')[0] in s and vecchio not in s:
        return False  # gia' rattoppato
    n = s.count(vecchio)
    if n != quante:
        raise SystemExit(f"{percorso}: trovate {n} occorrenze invece di {quante} di:\n{vecchio[:120]}")
    with open(percorso, 'w', encoding='utf-8') as f:
        f.write(s.replace(vecchio, nuovo))
    return True

def main(fonti):
    fatti = []

    # 1. CMakeLists: Emscripten come piattaforma
    if sostituisci(os.path.join(fonti, 'CMakeLists.txt'),
'''elseif(${CMAKE_SYSTEM_NAME} STREQUAL "Darwin")
  set(FMU_TARGET_SYSTEM_NAME "darwin")
else()''',
'''elseif(${CMAKE_SYSTEM_NAME} STREQUAL "Darwin")
  set(FMU_TARGET_SYSTEM_NAME "darwin")
elseif(${CMAKE_SYSTEM_NAME} STREQUAL "Emscripten")
  # Joi 6.5.3: WebAssembly non e' una piattaforma FMI, ma le fonti si compilano lo stesso.
  set(FMU_TARGET_SYSTEM_NAME "wasm")
else()'''):
        fatti.append('CMakeLists.txt')

    # 2. f2c: s_copy e s_cat tornano void
    if sostituisci(os.path.join(fonti, 'external_solvers/ilaenv.c'),
'''    /* Subroutine */ int s_copy(char *, char *, ftnlen, ftnlen);''',
'''    /* Joi 6.5.3: s_copy e' definita void in s_copy.c; dichiararla int qui fa generare a wasm-ld un drop senza valore. */
    extern void s_copy(char *, char *, ftnlen, ftnlen);'''):
        fatti.append('ilaenv.c')
    if sostituisci(os.path.join(fonti, 'external_solvers/dtrtri.c'),
'''    /* Subroutine */ int s_cat(char *, char **, integer *, integer *, ftnlen);''',
'''    /* Joi 6.5.3: s_cat e' definita VOID in s_cat.c (vedi ilaenv.c). */
    extern void s_cat(char *, char **, integer *, integer *, ftnlen);'''):
        fatti.append('dtrtri.c')

    # 3. SUNDIALS: dgetrf_/dgetrs_ tornano int nelle fonti f2c
    p = os.path.join(fonti, 'sundials_lapack_defs.h')
    for f in ('dgetrf_f77', 'dgetrs_f77'):
        if sostituisci(p, 'extern void ' + f, 'extern int ' + f):
            fatti.append(p + ':' + f)

    # 4. il threadData globale quando non ci sono i pthreads
    if sostituisci(os.path.join(fonti, 'util/omc_init.h'),
'''  assert(key==mmc_thread_data_key);
  return NULL;''',
'''  /* Joi 6.5.3: senza pthreads qui tornava NULL e il runtime non ritrovava mai il suo
     threadData; gli assert del modello diventavano un'uscita secca invece del longjmp
     che il risolutore non lineare prende per riprovare. Il corpo e' uno solo: basta il globale. */
  assert(key==mmc_thread_data_key);
  return OMC_MAIN_THREADDATA_NAME;'''):
        fatti.append('omc_init.h')
    if sostituisci(os.path.join(fonti, 'fmi-export/fmu_model_interface.c.inc'),
'''#if defined(OM_HAVE_PTHREADS)
  pthread_setspecific(mmc_thread_data_key, comp->threadData);
#endif
}''',
'''#if defined(OM_HAVE_PTHREADS)
  pthread_setspecific(mmc_thread_data_key, comp->threadData);
#else
  OMC_MAIN_THREADDATA_NAME = comp->threadData;  /* Joi 6.5.3, vedi util/omc_init.h */
#endif
}'''):
        fatti.append('fmu_model_interface.c.inc')

    print('rattoppi applicati:', ', '.join(fatti) if fatti else 'nessuno (gia\' a posto)')

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
