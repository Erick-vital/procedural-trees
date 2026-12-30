# LOD automático del roble maduro

30 de diciembre de 2026 · [Recorrido del 3100 en Godot](../../../artifacts/produccion/lod-01/3100/lod.mp4) · [Proyecto interactivo](../../../artifacts/produccion/lod-01/3100/godot/project.godot) · [Mediciones y huellas](control.json)

Con el [Toshiba montado](../../almacenamiento.md), ejecutar `./scripts/ver-lod.sh`
y activar **Recorrido automático**. La rueda regula la distancia y arrastrar
gira la cámara. **0–4** fuerzan un nivel sin mover la cámara, **A** vuelve a
la selección automática, **Z** amplía la imagen y **H** oculta el panel.
Se pueden pausar el viento y cambiar la dirección e intensidad.

De izquierda a derecha se ven LOD0, 1, 2, 3 y 4. Cada fila muestra el mismo
maduro 3100 en reposo desde un ángulo distinto. La ampliación deliberada
permite ver dónde se pierden ramas y cómo cambian los huecos.

![Comparación de los cinco niveles a escala común](niveles.jpg)

## Resultados de la familia 0.1.0

| Nivel | Distancia al alejarse | 3100 | 5 | 11 | 22 |
|---|---|---:|---:|---:|---:|
| 0 · D original | 0–15 m | 11 999 | 12 000 | 12 000 | 11 999 |
| 1 | 15–35 m | 6998 | 6998 | 6997 | 6997 |
| 2 | 35–65 m | 3499 | 3500 | 3498 | 3500 |
| 3 | 65–120 m | 1199 | 1200 | 1199 | 1200 |
| 4 · Impostor | Desde 120 m | 2 | 2 | 2 | 2 |

Cada columna procede de un único [maestro D 4.7.0](../follaje-detalle/f8/informe.md)
con la semilla indicada, copa 17 y pintura 2718. Solo el maestro usa la excepción
de detalle. Se conserva E como receta optimizada independiente. Aunque el
recuento del 3100 en E y LOD1 coincide, sus mallas y grupos difieren.

El [algoritmo](../../../src/treegen/oak_lod.py) ordena los grupos por tamaño
y separación en tres dimensiones. Cada nivel toma un subconjunto del anterior,
conserva sus antecesores y paga primero las tres láminas y el tubo mínimo de
cada rama necesaria. LOD3 favorece reutilizar ramas una vez cubiertos los
extremos. El presupuesto restante permite recuperar secciones según la
desviación del eje y el grosor. LOD1 conserva el tronco, raíces y primarias
del maestro. LOD2 y LOD3 sustituyen las raíces por una base ensanchada.
Se vuelve a encajar cada nacimiento y se ancla cada grupo en una arista del
tubo simplificado. Los pliegues se reducen a dos triángulos por lámina.
Las UV del tallo se conservan. Las áreas de los grupos descartados se reparten
entre vecinos con una compensación limitada de tamaño.

El 3100 tiene 560, 510, 244 y 86 grupos. Se descartó una primera variante de
LOD3 con 65 grupos que agrandaba demasiado las ramillas. Tras conservar más
apoyos y moderar la compensación, el exceso de área proyectada del 3100 pasó
del 19–23 % en una versión intermedia de 86 grupos al 3–8 % en la final.

## Integración en Godot

El [nodo de LOD](../../../godot/lod/tree.gd) mide la distancia de la cámara
al centro local (0, 6,6 m, 0), compensando la escala uniforme. Al acercarse
cambia al 96,5 % de cada umbral para evitar oscilaciones. Entre vecinos se
dibujan las dos mallas durante 0,30 s con patrones de píxeles complementarios.
La segunda se oculta incluso si la cámara se detiene. Los saltos de varios
niveles y el modo manual son inmediatos. Los recuentos de la tabla son por
nivel estable. El fundido dibuja temporalmente la suma de los dos niveles.

Las instancias de un mismo proyecto comparten cinco mallas y dos materiales.
Las cuatro mallas 3D usan el [viento aprobado](../viento/informe.md).
El impostor es un plano vertical con recorte alfa y flexión general. El material
de follaje elige una de 16 vistas de un atlas RGBA de 2048 × 2048 generado
en Godot directamente desde LOD0. La vista se elige por acimut en cada pase,
incluidas las sombras. La luz del impostor queda horneada. Hay saltos entre
ángulos, especialmente al orbitar, y se pierde profundidad en vistas altas.
El LOD3 cambia huecos, ramas finas y la base del tronco. El patrón del fundido
puede percibirse durante el cambio.

Para reutilizar la familia en el proyecto generado, añadir un controlador
`res://wind/environment.gd` a la escena y llamar a `setup` una vez por ejemplar.
Usar árboles verticales con giro libre en Y y escala uniforme. Ejemplo para un Node3D
con una cámara activa.

```gdscript
var wind = preload("res://wind/environment.gd").new()
var oak = preload("res://lod/tree.gd").new()

func _ready():
    add_child(wind)
    add_child(oak)
    oak.setup(wind)
```

Se entrega un proyecto por semilla. Las rutas de las mallas y el atlas se
resuelven en la raíz de cada proyecto. El GLB suelto contiene la geometría
estática. Mantener las mallas `.res`, los scripts y sus dependencias para el
cambio automático. Quedan fuera la agrupación de árboles en MultiMesh, el
streaming, otras especies y las mediciones de rendimiento.

## Verificación

- Blender 5.2.1 y Godot 4.7.2 Compatibility, RTX 5060, 1280 × 800, MSAA 4×.
  Se revisaron 132 capturas, cuatro familias con 33 cada una. Los controles
  incluyen vistas a escala común, sombras y tres fases en cada umbral.
  La revisión artística del usuario queda pendiente.
- La primera comprobación en ventana desde el Toshiba agotó su límite de
  45 s. Se verificó el recorrido de ida y vuelta con dibujo explícito y
  después con el bucle normal sin sincronización vertical. El lanzador
  desactiva esa sincronización y limita el visor a 60 FPS.
- Se validaron 16 GLB completos con las dos pinturas, geometría, UV, normales,
  contactos y atributos de viento. Cada exportación derivada comprueba también
  los nacimientos contra las superficies padre en Blender. Error máximo de
  contacto de tallo inferior a 0,55 µm. Los 12 GLB derivados y sus atributos
  se reprodujeron byte por byte. 22 pruebas dirigidas superadas.
- La [medición](../../../src/treegen/oak_lod_evaluation.py) compara la máscara
  de cada nivel con LOD0 sin suelo ni viento, en cuatro ángulos por árbol.
  Se ocupa un píxel cuando algún canal se separa más de 16/255 del fondo.
  La mediana del área de intersección dividida por la unión fue 0,933, 0,878,
  0,747 y 0,868 para LOD1–4. La mayor diferencia de media de canal RGB
  sobre las máscaras fue de 4,02 sobre 255. Son medidas de cobertura y color.
  No certifican continuidad visual en todos los ángulos ni mejoras de FPS.

## Repetición

Requiere los lotes F4 de maduro D en `artifacts/produccion/ramillas-01`
o la raíz equivalente con `--source`. Usar una carpeta nueva. Las variables
`BLENDER_BIN` y `GODOT_BIN` permiten cambiar los ejecutables. El vídeo opcional
requiere GStreamer y x264. Se puede preparar en temporales rápidos y cotejar
la copia final en el Toshiba. Cada salida conserva el proyecto, los GLB, las
fuentes Blender de los derivados, `lod.json`, `review.json` y las capturas.

```sh
out=artifacts/produccion/lod-repeticion
python3 scripts/oak_lod.py "$out/3100" --video
for seed in 5 11 22
do
  python3 scripts/oak_lod.py "$out/$seed" --seed "$seed" || break
done
./scripts/ver-lod.sh "$out/3100/godot"
PYTHONPATH=src:tests timeout 175 python3 -m unittest test_oak_lod test_oak_wind test_oak_detail test_oak_detail_branch
```
