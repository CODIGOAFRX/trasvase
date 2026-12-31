#!/usr/bin/env bash
# Comprueba y compila Trasvase. Uso: scripts/compilar.sh
cd "$(dirname "$0")/.." && source scripts/entorno.sh && blood check --all-errors && mkdir -p salida && blood build trasvase.ventana.main -o salida/Trasvase.exe
