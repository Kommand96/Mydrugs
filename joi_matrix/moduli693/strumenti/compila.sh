#!/bin/bash
# Joi 6.9.3: compila i moduli C++. compila.sh nativo <prova.cpp> <uscita> | compila.sh wasm <uscita.js>    GPL-3.0
set -e; Q="$(cd "$(dirname "$0")/.." && pwd)"; T="$Q/terzi"; O="${OGGETTI:-/dev/shm/joi693}"
INC="-I$T/ponte -I$T/vg/src -I$T/libhandlegraph/include -I$T/libbdsg/include -I$T/structures/include -I$T/sparsepp"
SRC="$T/vg/src/algorithms/k_widest_paths.cpp $T/vg/src/algorithms/simplify_siblings.cpp $T/vg/src/algorithms/merge.cpp $T/libbdsg/src/hash_graph.cpp $T/libbdsg/src/utility.cpp $(ls $T/libhandlegraph/src/*.cpp)"
CC=g++; OPZ="-std=c++17 -O2 -w -DNDEBUG"; D="$O/nativo"; if [ "$1" = wasm ]; then source /home/user/emsdk/emsdk_env.sh >/dev/null 2>&1; CC=em++; OPZ="-std=c++17 -Os -w -DNDEBUG -msimd128 -ffunction-sections -fdata-sections"; D="$O/wasm"; fi
mkdir -p "$D"; export CC OPZ INC D; for f in $SRC; do o="$D/$(basename $f .cpp).o"; [ -f "$o" ] || echo "$f"; done | xargs -r -P4 -I{} bash -c '$CC $OPZ $INC -c {} -o $D/$(basename {} .cpp).o'
if [ "$1" = nativo ]; then g++ $OPZ $INC $EXTRA "$2" $D/*.o -o "$3"
else em++ $OPZ $INC "$Q/cpp/api.cpp" $D/*.o -o "$2" -Wl,--gc-sections -flto=thin -sMODULARIZE=1 -sEXPORT_NAME=JoiModuli693 -sENVIRONMENT=web,worker,node -sFILESYSTEM=0 -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=16777216 -sEXPORTED_RUNTIME_METHODS=HEAPF32,HEAPF64,HEAP32,HEAPU8,UTF8ToString,stringToNewUTF8 -sEXPORTED_FUNCTIONS=_malloc,_free -sASSERTIONS=0 -sINCOMING_MODULE_JS_API=wasmBinary,print,printErr; fi
