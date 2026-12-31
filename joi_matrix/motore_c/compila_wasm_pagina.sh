#!/bin/bash
# Joi MATRIX — il motore per la pagina HTML: MuJoCo 3.17.0 + maestro CMC + riflessi in WebAssembly,
# in un solo file JavaScript (il .wasm è dentro, in base64) da eseguire in un Web Worker.
# uso: EMSDK=/percorso/emsdk ./compila_wasm_pagina.sh [cartella_lavoro]   (dopo compila_wasm.sh, che compila MuJoCo)
set -e
LAVORO=${1:-$HOME/joi_wasm}
source "$EMSDK/emsdk_env.sh"
B="$LAVORO/mujoco_src/build_wasm"
cd "$(dirname "$0")"
F="-O3 -msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast"
mkdir -p wasm
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_pagina.c -o "$LAVORO/pagina.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_motore.c -o "$LAVORO/motore.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_tendini.c -o "$LAVORO/tendini.o"
em++ $F -std=c++17 -I"$LAVORO/mujoco_src/include" -c joi_energia.cpp -o "$LAVORO/energia.o"
em++ -O3 -msimd128 -o wasm/joi_motore_pagina.js "$LAVORO/pagina.o" "$LAVORO/motore.o" "$LAVORO/energia.o" "$LAVORO/tendini.o" "$B"/lib/*.a \
  -sMODULARIZE=1 -sEXPORT_NAME=JoiMotoreWasm -sENVIRONMENT=web,worker,node -sSINGLE_FILE=1 \
  -sFORCE_FILESYSTEM=1 -sEXPORTED_RUNTIME_METHODS=FS,HEAPF64,HEAP32 \
  -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sINITIAL_MEMORY=256MB
echo "pronto: wasm/joi_motore_pagina.js"
