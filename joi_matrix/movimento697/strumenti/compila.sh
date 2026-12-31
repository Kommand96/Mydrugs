#!/bin/bash
# compila.sh <uscita.js> [opzioni in piu' per emcc...]   ambiente: B = cartella di MuJoCo compilato, OPZ = opzioni SIMD
set -e; . /home/user/emsdk/emsdk_env.sh > /dev/null 2>&1; S=/dev/shm/mj/mujoco_src; B=${B:-$S/build_wasm}; O=$1; shift; Q=/home/user/mydrugs/joi_matrix/motore_c; T=$(mktemp -d /dev/shm/tmp/cXXXX); SI=${OPZ:--msimd128}
F="-O3 $SI -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -I$S/include -I$S/src $EXTRA"
(emcc $F -c $Q/joi_pagina.c -o $T/pagina.o & emcc $F -c $Q/joi_motore.c -o $T/motore.o & em++ $F -std=c++17 -c $Q/joi_energia.cpp -o $T/energia.o & emcc $F -c $Q/joi_tendini.c -o $T/tendini.o & wait)
em++ -O3 $SI $EXTRA -o $O $T/*.o $B/lib/*.a -sMODULARIZE=1 -sEXPORT_NAME=JoiMotoreWasm -sENVIRONMENT=web,worker,node -sSINGLE_FILE=1 -sFORCE_FILESYSTEM=1 -sEXPORTED_RUNTIME_METHODS=FS,HEAPF64,HEAP32 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sINITIAL_MEMORY=256MB "$@"; rm -r $T; ls -la $O | cut -c20-
