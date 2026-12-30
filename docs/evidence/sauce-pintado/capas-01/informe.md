# Sauce adulto · S3 y S4

30 de diciembre de 2026 · [Vídeo de Godot](../../../../artifacts/produccion/sauce-s4-01/viento.mp4)
· [Receta](../../../../configs/verification/willow-layers.json)
· [Verificación](verification.json)

La fila superior muestra el árbol 7100 completo. Debajo se ven las mismas
cortinas de cerca. De izquierda a derecha se comparan [Bóveda S2](../boveda-01/informe.md),
S4 optimizado y S4 de detalle. Se mantienen las pinturas, el encuadre y la luz.

![Sauce 7100 en reposo y acercamiento a los extremos](comparacion.jpg)

| Medida por árbol | S2 | S4 optimizado | S4 detalle |
| --- | ---: | ---: | ---: |
| Triángulos de madera | 2782 | 2350 | 4294 |
| Triángulos de follaje | 4200 | 4644 | 7512 |
| **Total** | **6982** | **6994** | **11 806** |
| Grupos de copa incluidas las transiciones | 224 | 272 | 320 |
| Grupos colgantes | 420 | 446 | 600 |
| Láminas con pliegue | 168 | 168 | 996 |
| Materiales | 2 | 2 | 2 |

## S3 · Redistribución de geometría

Las dos calidades conservan el tronco, las raíces, los cuatro brazos, las
16 horquillas y el origen, el codo y el extremo de las 84 hebras de S2.
También se conservan los 224 grupos de la parte alta de la copa. Las semillas
de estructura son 7100–7103, la de follaje es 17 y la de pintura es 2718.

Cada hebra tiene una guía de siete secciones. El optimizado selecciona
las doce hebras con mayor desviación de la recta, ponderada por la distancia
al centro. Conserva una sección intermedia en ellas y usa tres en las otras
72. Esto libera 432 triángulos para follaje respecto a S2. La variante de
detalle conserva las siete secciones en las 84 hebras. Solo esta variante
tiene la excepción de 10 000 a 12 000 triángulos solicitada por el usuario.

## S4 · Caídas y transición desde la copa

Las hebras hermanas comparten la dirección de la curva lateral con una
variación individual. Se distribuyen 446 grupos según el recorrido de las
guías, con entre tres y nueve por hebra. Los grupos siguen la tangente local
y se estrechan al final. Cada grupo tiene tres láminas cruzadas. En el
borde de la copa, 48 abanicos inclinados enlazan la rama con la caída.

Detalle incorpora otros 48 abanicos y 154 grupos finos laterales. Los
pliegues dan profundidad a las láminas. Los anclajes se recalculan sobre
la madera de cada calidad. La flexión y el retardo de las hebras se
calculan por distancia recorrida para que el movimiento siga el nuevo
espaciado de las secciones.

![De arriba abajo, semillas 7100 a 7103. Frente y perfil del optimizado seguidos de frente y perfil de detalle](controles.jpg)

En 7100 se aprecia la separación de los extremos inferiores, especialmente
a la izquierda del tronco. Detalle añade más hojas entre las caídas y deja
pasar menos fondo en algunos huecos. A árbol completo las dos siluetas son
muy cercanas. En los perfiles de 7101 y 7102 se sigue ocultando parte del
tronco. El optimizado muestra tramos más rectos al ocultar el follaje.

## Comprobaciones

- Blender 5.2.1. Se repitieron las doce exportaciones con GLB idénticos
  byte a byte. Los cuatro controles S2 coinciden también con los de
  `sauce-boveda-02`. Se cotejaron las caras, UV, colores, doble cara y
  pinturas embebidas. La madera mide 10 m en los cuatro casos.
- Las ocho variantes S4 suman 19 656 láminas. Alfa mínimo de 240/255 en
  el anclaje. Errores de contacto, base de viento y pivote inferiores a
  0,000001 m. Se verificaron los 75 vértices fijos de las cinco raíces
  por árbol. El borde inferior de las láminas queda por encima de 0,36 m
  en reposo.
- Godot 4.7.2 en Compatibility, MSAA 4×, sombras y recorte alfa. Se
  revisaron 136 capturas y fotogramas del vídeo de 14 s a 30 fps. En los
  doce casos el reposo coincide con las capas apagadas y la imagen cambia
  al invertir la dirección o avanzar el tiempo.
- 45 pruebas superadas. El ensayo cubre estos cuatro adultos. Quedan
  pendientes la valoración artística y cualquier decisión de catálogo.
  Se mantienen las recetas históricas. No se midieron FPS ni se implementó
  una transición automática de LOD para el sauce.

## Visor y reproducción

Con el [Toshiba montado](../../../almacenamiento.md), ejecutar
`./scripts/ver-sauce.sh --s4`. Las teclas 1, 2 y 3 eligen S2, S4 optimizado
y S4 detalle. El menú permite comparar cualquier pareja. Espacio pausa
el viento, H oculta el panel y R centra la cámara. Arrastrar para girar,
botón derecho para desplazar y rueda para acercarse.

En `artifacts/produccion/sauce-s4-01/<semilla>/models/` las carpetas
`dome`, `optimized` y `detail` contienen `tree.blend` y `tree.glb`.
El GLB contiene el árbol en reposo. El proyecto Godot utiliza atributos
de viento y shaders que se preparan al generar la entrega.

Para repetir con Blender, Godot con pantalla y GStreamer, usar una carpeta
de salida nueva desde la raíz del repositorio.

```sh
PYTHONPATH=src:tests python3 -m unittest test_willow_layers test_willow_dome test_willow_cascade test_willow_v2 test_willow_sample test_willow test_oak_wind test_oak_lod
python3 scripts/willow_layers.py artifacts/produccion/sauce-s4-repeticion --video
./scripts/ver-sauce.sh --s4 artifacts/produccion/sauce-s4-repeticion/godot
```
