# Diseño de Trasvase

Ventana nativa. Referencia que dio Pedro: opencode.ai/es/data. Boceto elegido: «Carriles».

## Mundo

- Fondo `#0C0C0C`, paneles `#161616` con filete `#2B2B2B` de 1 px, zona activa `#242424`. Esquinas rectas y sin sombras.
- Texto blanco `#FAFAFA`, gris `#AEAEAE` y tenue `#8F8F8F`. Nada de texto por debajo de 13.
- Letra: Consolas, normal y negrita. Tamaños 13, 16, 18, 24 (18 en ventana estrecha) y 52 para la cifra principal.
- Los títulos llevan el nombre en blanco y lo que lo completa en gris: «Mudanzas. A otro disco, sin romper rutas.»
- Lo vacío se rellena de puntos: el espacio libre de un disco y el mapa antes de empezar.

## Color: sólo en los datos

| Color | Significa |
|---|---|
| `#5F7EE0` | Idéntico, leído byte a byte |
| `#35467C` | Copiado sin comprobar, o sólo mismo tamaño y fecha |
| `#FAFAFA` en el mapa | Comprobándose |
| `#F0584C` | Falta, error o disco casi lleno |
| `#FF8A00` | Distinto o aviso |
| `#7C9CFF` | Lo que está activo: foco, trabajo en marcha y velocidad medida |

Las carpetas usan otra paleta de ocho, sin naranja, rojo ni azul para no confundirse con los estados.
Nunca se llama «idéntico» a algo que no se ha leído entero.

## Piezas (`src/app/piezas.blood`)

- `boton`: Principal (blanco, uno por pantalla), Normal, Callado (acciones repetidas en filas) y Peligro (sólo para borrar).
- `mapa`: hasta mil celdas en 40 columnas; en cada celda manda lo peor que tenga dentro.
- `carril`, `tira` y `puntos` para tamaños y discos. `ruta` y `selector` para carpetas.
- Confirmar un borrado va dentro de su fila, no en una ventana aparte, y dice qué se borra y si tiene vuelta.

- `ficha` (en `clonar.blood`): un disco que se elige. Si no se puede, dice por qué y no responde.
- Clonar nunca trae el destino elegido. El botón rojo nombra el disco y lo que se pierde.

## Movimiento

Tiempos de transitions.dev pasados a muelles sin rebote: pestañas y entradas 250 ms, botones 200 ms, barras 400 ms.
Las filas se deslizan a su sitio al reordenarse. Si Windows tiene las animaciones quitadas, aquí tampoco hay.

## Medidas

Barra lateral 232, margen 36, separación entre bloques 22, entre filas 4. Tamaño mínimo 1120 × 640: todo tiene que caber ahí.
