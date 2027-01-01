#!/bin/bash
# Joi MATRIX — il motore per la pagina HTML: MuJoCo 3.17.0 + maestro CMC + riflessi + PMC con la sua rete, in WebAssembly,
# in un solo file JavaScript (il .wasm è dentro, in base64) da eseguire in un Web Worker.
# Joi 6.9.7: due versioni. «veloce» usa le istruzioni relaxed SIMD e l'ottimizzazione su tutto il programma (LTO): serve per i 100 Hz; l'altra va anche nei browser che non le hanno.
# uso: EMSDK=/percorso/emsdk ./compila_wasm_pagina.sh <mujoco_src> [semplice|veloce]     (MuJoCo già compilato in build_veloce e build_lto, vedi compila_wasm.sh)
set -e
SRC=${1:-$HOME/joi_wasm/mujoco_src}; source "$EMSDK/emsdk_env.sh" > /dev/null 2>&1; cd "$(dirname "$0")"; mkdir -p wasm
fai() {      # nome, cartella di MuJoCo, istruzioni
  local T=$(mktemp -d); local F="-O3 $3 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -w -I$SRC/include -I$SRC/src"
  for f in joi_pagina.c joi_motore.c joi_tendini.c joi_terreno.c; do emcc $F -c $f -o "$T/${f%.c}.o" & done; for f in joi_energia.cpp joi_pmc.cpp joi_previsione.cpp joi_alzata.cpp joi_pensa.cpp; do em++ $F -std=c++17 -c $f -o "$T/${f%.cpp}.o" & done; wait
  em++ -O3 $3 -o "wasm/$1.js" "$T"/*.o "$SRC/$2"/lib/*.a -sMODULARIZE=1 -sEXPORT_NAME=JoiMotoreWasm -sENVIRONMENT=web,worker,node -sSINGLE_FILE=1 -sFORCE_FILESYSTEM=1 -sEXPORTED_RUNTIME_METHODS=FS,HEAPF64,HEAP32,HEAPU8 -sEXPORTED_FUNCTIONS=_malloc,_free \
    -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sINITIAL_MEMORY=256MB -sSTACK_SIZE=8MB; rm -r "$T"; ls -la "wasm/$1.js"; }
[ "$2" = veloce ] || fai joi_motore_pagina build_veloce "-msimd128"
[ "$2" = semplice ] || fai joi_motore_veloce build_lto "-msimd128 -mrelaxed-simd -flto"
