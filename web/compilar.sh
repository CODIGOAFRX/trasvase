#!/usr/bin/env bash
# Compila la demo a WebAssembly y junta el anfitrión de Blood. Sale en web/demo.
set -e
cd "$(dirname "$0")/.." && source scripts/entorno.sh
unset LIB INCLUDE
WASI=$(ls -d /d/herramientas/blood/wasi/wasi-sdk-* | head -1)
export PATH="$WASI/bin:$PATH" BLOOD_CC="$(cygpath -m "$WASI/bin/clang.exe")"
# Clang 23.1.6 vectoriza mal algún bucle: sin SIMD no hay nada que vectorizar.
export BLOOD_CPU=-mno-simd128
blood build trasvase --cdylib --target wasm32-unknown-unknown -o web/demo/surface.wasm
cp web/anfitrion/* web/demo/
cp web/demo.html web/demo/index.html
cp web/demo.css web/demo/
