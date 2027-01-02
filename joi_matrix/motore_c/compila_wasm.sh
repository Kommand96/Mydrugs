#!/bin/bash
# Joi MATRIX — compila MuJoCo 3.17.0 e il motore di Joi in WebAssembly (node; SIMD a 128 bit).
# uso: EMSDK=/percorso/emsdk ./compila_wasm.sh [cartella_lavoro]
set -e
LAVORO=${1:-$HOME/joi_wasm}
mkdir -p "$LAVORO"
source "$EMSDK/emsdk_env.sh"
if [ ! -d "$LAVORO/mujoco_src" ]; then
  git clone --depth 1 --branch 3.17.0 https://github.com/google-deepmind/mujoco.git "$LAVORO/mujoco_src"
fi
B="$LAVORO/mujoco_src/build_wasm"
# Joi 6.9.7: due agganci per le routine veloci di Joi (tendini e Cholesky)
QUI="$(cd "$(dirname "$0")" && pwd)"
(cd "$LAVORO/mujoco_src" && { git apply --check "$QUI/mujoco_joi.patch" 2>/dev/null && git apply "$QUI/mujoco_joi.patch" || true; })
# MuJoCo tre volte: build_wasm (prove in node) e build_veloce (pagina, SIMD a 128 bit), build_lto (pagina, relaxed SIMD e ottimizzazione su tutto il programma: 100 Hz)
fai() {      # cartella, opzioni
  [ -f "$LAVORO/mujoco_src/$1/lib/libmujoco.a" ] && return
  (cd "$LAVORO/mujoco_src" && emcmake cmake -B "$1" -DCMAKE_BUILD_TYPE=Release \
    -DMUJOCO_BUILD_EXAMPLES=OFF -DMUJOCO_BUILD_SIMULATE=OFF -DMUJOCO_BUILD_TESTS=OFF \
    -DMUJOCO_BUILD_TESTS_WASM=OFF -DMUJOCO_TEST_PYTHON_UTIL=OFF -DMUJOCO_WASM_THREADS=OFF \
    "-DCMAKE_C_FLAGS=$2 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast" "-DCMAKE_CXX_FLAGS=$3" && cmake --build "$1" --target mujoco -j4)
}
V="-msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast"
fai build_wasm "-msimd128" "$V"; ln -sfn build_wasm "$LAVORO/mujoco_src/build_veloce"; fai build_lto "-flto -msimd128 -mrelaxed-simd" "-flto -msimd128 -mrelaxed-simd"
cd "$(dirname "$0")"
F="-O3 -msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast"
mkdir -p wasm
emcc $F -I"$LAVORO/mujoco_src/include" -c prova_nativa.c -o "$LAVORO/prova.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_motore.c -o "$LAVORO/motore.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_tendini.c -o "$LAVORO/tendini.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_terreno.c -o "$LAVORO/terreno.o"
em++ -O3 -msimd128 -o wasm/prova_wasm.js "$LAVORO/prova.o" "$LAVORO/motore.o" "$LAVORO/tendini.o" "$LAVORO/terreno.o" "$B"/lib/*.a \
  -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sENVIRONMENT=node -sEXIT_RUNTIME=1
echo "pronto: node wasm/prova_wasm.js dati; per la pagina: ./compila_wasm_pagina.sh $LAVORO/mujoco_src"
