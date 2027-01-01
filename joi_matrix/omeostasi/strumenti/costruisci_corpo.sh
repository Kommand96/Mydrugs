#!/bin/bash
# Joi 6.5.3 — dal modello Modelica al modulo WebAssembly del corpo.
#
#   1. omc esporta JoiCorpo come FMU 2.0 di co-simulazione, in sole fonti C;
#   2. rattoppa_fmu.py sistema le fonti per WebAssembly (il perche' sta nello script);
#   3. emcmake/emcc le compilano e le legano al ponte joi_corpo_glue.c;
#   4. estraiamo il GUID e la mappa nome -> valueReference che la pagina usa.
#
# IMPORTANTE: --fmiFilter=none. Con il valore predefinito (internal) l'FMU viene fuori con
# il rene in uno stato non fisiologico (GFR dieci volte troppo alta, pO2 tubulare negativa)
# e il corpo si acidifica di 0,2 di pH in un'ora. Con "none" l'FMU riproduce la simulazione
# di riferimento di OpenModelica a sette cifre. Non toccare senza rifare il confronto.
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
RADICE="$(cd "$QUI/.." && pwd)"
LAVORO="${1:-/tmp/joi_corpo}"
EMSDK="${EMSDK:-$HOME/emsdk}"

mkdir -p "$LAVORO"
cd "$LAVORO"
# Physiomodel legge i suoi ingressi da io/input.txt, con il percorso relativo alla cartella di lavoro
cp -r "${PHYSIOMODEL_IO:-$HOME/.openmodelica/libraries/Physiomodel 1.0.0/io}" . 2>/dev/null || true

echo "== 1. esporto l'FMU (circa 40 s)"
cat > esporta.mos <<MOS
loadModel(Modelica, {"4.0.0"}); getErrorString();
loadModel(Physiolibrary, {"2.3.2"}); getErrorString();
loadModel(Physiomodel); getErrorString();
loadFile("$RADICE/modelica/JoiSetup.mo"); getErrorString();
loadFile("$RADICE/modelica/JoiCorpo.mo"); getErrorString();
setCommandLineOptions("-n=$(nproc) --fmiFilter=none"); getErrorString();
translateModelFMU(JoiCorpo, version="2.0", fmuType="cs", platforms={"static"}); getErrorString();
MOS
omc esporta.mos > esporta.log 2>&1 || { tail -20 esporta.log; exit 1; }
FONTI="$LAVORO/556.fmutmp/sources"
[ -d "$FONTI" ] || { echo "fonti dell'FMU non trovate"; tail -20 esporta.log; exit 1; }

echo "== 2. rattoppi per WebAssembly"
python3 "$QUI/rattoppa_fmu.py" "$FONTI"

echo "== 3. compilo in WebAssembly (circa 30 s su 4 fili)"
# shellcheck disable=SC1091
# emsdk_env.sh usa variabili non definite e comandi che tornano non-zero: con set -eu
# si interromperebbe a meta', prima di esportare il PATH.
set +eu
source "$EMSDK/emsdk_env.sh" >/dev/null 2>&1 || true
set -eu
command -v emcmake >/dev/null || { echo "emcmake non trovato: controlla EMSDK=$EMSDK"; exit 1; }
rm -rf costruzione && mkdir costruzione && cd costruzione
emcmake cmake -S "$FONTI" -B . \
  -DBUILD_SHARED_LIBS=OFF -DRUNTIME_DEPENDENCIES_LEVEL=none \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_DISABLE_FIND_PACKAGE_Threads=ON > cmake.log 2>&1
cmake --build . -j"$(nproc)" > compila.log 2>&1

emcc -O2 -I"$FONTI/fmi" "$RADICE/wasm/joi_corpo_glue.c" JoiCorpo.a omc_fmu_solvers.a \
  $( [ -f omc_fmu_zlib.a ] && echo omc_fmu_zlib.a ) \
  $( [ -f omc_fmu_dummy_usertab.a ] && echo omc_fmu_dummy_usertab.a ) \
  -sMODULARIZE=1 -sEXPORT_NAME=JoiCorpoModulo -sFORCE_FILESYSTEM=1 -sALLOW_MEMORY_GROWTH=1 \
  -sSTACK_SIZE=16MB -sEXIT_RUNTIME=0 \
  -sEXPORTED_RUNTIME_METHODS=ccall,cwrap,FS,UTF8ToString,HEAPF64,HEAPU32,HEAPU8 \
  -sEXPORTED_FUNCTIONS=_malloc,_free \
  -o joicorpo.js 2> lega.log

# E una seconda volta con il .wasm dentro al .js: la pagina di Joi e' un file solo.
emcc -O2 -I"$FONTI/fmi" "$RADICE/wasm/joi_corpo_glue.c" JoiCorpo.a omc_fmu_solvers.a \
  $( [ -f omc_fmu_zlib.a ] && echo omc_fmu_zlib.a ) \
  $( [ -f omc_fmu_dummy_usertab.a ] && echo omc_fmu_dummy_usertab.a ) \
  -sMODULARIZE=1 -sEXPORT_NAME=JoiCorpoModulo -sFORCE_FILESYSTEM=1 -sALLOW_MEMORY_GROWTH=1 \
  -sSTACK_SIZE=16MB -sEXIT_RUNTIME=0 -sSINGLE_FILE=1 \
  -sEXPORTED_RUNTIME_METHODS=ccall,cwrap,FS,UTF8ToString,HEAPF64,HEAPU32,HEAPU8 \
  -sEXPORTED_FUNCTIONS=_malloc,_free \
  -o joicorpo_pagina.js 2> lega_pagina.log

echo "== 4. GUID e mappa delle variabili"
python3 "$QUI/mappa_variabili.py" "$LAVORO/556.fmutmp/modelDescription.xml" "$LAVORO/corpo_variabili.json"

echo "== 5. le risorse in un solo file JS per la pagina"
python3 "$QUI/impacchetta_risorse.py" "$LAVORO" "$LAVORO/costruzione/risorse_corpo.js"

echo
echo "fatto:"
ls -la "$LAVORO/costruzione/joicorpo.js" "$LAVORO/costruzione/joicorpo.wasm" \
  "$LAVORO/costruzione/joicorpo_pagina.js" "$LAVORO/costruzione/risorse_corpo.js"
echo "risorse da mettere nel filesystem virtuale: $LAVORO/556.fmutmp/resources (JoiCorpo_init.bin e i JoiCorpo_Jac*.bin)"
echo "ingressi di Physiomodel: $LAVORO/io/input.txt"
