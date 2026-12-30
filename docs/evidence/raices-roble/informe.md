# Raíces superficiales del roble

29 de diciembre de 2026. Mismos controles 3100/17/2718, pinturas B/B/C y
[uniones de referencia](../uniones-roble/informe.md). Revisión artística pendiente.

![Raíces por edad](raices.jpg)

[Comparación frontal](ground.jpg) ·

[Vista oblicua](above.jpg) · [Vista lateral](side.jpg) · [Conjunto](edades.jpg) ·
[Resultados y huellas de los archivos](edades.json)

| Edad | Referencia | Receta nueva | Raíces destacadas | Triángulos añadidos | Total |
|---|---|---|---:|---:|---:|
| Joven | 3.12.0 | 3.15.0 | 3 | 306 | 4962 |
| Maduro híbrido | 3.13.0 | 3.16.0 | 5 | 290 | 6159 |
| Centenario | 3.14.0 | 3.17.0 | 6 | 274 | 6568 |

## Construcción y límites

El generador sustituye los anillos inferiores de la base por una transición
a ocho sectores con cuatro niveles. La edad determina el número de crestas
dominantes y su alcance. La semilla de estructura determina su posición,
desviación y longitud. La textura del tronco continúa hasta las puntas.
El centenario reutiliza una zona más alta del tronco, de ahí su menor coste
neto en triángulos. Se mantienen las ramas, uniones y el follaje originales.

El presupuesto se calcula después de las uniones. Cuando no caben cinco
subdivisiones por sector se prueban tres. Si tampoco caben, se conserva
la base anterior y se registra `root_count=0`. En los tres controles se usaron
cinco. El suelo de referencia es plano. La malla no sigue pendientes ni
irregularidades del terreno.

## Revisión visual

En el primer ensayo las raíces terminaban en bordes cuadrados. En el segundo
se estrechaban demasiado y parecían picos. Se eligió el tercero por mantener
más grosor cerca del suelo y curvar el tramo final. El joven tiene una base
discreta, mientras que las crestas del centenario se distinguen incluso bajo
la sombra de las ramas. Algunas puntas aún se ven angulosas de cerca.

## Comprobaciones

50 pruebas dirigidas y 42 capturas de Godot (siete cámaras para cada una
de las seis versiones). En el lote de control el proceso de revisión se
interrumpió antes de componer las láminas. Godot completó la captura y se
reanudó el informe con `--report-only`, verificando cámaras y GLB. Se verificaron en Python la continuidad de los bordes,
el cierre del tronco, la repetibilidad de las raíces, la asignación de
triángulos y la conservación de ramas y follaje. Cada GLB mantiene dos
materiales. En cada base, 40 vértices de contorno y uno central están a altura
cero. Cada una de las 160 aristas incidentes tiene dos caras. No se detectó
madera bajo el plano. El receptor de sombra queda 1 mm por debajo del suelo
para evitar superposición con la tapa. Las vistas de detalle ajustan la escala
al radio del tronco. Cada pareja usa la misma luz y cámara.

## Reproducción

El lote local se conserva en `artifacts/produccion/raices-01/` del Toshiba.
Abrir `index.html` en esa carpeta para comparar las versiones con el deslizador.
Desde la raíz, con el lote anterior disponible y Godot con escritorio, elegir
una carpeta nueva y ejecutar

```sh
set -e
export PYTHONPATH=src
out=artifacts/produccion/otras-raices
mkdir "$out"
for item in joven:3.15.0 maduro:3.16.0 centenario:3.17.0; do
    age=${item%:*}
    version=${item#*:}
    python3 -m treegen generate-blueprint "blueprints/roble_copa_ancha/$version.json" \
        --instance "presets/blueprints/raices/$age.json" --output "$out/$age" --no-render
done
python3 scripts/review_oak_bark.py "$out" --roots --reference artifacts/produccion/uniones-01
PYTHONPATH=src:tests python3 -m unittest test_oak_roots test_oak_collars test_bark_study \
    test_oak_central_blueprint test_oak_colonization test_oak_young_volume \
    test_consolidation test_oak_centenarian_paint test_blueprints
```

Al usar otro proyecto de Godot, asignar [el script de importación](../../../godot/oak_bark_import.gd)
a cada GLB para activar el pigmento de la madera y reimportar.
