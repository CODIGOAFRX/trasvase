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
- **Clonar.** Copia un disco entero a otro, con Windows encendido y funcionando, y lo deja preparado para arrancar. También lo guarda en un archivo (`.vhdx`, que Windows abre con doble clic) y lo recupera después en un disco.
- **Actualizaciones.** Al abrirse, y cada seis horas mientras está abierto, pregunta a GitHub si hay una versión nueva. La baja, comprueba su huella SHA-256 y la instala cuando lo pides, nunca a mitad de una copia. No envía ningún dato tuyo.

## Cómo cuida tus archivos

1. Copia y relee el destino directamente del disco, sin pasar por la memoria de Windows.
2. Aparta el original con otro nombre. No lo borra.
3. Crea el enlace. Si algo falla, el original vuelve a su nombre.
4. Sólo libera el espacio cuando lo pides, y antes vuelve a mirar que no falte nada.

### Al clonar

1. Congela el disco con una instantánea de Windows (VSS) y copia lo que está en uso. Se salta la memoria volcada a disco (`pagefile.sys`, `hiberfil.sys`), que Windows rehace solo.
2. Relee los dos discos enteros y los compara.
3. Sólo entonces escribe el reparto en el disco nuevo. Si se corta antes, se queda vacío, nunca con pinta de estar entero.
4. Le da identificadores propios y corrige el menú de arranque, las letras de unidad y la recuperación, para que los dos discos puedan estar conectados a la vez.

No deja elegir como destino el disco de Windows, ni una pieza de un espacio de almacenamiento, ni un disco que no haya podido leer. Si hay algo abierto en el destino, no lo borra.

Cada mudanza se apunta en `%LOCALAPPDATA%\Trasvase\mudanzas.json` antes de empezar.

## Límites

- Clonar pide administrador, un disco con reparto GPT y un destino donde quepan sus particiones: todavía no las encoge.
- La copia de un disco con BitLocker sale sin cifrar. Actívalo en el nuevo.
- Un disco entero no se puede recuperar encima del Windows que está en marcha: hay que ponerlo en otro disco.
- Clonar está probado entre discos virtuales, con el registro y el menú de arranque de un Windows real. Prueba a arrancar el disco nuevo antes de borrar el viejo: ese paso todavía no se ha probado en un disco de verdad.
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
python pruebas/discos.py CARPETA_NUEVA   # clonar, entre discos virtuales (administrador)
```
