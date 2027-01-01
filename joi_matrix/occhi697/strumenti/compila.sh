#!/bin/bash
# gli occhi in WebAssembly:  EMSDK=/percorso/emsdk ./compila.sh
set -e; . "${EMSDK:-/home/user/emsdk}/emsdk_env.sh" > /dev/null 2>&1; cd "$(dirname "$0")/.."
em++ -O3 -std=c++17 -msimd128 -ffast-math cpp/occhi.cpp -o dati/joiocchi697.js -sMODULARIZE=1 -sEXPORT_NAME=JoiOcchi697 -sENVIRONMENT=web,worker,node -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=33554432 -sFILESYSTEM=0 -sINCOMING_MODULE_JS_API=wasmBinary \
  -sEXPORTED_FUNCTIONS=_malloc,_free,_oc_crea,_oc_libera,_oc_immagini,_oc_campi,_oc_testa,_oc_prepara,_oc_passo,_oc_corpo,_oc_guarda,_oc_ferma,_oc_stato,_oc_corteccia,_oc_oggetti,_oc_pesi,_oc_ritaglio,_oc_ritaglia,_oc_dimentica,_oc_prova_pupilla,_oc_prova_risposta,_oc_prova_buio \
  -sEXPORTED_RUNTIME_METHODS=HEAPF32,HEAPF64,HEAP32
ls -la dati | cut -c20-
