#!/bin/sh
# Compila mini.c: WebAssembly con istruzioni «relaxed», WebAssembly SIMD di base, e libreria nativa per le misure. GPL-3.0.
set -e; cd "$(dirname "$0")"; U=${1:-/home/user/v659}
W="--target=wasm32 -O3 -ffp-contract=off -fno-math-errno -nostdlib -fno-builtin-memset -fno-builtin-memcpy -Wl,--no-entry -Wl,--export-memory -Wl,-z,stack-size=65536"
clang $W -msimd128 -mrelaxed-simd -o "$U/mini_r.wasm" mini.c; clang $W -msimd128 -o "$U/mini_s.wasm" mini.c
clang -O3 -march=native -mprefer-vector-width=512 -ffp-contract=off -fno-math-errno -fno-trapping-math -Wno-invalid-feature-combination -shared -fPIC -o "$U/libmini.so" mini.c -lm; ls -la "$U"/mini_*.wasm "$U/libmini.so"
