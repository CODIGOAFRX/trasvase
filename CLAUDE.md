# Trasvase

App de escritorio en **Blood 0.0.28** (motor e interfaz). Lee `PRODUCT.md` y `DESIGN.md` antes de tocar nada visible.

- `src/motor/`: discos, recorrido, copia, enlaces, mudanzas y velocidad. Sin nada de ventana.
- `src/app/`: `taller` (dos hilos: mirar y mover), `estado`, `paginas`, `piezas`, `ventana` (arranque y órdenes).
- `src/cli/`: orden de consola para probar el motor. No se reparte.
- `pruebas/motor.py` prueba el motor desde fuera; `pruebas/ventana.py` maneja y captura la ventana sin usar el ratón.

- `src/demo/`: la misma ventana con datos inventados, para el navegador. `web/compilar.sh` la compila y `web/llevar.sh` la copia al portfolio.

## Reglas

- Nunca se borra ni se sustituye un original sin haber comprobado antes la copia.
- Toda mudanza se apunta en el diario antes de empezar. Si no se puede apuntar, no se hace.
- Un cambio en `src/motor` obliga a pasar `scripts/probar.sh` entero.
- Para probar la ventana, `TRASVASE_DATOS` apunta a otra carpeta: no uses el diario de verdad.
- En Windows, `truncate()` de Python escribe ceros de verdad: no crees archivos enormes así.

## Blood, lo que no es evidente

- Los tipos de letra propios van en los huecos 16 en adelante.
- `std.sys.Env` y los servicios sin `shareable` no pueden llegar a un hilo: se leen antes y se pasan.
- Los hilos se limitan a los núcleos del procesador.
- El selector de carpetas es propio: el de Windows (`ui.desktop`) corre en el hilo de la ventana y se quedó colgado en las pruebas.
- `std.path` sólo entiende `/`; para rutas de Windows, `trasvase.win.padre` y `nombre`.
