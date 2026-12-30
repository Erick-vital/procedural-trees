# Pino P2 · Adulto estratificado y viento

30 de diciembre de 2026 · [Plan](../../../../plans/consolidacion.md)
· [Receta](../../../../configs/verification/pine-layers.json)
· [Mediciones y huellas](verification.json)
· [Vídeo en el Toshiba](../../../../artifacts/produccion/pino-p2-02/viento.mp4)

A la izquierda, el [pino 2.3.0 aprobado](../pp4-laminas/informe.md).
A la derecha, P2 con la [rama C elegida](../distribucion-01/user-acceptance.json).
El adulto y su movimiento quedan pendientes de valoración artística.

![Comparación a escala común del piloto 5100 en Godot](comparacion.png)

## Forma y presupuesto

Se conservan los 12 m, las posiciones de inserción de las 48 primarias,
las pinturas y los ocho pisos del pino de origen. Se mantiene la distribución
de C sobre la nueva madera. Las ramas bajas se arquean, las intermedias se
abren y las superiores ascienden. El pie gana un 17 % de radio y recupera
el perfil del tronco por encima del primer tramo. Cada rama tiene un cuello
adicional y una boca interior oculta. Los cuellos se solapan con el tronco.

El primer ensayo dejaba visible un 57,27 % de fondo en la banda alta.
Se redujo un 5 % el alcance de los dos primeros pisos y se amplió hasta
un 34 % arriba. En las ramas cortas, las dimensiones de las ramillas parten
de una longitud de referencia mínima de 1,52 m, con límite de altura en
11,97 m. Las tres cruzadas de la guía conservan sus anclajes.

| Geometría de P2 | Triángulos |
| --- | ---: |
| Tronco y pie | 204 |
| 48 primarias, incluidos los cuellos | 2496 |
| 576 grupos de acículas y tres de la guía | 4050 |
| **Total por modelo** | **6750** |

Dos materiales. La proyección de P1 usaba una cota de 2300 triángulos de
madera histórica. La nueva madera suma 2700. Los cuatro GLB de referencia
tienen entre 4518 y 4554 triángulos. No se midieron FPS.

## Comparación visual

![Controles de los cuatro pinos, referencia arriba y P2 abajo](controles.jpg)

Se mide el fondo visible en una franja central de 120 píxeles de ancho
(unos 2 m), con cámara ortográfica horizontal, altura de encuadre de 13,4 m,
1280 × 800, sin suelo y con fondo magenta. Se usa el umbral
`min(R,B) − G ≥ 128`. Los porcentajes promedian ocho ángulos por semilla.

| Altura | Fondo en 2.3.0 | Fondo en P2 | Vistas con menos fondo en P2 |
| --- | ---: | ---: | ---: |
| 2–5 m | 32,75 % | 11,26 % | 32/32 |
| 5–8 m | 38,56 % | 27,34 % | 32/32 |
| 8–11 m | 29,40 % | 29,04 % | 18/32 |
| 5–9 m | 36,72 % | 26,94 % | 32/32 |

La zona baja es más tupida y aún se distinguen claros entre pisos.
La parte alta varía con la orientación. La franja incluye madera y acículas.
Estas mediciones describen la proyección central. No miden volumen físico.

## Verificación

- Semillas base 5100–5103, copa 97–100, pintura 2718. Blender 5.2.1 LTS.
  Ocho GLB, dos exportaciones idénticas de cada uno y reimportación.
  Se contrastaron caras, normales y UV de los controles con los archivos
  aprobados y se comprobaron las huellas de los dos atlas.
- 1158 anclajes de lámina por adulto verificados en caras y UV del GLB con
  los atributos de viento serializados. Dos anillos fijos, 48 secciones
  iniciales que heredan la flexión del tronco y 579 pivotes compartidos
  por pares de láminas.
- Godot 4.7.2 Compatibility, 165 capturas. Revisión visual de una selección
  de comparaciones, vistas inferiores, madera, sombras, detalle, distancia
  y fotogramas del vídeo. Con las capas desactivadas la imagen coincide con
  el reposo en las cuatro semillas. Con viento se verificó respuesta al
  tiempo y la dirección. Vídeo H.264 de 14 segundos a 30 FPS.
- El GLB contiene la geometría y la pintura. El viento utiliza los recursos
  de malla y shaders del proyecto Godot, con el control 2.3.0 estático.

## Abrir y reproducir

Con el [Toshiba montado](../../../almacenamiento.md), usar
`./scripts/ver-pino.sh --adulto`. Seleccionar semilla, modelo o comparación.
Se pueden aislar la madera y las cuatro capas del movimiento. El visor de
la rama P1 permanece disponible con `./scripts/ver-pino.sh`.
Modelos GLB y Blender en
`artifacts/produccion/pino-p2-02/<semilla>/models/estratificada/`.

Para repetir las 63 pruebas y la revisión con Blender, Godot con pantalla y
GStreamer, usar carpetas nuevas.

```sh
PYTHONPATH=src:tests python3 -m unittest test_pine_layers test_birch_distribution test_birch_clusters test_birch_joints test_pine_distribution test_pine test_pine_painted test_pine_painted_cards test_pine_painted_review test_pine_painted_sample test_pine_painted_volume test_pine_painted_wood test_pine_revision test_pine_performance test_oak_wind
python3 scripts/pine_layers.py artifacts/produccion/pino-p2-repeticion --build-only
python3 scripts/pine_layers.py artifacts/produccion/pino-p2-repeticion --review-only --video
python3 scripts/pine_layers_evidence.py artifacts/produccion/pino-p2-repeticion artifacts/produccion/pino-p2-repeticion/informe
./scripts/ver-pino.sh --adulto artifacts/produccion/pino-p2-repeticion/godot
```
