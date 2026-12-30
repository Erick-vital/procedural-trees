# Uniones de ramas principales del roble

29 de diciembre de 2026. Comparación con la [corteza elegida](../corteza-roble/informe.md)
sobre los mismos árboles. Semillas de estructura 3100, copa 17 y pintura 2718.

![Primera unión por edad](join0.jpg)

[Segunda unión](join1.jpg) · [Horquillas](fork.jpg) · [Árboles completos](edades.jpg) · [Ramas y sombras](ramas.jpg) ·
[Desglose de materiales, ramas modificadas y huellas](edades.json)

| Edad | Referencia | Candidata | Uniones | Coste adicional | Total |
|---|---|---|---:|---:|---:|
| Joven | 3.9.0 | 3.12.0 | 5 | 120 | 4656 |
| Maduro híbrido | 3.10.0 | 3.13.0 | 6 | 144 | 5869 |
| Centenario | 3.11.0 | 3.14.0 | 8 | 192 | 6294 |

## Método y límites

El eje de cada rama principal se cruza con las caras laterales del tronco.
Se añaden dos anillos entre los dos primeros originales. El primero ensancha
más la parte inferior y el segundo recupera gradualmente la sección. Las UV
y el pigmento se interpolan a lo largo del tramo. Blender orienta las normales
de la base hacia la superficie cercana del tronco. Los tubos siguen siendo
independientes y la veta puede cambiar de dirección al cruzar la unión.

Se omiten nacimientos con poco margen, ejes demasiado verticales, anclajes
cercanos y ramas que excederían el presupuesto. La rama p:6 del maduro
se conservó por su inclinación casi vertical (componente Z de 0,869 frente
al límite de 0,85). El coste es cuatro
triángulos por lado y se contabiliza antes de exportar. Se conservan la
selección B/B/C por edad y los dos materiales por GLB.

## Evaluación

La primera prueba dejaba un escalón bajo las ramas ascendentes. En la
segunda se inclinó el anillo según la dirección de la rama y se redujo
el ensanchamiento lateral. En el joven se aprecia aún una arista corta
en la parte inferior. En el maduro la silueta inferior se curva con más
suavidad hacia el tronco. Las hojas ocultan parte de las uniones en
algunas vistas.

Se superaron 47 pruebas dirigidas y la verificación de 36 capturas Godot
(seis vistas por edad y versión). Los tres GLB mantienen exactamente las posiciones, UV y normales exportadas
del follaje frente a las referencias. El error máximo de contacto entre
madera y láminas quedó por debajo de 0,000001 m en los tres ejemplares.
Se comprobaron las dos diagonales de las caras nuevas para detectar
inversiones y los límites de madera y árbol en casos sin margen. La
aceptación artística de los ejemplares completos sigue pendiente.

## Reproducción

Desde la raíz con el Toshiba conectado, las referencias de corteza disponibles
y una sesión gráfica de Godot. Para el lote verificado se usó
`artifacts/produccion/uniones-01/`. Elegir una carpeta nueva al repetir.

```sh
set -e
export PYTHONPATH=src
out=artifacts/produccion/otras-uniones
mkdir "$out"
for item in joven:3.12.0 maduro:3.13.0 centenario:3.14.0; do
    age=${item%:*}
    version=${item#*:}
    python3 -m treegen generate-blueprint "blueprints/roble_copa_ancha/$version.json" \
        --instance "presets/blueprints/uniones/$age.json" --output "$out/$age" --no-render
done
python3 scripts/review_oak_bark.py "$out" --reference artifacts/produccion/corteza-02
PYTHONPATH=src:tests python3 -m unittest test_oak_collars test_bark_study \
    test_oak_central_blueprint test_oak_colonization test_oak_young_volume \
    test_consolidation test_oak_centenarian_paint test_blueprints
```

Al importar en otro proyecto, asignar [el script de importación](../../../godot/oak_bark_import.gd)
a cada GLB y reimportar para activar el pigmento de la corteza.
