# Trasvase

App de escritorio en **Blood 0.0.28** (motor e interfaz). Lee `PRODUCT.md` y `DESIGN.md` antes de tocar nada visible.

- `src/motor/`: discos, recorrido, copia, enlaces, mudanzas y velocidad. Sin nada de ventana.
- `src/app/`: `taller` (dos hilos: mirar y mover), `estado`, `paginas`, `piezas`, `ventana` (arranque y órdenes).
- Discos enteros: `fisico` (cuál se puede borrar), `instantanea` (VSS), `imagen` (la copia), `arranque` (menú, letras y recuperación) y `encargo`
  (la hoja de memoria entre la ventana y el mismo programa lanzado con `--disco` y permiso de administrador). Su pantalla es `src/app/clonar.blood`.
- `version` busca, baja y comprueba la última versión publicada en GitHub. Al sacar una versión, el número va en `src/motor/version.blood`, `package.blood` y
  `scripts/instalador.iss`, y el archivo publicado tiene que llamarse `Instalar-Trasvase.exe` y la etiqueta `vX.Y.Z`: si no, los programas instalados no la encuentran.
- `src/cli/`: orden de consola para probar el motor. No se reparte.
- `pruebas/motor.py` prueba el motor desde fuera; `pruebas/ventana.py` maneja y captura la ventana sin usar el ratón.

- `src/demo/`: la misma ventana con datos inventados, para el navegador. `web/compilar.sh` la compila y `web/llevar.sh` la copia al portfolio.

## Reglas

- Nunca se borra ni se sustituye un original sin haber comprobado antes la copia.
- Toda mudanza se apunta en el diario antes de empezar. Si no se puede apuntar, no se hace.
- Un cambio en `src/motor` obliga a pasar `scripts/probar.sh` entero.
- Clonar discos sólo se prueba con `pruebas/discos.py` (pide administrador), que crea sus propios discos virtuales. Nunca contra uno de verdad.
- Antes de borrar un disco manda `Disco.intocable` y `no_sirve`: ante la duda, no se puede. El reparto se escribe al final, ya comprobado todo.
- Para probar la ventana, `TRASVASE_DATOS` apunta a otra carpeta: no uses el diario de verdad.
- En Windows, `truncate()` de Python escribe ceros de verdad: no crees archivos enormes así.

## Blood, lo que no es evidente

- Los tipos de letra propios van en los huecos 16 en adelante.
- `std.sys.Env` y los servicios sin `shareable` no pueden llegar a un hilo: se leen antes y se pasan.
- Los hilos se limitan a los núcleos del procesador.
- El selector de carpetas es propio: el de Windows (`ui.desktop`) corre en el hilo de la ventana y se quedó colgado en las pruebas.
- Las llamadas `@indirect` (COM) sólo las puede dar el `main` del programa, no el de la consola: por eso `trasvase-cli` lanza `Trasvase.exe`.
- `RegLoadKey` y `reg load` fallan en Windows 11 26300: se usa `RegLoadAppKey`, que abre el registro sólo para el proceso.
- `std.path` sólo entiende `/`; para rutas de Windows, `trasvase.win.padre` y `nombre`.
