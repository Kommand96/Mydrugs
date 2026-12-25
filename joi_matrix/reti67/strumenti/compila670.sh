#!/bin/sh
# compila nucleo670.c (clang, WebAssembly SIMD) e scrive js/nucleo670.b64. GPL-3.0.
set -e; cd "$(dirname "$0")/../js"
clang --target=wasm32 -O3 -msimd128 -nostdlib -fno-builtin -Wl,--no-entry -Wl,--export-memory -Wl,-z,stack-size=8192 -Wl,--strip-all -o /tmp/nucleo670.wasm nucleo670.c
base64 -w0 /tmp/nucleo670.wasm > nucleo670.b64; ls -l /tmp/nucleo670.wasm; rm /tmp/nucleo670.wasm
