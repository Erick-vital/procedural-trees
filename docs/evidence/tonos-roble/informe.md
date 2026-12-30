# Variación de verdes en la copa

29 de diciembre de 2026. Comparación con las [copas de plenitud](../plenitud-roble/informe.md).
Semillas 3100, 17 y 2718. Se conservan las versiones anteriores.
Aceptación artística pendiente.

![Comparación de las tres edades en Godot](frente.jpg)

[Detalle de la pintura](detalle.jpg) · [Desde arriba](arriba.jpg) ·
[Sombras](sombra.jpg) · [Datos y huellas](tonos.json)

| Edad | Referencia | Nueva receta | Vértices de láminas antes de exportar | Triángulos |
|---|---|---|---:|---:|
| Joven | 3.18.0 | 3.21.0 | 3168 | 4962 |
| Maduro híbrido | 3.19.0 | 3.22.0 | 3072 | 6159 |
| Centenario | 3.20.0 | 3.23.0 | 3168 | 6568 |

## Pigmento y uso

El color se calcula en RGB lineal por vértice. El 38 % de la exposición
depende de la altura dentro de la copa, el 30 % de la distancia al eje del
árbol y el 32 % del espacio hasta el octavo grupo más próximo. Se usan los
percentiles 10 y 90 de ese espaciado para limitar el efecto de ramas aisladas.
La semilla de pintura varía suavemente la calidez por soporte. Es una
aproximación espacial independiente de la dirección del sol.

El GLB almacena el multiplicador en COLOR_0 con 16 bits normalizados y alfa
uno. En Godot, asignar [oak_bark_import.gd](../../../godot/oak_bark_import.gd)
como script de importación y reimportar. El adaptador activa el pigmento
lineal y aplica un factor de color (1,07, 1,065, 1) en la hoja para realzar
las puntas. No añade emisión. Los GLB históricos con follaje blanco uniforme
conservan el tratamiento anterior. Otros visores pueden diferir por la
interpretación del color de vértice y la ausencia del realce de Godot.

## Revisión

Pasaron 56 pruebas dirigidas. Se generaron 36 capturas de Godot, seis por edad y versión. La mayor diferencia visible
es la profundidad de los verdes bajo las ramas y en los grupos interiores.
Las puntas conservan amarillos cálidos. En el centenario aparecen verdes
más fríos en las zonas bajas. Se mantienen los huecos cenitales de las
referencias. Las vistas de detalle muestran que se conservan las pinceladas.

Se cotejaron posiciones, normales, UV y triángulos de ambos materiales con
los GLB anteriores. Las texturas y los anclajes se conservaron. Tras fijar
la precisión antes de Blender se verificó la coincidencia de los colores
por posición y esquina de triángulo en los tres GLB. Una prueba negativa
por edad alteró un valor en memoria y confirmó que el verificador lo rechaza.

## Reproducir

Comparador del Toshiba en `artifacts/produccion/tonos-01/index.html`.
Desde la raíz con el lote de referencia disponible, usar una carpeta nueva
y una sesión gráfica de Godot.

```sh
set -e
export PYTHONPATH=src
out=artifacts/produccion/otros-tonos
mkdir "$out"
for item in joven:3.21.0 maduro:3.22.0 centenario:3.23.0; do
    age=${item%:*}
    version=${item#*:}
    python3 -m treegen generate-blueprint "blueprints/roble_copa_ancha/$version.json" \
        --instance "presets/blueprints/tonos/$age.json" --output "$out/$age" --no-render
done
python3 scripts/review_oak_fullness.py "$out" --tones
PYTHONPATH=src:tests python3 -m unittest test_oak_tones test_oak_fullness test_oak_roots \
    test_oak_collars test_bark_study test_oak_central_blueprint test_oak_colonization \
    test_oak_young_volume test_consolidation test_oak_centenarian_paint test_blueprints
```
