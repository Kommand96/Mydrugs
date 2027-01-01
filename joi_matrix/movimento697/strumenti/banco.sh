#!/bin/bash
# compila il banco di prova delle traiettorie → $1
. /home/user/emsdk/emsdk_env.sh >/dev/null 2>&1; J=/home/user/mydrugs/joi_matrix; Q=$J/motore_c; T=$(mktemp -d /dev/shm/tmp/tXXXX); S=/dev/shm/mj/mujoco_src; F="-O3 -msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -I$S/include -I$Q"
for f in $J/movimento697/prove/prova_traiettorie.c $Q/joi_motore.c $Q/joi_tendini.c; do emcc $F -c $f -o $T/$(basename $f .c).o & done; em++ $F -std=c++17 -c $Q/joi_energia.cpp -o $T/en.o & wait
em++ -O3 -msimd128 $T/*.o $S/build_veloce/lib/*.a -o $1 -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB; rm -r $T
