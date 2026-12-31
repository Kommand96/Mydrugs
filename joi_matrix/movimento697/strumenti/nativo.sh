#!/bin/bash
# motore nativo come libreria per Python → /dev/shm/tmp/libjoi.so
Q=/home/user/mydrugs/joi_matrix/motore_c; S=/dev/shm/mj/mujoco_src; O=${1:-/dev/shm/tmp/libjoi.so}; T=$(mktemp -d /dev/shm/tmp/oXXXX); F="-O3 -march=native -fPIC -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast -w -DJOI_DIAGNOSI -I$S/include -I$Q"
for f in /home/user/v697/py_motore.c $Q/joi_motore.c $Q/joi_tendini.c; do gcc -std=gnu11 $F -c $f -o $T/$(basename $f .c).o & done; g++ $F -std=c++17 -c $Q/joi_energia.cpp -o $T/en.o & wait
g++ -shared -o $O $T/*.o $(find $S/build_nativo/CMakeFiles/mujoco.dir -name "*.o") -Wl,--start-group $S/build_nativo/lib/*.a $(find $S/build_nativo/_deps -name "lodepng*.o") -Wl,--end-group -Wl,-Bsymbolic -Wl,--exclude-libs,ALL -lpthread -lm; rm -r $T; ls -la $O
