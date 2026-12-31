# Trasvase

[Descargar para Windows](https://github.com/CODIGOAFRX/trasvase/releases/latest/download/Instalar-Trasvase.exe) · [Probarlo en el navegador](https://www.pedrogomez.dev/proyecto/trasvase/)

Programa de Windows para saber qué llena cada disco, pasar carpetas de uno a otro y tener la certeza de que no falta nada.
El motor y la ventana están escritos en [Blood](https://github.com/anomalyco/blood).

## Qué hace

- **Discos.** Espacio, modelo, temperatura, vida útil y prueba de velocidad.
- **Espacio.** Qué ocupa cada carpeta, de mayor a menor. Sale mientras cuenta.
- **Comparar.** Qué falta y qué es distinto entre dos carpetas, byte a byte o sólo por tamaño y fecha. No escribe nada.
- **Trasvases.** Copia varios archivos a la vez y después relee los dos lados. Se puede pausar, cancelar y repetir: sigue donde lo dejó.
- **Mudanzas.** Lleva una carpeta a otro disco y deja un enlace en su ruta de siempre, así los programas la siguen encontrando. Se puede deshacer.

## Cómo cuida tus archivos

1. Copia y relee el destino directamente del disco, sin pasar por la memoria de Windows.
2. Aparta el original con otro nombre. No lo borra.
3. Crea el enlace. Si algo falla, el original vuelve a su nombre.
4. Sólo libera el espacio cuando lo pides, y antes vuelve a mirar que no falte nada.

Cada mudanza se apunta en `%LOCALAPPDATA%\Trasvase\mudanzas.json` antes de empezar.

## Límites

- No formatea, no reparte discos y no clona Windows.
- No copia los permisos especiales (ACL): los archivos heredan los de la carpeta de destino.
- La salud del disco sólo sale en los NVMe. En los SATA haría falta administrador.
- Blood está en fase muy temprana y en Windows es experimental.

## Demo en el navegador

[pedrogomez.dev/proyecto/trasvase](https://www.pedrogomez.dev/proyecto/trasvase/) enseña esta misma interfaz compilada a WebAssembly, con discos y archivos inventados.
Está en `src/demo` y se genera con `web/compilar.sh`. El anfitrión de `web/anfitrion` es el de Blood, con licencia MIT.

## Compilar

Todo lo necesario vive en `D:\herramientas\blood` (Blood 0.0.28, LLVM y las bibliotecas de Microsoft). Desde Git Bash:

```sh
scripts/compilar.sh      # salida/Trasvase.exe
scripts/instalador.sh    # salida/Instalar-Trasvase.exe
scripts/probar.sh        # pantallas y motor
```
