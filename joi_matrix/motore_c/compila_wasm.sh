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
V="-msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast"
if [ ! -f "$B/lib/libmujoco.a" ]; then
  (cd "$LAVORO/mujoco_src" && emcmake cmake -B build_wasm -DCMAKE_BUILD_TYPE=Release \
    -DMUJOCO_BUILD_EXAMPLES=OFF -DMUJOCO_BUILD_SIMULATE=OFF -DMUJOCO_BUILD_TESTS=OFF \
    -DMUJOCO_BUILD_TESTS_WASM=OFF -DMUJOCO_TEST_PYTHON_UTIL=OFF -DMUJOCO_WASM_THREADS=OFF \
    "-DCMAKE_C_FLAGS=$V" "-DCMAKE_CXX_FLAGS=$V" && cmake --build build_wasm --target mujoco -j4)
fi
cd "$(dirname "$0")"
F="-O3 -msimd128 -fno-math-errno -fassociative-math -fno-signed-zeros -fno-trapping-math -ffp-contract=fast"
mkdir -p wasm
emcc $F -I"$LAVORO/mujoco_src/include" -c prova_nativa.c -o "$LAVORO/prova.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_motore.c -o "$LAVORO/motore.o"
emcc $F -I"$LAVORO/mujoco_src/include" -c joi_tendini.c -o "$LAVORO/tendini.o"
em++ -O3 -msimd128 -o wasm/prova_wasm.js "$LAVORO/prova.o" "$LAVORO/motore.o" "$LAVORO/tendini.o" "$B"/lib/*.a \
  -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=4GB -sENVIRONMENT=node -sEXIT_RUNTIME=1
echo "pronto: node wasm/prova_wasm.js dati"
