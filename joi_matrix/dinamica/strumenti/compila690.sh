#!/bin/bash
# Dinamica fra moduli: motore690.c -> js/motore690.b64 (WebAssembly SIMD, senza libreria). Vuole emsdk (emsdk_env.sh già letto).
cd "$(dirname "$0")/../js" && "$(dirname "$(which emcc)")/../bin/clang" --target=wasm32 -O3 -msimd128 -mbulk-memory -nostdlib -Wl,--no-entry -Wl,--export-memory -Wl,--initial-memory=1048576 -Wl,--max-memory=1073741824 -o /tmp/motore690.wasm motore690.c && base64 -w0 /tmp/motore690.wasm > motore690.b64 && ls -l /tmp/motore690.wasm motore690.b64
