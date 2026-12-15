#!/bin/bash
# Compila la memoria HRR di Joi 6.5 in WebAssembly (un solo file JS con il wasm incluso, istanziazione sincrona).
set -e
cd "$(dirname "$0")"
source "${EMSDK:-/home/user/joi_wasm/emsdk}/emsdk_env.sh" >/dev/null 2>&1
mkdir -p wasm
emcc -O3 -msimd128 joi_hrr.c -o wasm/joi_hrr.js \
  -sMODULARIZE=1 -sEXPORT_NAME=JoiHRRWasm -sSINGLE_FILE=1 -sWASM_ASYNC_COMPILATION=0 \
  -sENVIRONMENT=web,worker,node -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=64MB -sMAXIMUM_MEMORY=2GB \
  -sEXPORTED_RUNTIME_METHODS=HEAPF32,HEAPF64,HEAPU32 -sEXPORTED_FUNCTIONS=_malloc,_free
ls -la wasm/joi_hrr.js
