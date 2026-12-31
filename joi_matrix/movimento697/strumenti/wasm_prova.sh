#!/bin/bash
# lo stesso banco di prova del PMC, in WebAssembly per node:  wasm_prova.sh <uscita.js>    ambiente: B, OPZ, X
. /home/user/emsdk/emsdk_env.sh > /dev/null 2>&1; S=/dev/shm/mj/mujoco_src; B=${B:-$S/build_veloce}; O=$1; Q=/home/user/mydrugs/joi_matrix/motore_c; T=$(mktemp -d /dev/shm/tmp/wXXXX); SI=${OPZ:--msimd128}
F="-O3 $SI -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -w $X -I$S/include -I$S/src -I$Q"
for f in /home/user/v697/prova_pmc.c $Q/joi_motore.c $Q/joi_tendini.c; do emcc $F -c $f -o $T/$(basename $f .c).o & done; for f in $Q/joi_energia.cpp $Q/joi_pmc.cpp; do em++ $F -std=c++17 -c $f -o $T/$(basename $f .cpp).o & done; wait
em++ -O3 $SI -o $O $T/*.o $B/lib/*.a -sENVIRONMENT=node -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sINITIAL_MEMORY=256MB -sSTACK_SIZE=8MB -sEXIT_RUNTIME=1; rm -r $T; ls -la $O ${O%.js}.wasm | cut -c20-
