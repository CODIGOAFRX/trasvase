#!/usr/bin/env bash
# Compila la demo y la copia al portfolio, que está en la carpeta de al lado.
set -e
cd "$(dirname "$0")/.."
bash web/compilar.sh
D=../portfolio/proyecto/trasvase
mkdir -p $D/demo $D/fuentes
cp web/demo/* $D/demo/
cp web/fuentes/* $D/fuentes/
