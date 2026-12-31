#!/bin/bash
# il motore della pagina, nativo, con il terreno → $1   (SORG: il programma di prova, che include pagina_nat.c)
Q=/home/user/mydrugs/joi_matrix/motore_c; S=${S:-/dev/shm/mj/mujoco_src}; O=${1:?}; mkdir -p /dev/shm/tmp; T=$(mktemp -d /dev/shm/tmp/oXXXX); F="-O3 -march=native -fPIC -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -w $X -I$S/include -I$S/src -I$Q -I$T"
grep -v "emscripten.h" $Q/joi_pagina.c > $T/pagina_nat.c; for f in ${SORG:?} $Q/joi_motore.c $Q/joi_tendini.c $Q/joi_terreno.c; do gcc -std=gnu11 $F -c $f -o $T/$(basename $f .c).o & done; for f in $Q/joi_energia.cpp $Q/joi_pmc.cpp $Q/joi_previsione.cpp $(ls $Q/joi_alzata.cpp 2>/dev/null); do g++ $F -std=c++17 -c $f -o $T/$(basename $f .cpp).o & done; wait
g++ -o $O $T/*.o $(find $S/build_nativo/CMakeFiles/mujoco.dir -name "*.o") -Wl,--start-group $S/build_nativo/lib/*.a $(find $S/build_nativo/_deps -name "lodepng*.o") -Wl,--end-group -lpthread -lm; rm -r "$T"
