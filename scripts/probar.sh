#!/usr/bin/env bash
# Pruebas de pantallas (Blood) y del motor con archivos de verdad.
# Uso: scripts/probar.sh CARPETA_NUEVA_EN_UN_DISCO CARPETA_NUEVA_EN_OTRO
cd "$(dirname "$0")/.." && source scripts/entorno.sh
[ $# -eq 2 ] || { echo "Uso: scripts/probar.sh 'C:\carpeta-nueva' 'D:\carpeta-nueva'"; exit 2; }
blood test || exit 1
blood build trasvase.cli.main -o salida/trasvase-cli.exe || exit 1
export PYTHONIOENCODING=utf8
python pruebas/motor.py salida/trasvase-cli.exe "$1-1" "$2-1" 1 & a=$!
python pruebas/motor.py salida/trasvase-cli.exe "$1-2" "$2-2" 2 & b=$!
wait $a; ra=$?; wait $b; rb=$?; exit $((ra + rb))
