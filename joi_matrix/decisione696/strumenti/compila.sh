#!/bin/sh
# Joi 6.9.6: compila RL-ARD in WebAssembly. Serve Emscripten (emsdk_env.sh già caricato). Uso: sh compila.sh   → dati/joidecisione696.{js,wasm}   GPL-3.0.
set -e; Q=$(cd "$(dirname "$0")/.." && pwd)
em++ -std=c++17 -O2 -Wall -Wno-misleading-indentation -DNDEBUG -fno-exceptions -fno-rtti "$Q/cpp/api.cpp" -o "$Q/dati/joidecisione696.js" -flto -sMODULARIZE=1 -sEXPORT_NAME=JoiDecisione696 -sENVIRONMENT=web,worker,node -sFILESYSTEM=0 -sALLOW_MEMORY_GROWTH=1 -sEXPORTED_RUNTIME_METHODS=HEAPF64,HEAP32 -sEXPORTED_FUNCTIONS=_malloc,_free -sASSERTIONS=0 -sINCOMING_MODULE_JS_API=wasmBinary,print,printErr
ls -l "$Q"/dati/joidecisione696.*
