# Plenitud de las copas de roble

29 de diciembre de 2026. Controles con semillas 3100, 17 y 2718. Comparación
con las [recetas de raíces](../raices-roble/informe.md). Se mantiene la
pintura B/B/C y el atlas de hojas de cada edad. Aceptación artística pendiente.

![Frente de los tres robles](frente.jpg)

[Vista cenital](arriba.jpg) · [Perfil](lateral.jpg) · [Oblicua](oblicua.jpg) ·
[Sombras](sombra.jpg) · [Mediciones y huellas](plenitud.json)

## Fondo visible en el interior de la silueta de referencia

| Edad | Versiones | Frente | Perfil | Cenital | Oblicua | Triángulos |
|---|---|---|---|---|---|---:|
| Joven | 3.15.0 → 3.18.0 | 8,5 → 5,7 % | 15,4 → 11,1 % | 16,2 → 10,0 % | 8,6 → 4,4 % | 4962 |
| Maduro híbrido | 3.16.0 → 3.19.0 | 20,2 → 12,5 % | 16,3 → 10,5 % | 28,8 → 18,6 % | 14,4 → 7,2 % | 6159 |
| Centenario | 3.17.0 → 3.20.0 | 26,8 → 11,5 % | 22,1 → 10,6 % | 39,8 → 21,9 % | 20,7 → 6,6 % | 6568 |

La medida usa una región fija por pareja. En la captura anterior se delimitan
los píxeles comprendidos entre los extremos del árbol tanto en su fila como
en su columna. Dentro de esa región se mide la fracción de fondo en ambas
capturas. Un píxel se considera árbol si algún canal RGB difiere del fondo
de la esquina en más de 16 niveles sobre 255. La madera cuenta como árbol.
La vista de sombras se excluye porque incluye el suelo. Estas cifras corresponden
a tres ejemplares concretos. No miden volumen físico ni rendimiento.

## Método y revisión

Cada grupo conserva su anclaje, plantilla y tres láminas fijas. Se estima la
ocupación proyectando muestras opacas del atlas en cinco direcciones. Se
prueban ocho giros alrededor del anclaje con mayor escala en zonas dispersas.
Si la altura o el espacio protegido impiden el ajuste, se prueba un aumento
menor y por último se conserva el grupo anterior. Se preservan los paneles
adicionales del maduro. Se ajustaron 264 de 264 grupos del joven, 214 de 216
del maduro y 264 de 264 del centenario. Los incrementos medios de escala
fueron del 14 %, 36 % y 51 % respectivamente.

El centenario muestra más continuidad en la mitad superior. Siguen visibles
algunas ramas despejadas y huecos cenitales entre brazos, especialmente en
el maduro y el centenario. Las hojas se ven más grandes en estos dos árboles.
Se conservaron las formas de la base, el tronco y las uniones. La comparación
de los GLB verificó posiciones, UV y normales de la madera, dos materiales y
el mismo número de triángulos por material en cada pareja. Se revisaron 30
capturas de Godot y pasaron 53 pruebas dirigidas.

## Reproducción

El comparador local está en `artifacts/produccion/plenitud-01/index.html` del
Toshiba. Usar una carpeta nueva, con las referencias de raíces disponibles
y Godot en una sesión gráfica.

```sh
set -e
export PYTHONPATH=src
out=artifacts/produccion/otras-copas
mkdir "$out"
for item in joven:3.18.0 maduro:3.19.0 centenario:3.20.0; do
    age=${item%:*}
    version=${item#*:}
    python3 -m treegen generate-blueprint "blueprints/roble_copa_ancha/$version.json" \
        --instance "presets/blueprints/plenitud/$age.json" --output "$out/$age" --no-render
done
python3 scripts/review_oak_fullness.py "$out"
PYTHONPATH=src:tests python3 -m unittest test_oak_fullness test_oak_roots test_oak_collars \
    test_bark_study test_oak_central_blueprint test_oak_colonization test_oak_young_volume \
    test_consolidation test_oak_centenarian_paint test_blueprints
```
