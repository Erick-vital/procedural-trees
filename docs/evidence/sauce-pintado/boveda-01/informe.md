# Sauce adulto S2 · Bóveda

30 de diciembre de 2026 · [Vídeo en el Toshiba](../../../../artifacts/produccion/sauce-boveda-02/viento.mp4)
· [Receta de ensayo](../../../../configs/verification/willow-dome.json)
· [Datos de verificación](verification.json).

El usuario valoró positivamente el [follaje Cascada](../cascada-01/informe.md)
y pidió replantear la arquitectura del sauce. A la izquierda se ve el adulto
1.1.0 y a la derecha la propuesta S2, ambos con semillas 7100/17/2718 y en
reposo. El diseño nuevo queda pendiente de valoración artística. Se mantiene
1.1.0 en el catálogo de producción.

![Dos sauces completos en Godot, actual a la izquierda y Bóveda a la derecha](ambos.jpg)

## Arquitectura

La [guía de sauce de ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree/blob/0a246aff3b4439c457edbe6ea6d10490749690b3/docs/trees/weeping-willow.md)
y su [receta de ejemplo](https://github.com/SamG-Coder/ProcThreeTree/blob/0a246aff3b4439c457edbe6ea6d10490749690b3/docs/files/trees/weeping-willow.json)
sirvieron para estudiar la separación entre las bifurcaciones de carga, la
extensión de las ramas en profundidad y la longitud de las hebras. La
implementación usa curvas y parámetros propios. No incorpora código, modelos
ni pintura de ese proyecto.

![Estructuras sin follaje, misma posición y cámara](esqueletos.jpg)

El pie se ensancha sobre cinco raíces. El tronco se inclina y cambia de
dirección antes de repartir la carga entre cuatro brazos, cada uno con tres
ramas exteriores y una interior. Las ramas ascienden y se arquean hacia el
borde. Las interiores sostienen el volumen alto de la copa. De ellas parten
tres hebras por rama, frente a seis por rama exterior.

El primer ensayo ocultaba casi todo el tronco. La segunda pasada separa
la altura de los remates según el ángulo y la profundidad. Dos sectores de
caída más corta permiten ver la horquilla desde algunos ángulos. La regla
gira con el árbol y es independiente de la cámara. Se conserva la pintura
de corteza y hojas 0.1.0 y la representación Cascada de la muestra S1.

| Medida por árbol | Actual 1.1.0 | S2 |
| --- | ---: | ---: |
| Brazos principales | 8 | 4 |
| Hebras | 56 | 84 |
| Grupos de copa / colgantes | 307 / 280 | 224 / 420 |
| Triángulos de madera | 3172 | 2782 |
| Triángulos de follaje | 3522 | 4200 |
| Total | 6694 | 6982 |
| Materiales | 2 | 2 |

Las hebras finas tienen tres lados. Cada una lleva cinco grupos de tres
láminas fijas y dos pliegues selectivos. El viento hereda la flexión en cada
bifurcación y añade retardo en las puntas. El comparador mantiene estático
el árbol de referencia. Los atributos de viento se preparan para Godot junto
al GLB. El GLB independiente conserva la geometría en reposo.

## Verificación y límites

![Semillas 7100–7103 de arriba abajo. Frente, perfil, copa y viento](controles.jpg)

- Cuatro casos completos en Blender 5.2.1, altura de madera de 10 m. Las ocho
  exportaciones de candidato y control se repitieron idénticas. Caras, UV,
  imágenes embebidas, pigmento del follaje nuevo y presupuestos comprobados.
- En los cuatro candidatos se verificaron 7728 láminas,
  1932 por árbol. Alfa mínimo 240/255 en el anclaje. Error de contacto y
  residual del pivote inferiores a 0.000001 m en los controles numéricos.
  Los 75 vértices de las cinco raíces quedan fijos. La lámina más baja se
  mantiene a más de 0.38 m del suelo en reposo.
- Godot 4.7.2 Compatibility, MSAA 4×, doble cara, recorte alfa 0.5, mipmaps y
  sombras. Se revisaron 71 capturas y fotogramas del vídeo de 14 s a 30 fps.
  En todos los casos la imagen con capas desactivadas coincide con el reposo.
  Hubo respuesta al invertir el viento y cambiar de instante.
- La vista frontal de 7100 abre un claro marcado. En otros perfiles las
  cortinas se solapan y ocultan parte del tronco. Se pueden distinguir algunos
  segmentos angulosos al ocultar las hojas. Las uniones se superponen, sin
  soldadura ni garantía frente a todos los cruces. Las pruebas cubren los
  cuatro casos del ensayo, sin LOD de sauce ni medición de rendimiento.

## Reproducción

Con el [Toshiba montado](../../../almacenamiento.md), ejecutar
`./scripts/ver-sauce.sh --adulto`. Usar 1, 2 o 3 para elegir la referencia,
S2 o la pareja. El selector de semilla permite cambiar de ejemplar. La casilla
«Mostrar solo madera» oculta las hojas. Espacio pausa, R centra y H oculta el
panel. Arrastrar para girar y usar la rueda para acercarse.

Desde la raíz, con Blender, Godot con pantalla y GStreamer para el vídeo,
ejecutar en un directorio de salida nuevo. Las 40 pruebas indicadas pasaron.

```sh
PYTHONPATH=src:tests python3 -m unittest test_willow_dome test_willow_cascade test_willow_v2 test_willow_sample test_willow test_oak_wind test_oak_lod
python3 scripts/willow_dome.py artifacts/produccion/sauce-boveda-repeticion --video
./scripts/ver-sauce.sh --adulto artifacts/produccion/sauce-boveda-repeticion/godot
```

En `artifacts/produccion/sauce-boveda-02/<semilla>/models/` se conservan
`reference/tree.glb` y `foliage/tree.glb`, ambos con su fuente Blender.
