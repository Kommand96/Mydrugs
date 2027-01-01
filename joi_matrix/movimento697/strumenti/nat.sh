#!/bin/bash
# motore nativo di prova in WebAssembly con i tempi per parte: nat.sh <uscita.js> [-DJOI_TEMPI]
. /home/user/emsdk/emsdk_env.sh >/dev/null 2>&1; Q=/home/user/mydrugs/joi_matrix/motore_c; T=$(mktemp -d /dev/shm/tmp/nXXXX); S=/dev/shm/mj/mujoco_src; F="-O3 ${OPZ:--msimd128} -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast $2 -I$S/include"
for f in prova_nativa joi_motore joi_tendini; do emcc $F -c $Q/$f.c -o $T/$f.o & done; wait; em++ -O3 ${OPZ:--msimd128} $T/*.o ${B:-$S/build_veloce}/lib/*.a -o $1 -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB --profiling-funcs; rm -r $T
