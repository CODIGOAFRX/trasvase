#!/usr/bin/env bash
# Compila el programa y crea salida/Instalar-Trasvase.exe
set -e
cd "$(dirname "$0")/.."
bash scripts/compilar.sh
MSYS_NO_PATHCONV=1 "$LOCALAPPDATA/Programs/Inno Setup 6/ISCC.exe" /Q 'scripts\instalador.iss'
ls -l salida/Instalar-Trasvase.exe
