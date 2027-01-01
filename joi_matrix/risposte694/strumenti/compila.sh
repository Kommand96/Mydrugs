#!/bin/sh
# Joi 6.9.4: compila i moduli C++ in WebAssembly. Serve Emscripten (emsdk_env.sh già caricato). Uso: sh compila.sh <cartella di uscita>   GPL-3.0.
set -e; Q=$(cd "$(dirname "$0")/../cpp" && pwd); O=${1:?cartella di uscita}; mkdir -p "$O"
em++ -std=c++17 -Os -Wall -Wno-unused -Wno-misleading-indentation -DNDEBUG -msimd128 -ffunction-sections -fdata-sections -I"$Q" "$Q/api.cpp" -o "$O/joimoduli694.js" -Wl,--gc-sections -flto=thin -sMODULARIZE=1 -sEXPORT_NAME=JoiModuli693 -sENVIRONMENT=web,worker,node -sFILESYSTEM=0 -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=16777216 -sEXPORTED_RUNTIME_METHODS=HEAPF32,HEAPF64,HEAP32,HEAPU8,UTF8ToString,stringToNewUTF8 -sEXPORTED_FUNCTIONS=_malloc,_free -sASSERTIONS=0 -sINCOMING_MODULE_JS_API=wasmBinary,print,printErr
ls -l "$O"/joimoduli694.*
