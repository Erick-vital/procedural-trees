# Prueba de pintura sobre madera de roble

29 de diciembre de 2026. El usuario eligió B para joven y maduro, C para centenario.
Solo tronco y dos brazos inferiores del híbrido 3.8.0, semillas 3100, 17 y
2718. La forma truncada del tronco corresponde al recorte de la muestra.

![Referencia, veta suave, surcos y liquen](comparacion.jpg)

Se conservan a la izquierda las UV y la pintura de referencia. Las tres
alternativas comparten entre sí las UV y el pigmento por vértice. El cambio
respecto a la referencia incluye los tres factores. Cada toma usa la misma
cámara y luz para las cuatro columnas. [Base, lateral y reverso](detalle.jpg).
[Conjunto y sombras](conjunto.jpg).

- [A, veta suave](../../../assets/corteza-roble/v0.1.0/a.png). Trazos claros y poco contraste.
- [B, surcos](../../../assets/corteza-roble/v0.1.0/b.png). Marrones cálidos, grietas alargadas y nudos.
- [C, liquen](../../../assets/corteza-roble/v0.1.0/c.png). Placas quebradas, sombras frías y pequeños acentos verdosos.

Son pinturas de estilo manual generadas con ImageGen, conservadas como PNG
RGB de 1254 × 1254 sin retoques. [Instrucciones de generación](../../../assets/corteza-roble/v0.1.0/prompts.json)
y [huellas de las fuentes](../../../assets/corteza-roble/v0.1.0/manifest.json).
La reproducción usa los archivos congelados.

## Aplicación y validación

En los dos primeros ensayos, reflejar la pintura a ambos lados producía
vetas simétricas incluso después de desplazar el dibujo. En el tercero,
el tronco y los brazos con radio máximo de al menos 18 cm y cinco o más
lados reciben una vuelta completa de la pintura. La veta sigue la longitud
del eje y ajusta su escala al perímetro. Las ramas finas conservan una
franja reflejada que se estrecha hacia la punta. El pigmento por vértice
varía por semilla y oscurece la base. En las bifurcaciones se intersectan
tubos independientes y las vetas pueden cambiar de dirección de golpe.

En Godot, A se ve muy clara al sol. B mantiene surcos legibles en sombra y
C destaca por el contraste de sus pinceladas junto a las hojas, aunque el
liquen apenas se aprecia. Se descartó A para esta integración. Esta comparación usa una sola geometría.

Las 12 pruebas dirigidas de corteza, perfil central y colonización pasaron.
La [verificación](verification.json) registra 28 comprobaciones correctas,
cuatro GLB idénticos a sus respectivas repeticiones y 32 capturas de Godot
en ocho vistas. Cada muestra usa dos materiales y 1630 triángulos
(1276 de madera y 354 de follaje). Blender avisó sobre la futura retirada
de `Material.use_nodes` y el uso del primer muestreador al compartir textura.
Se verificaron las huellas de las texturas exportadas.

Galería local en el Toshiba en `artifacts/produccion/corteza-01/index.html`.

## Reproducir

Con el Toshiba conectado, Python, Blender y Godot con escritorio disponible,
usar una carpeta nueva desde la raíz.

```sh
out=artifacts/produccion/otra-corteza
PYTHONPATH=src python3 -m unittest discover -s tests -p test_bark_study.py
python3 scripts/review_bark.py --stage generate --output "$out"
python3 scripts/review_bark.py --stage review --output "$out"
cp scripts/bark_gallery.html "$out/index.html"
```

## Integración por edad

![Árboles y bases de tronco](edades.jpg)

[Horquillas y sombras](ramas.jpg) · [Métricas y huellas](edades.json)

| Edad | Base | Nueva receta | Corteza | Madera | Follaje | Total |
|---|---|---|---|---:|---:|---:|
| Joven | 3.2.0 | 3.9.0 | B | 2952 | 1584 | 4536 |
| Maduro | 3.8.0 híbrido | 3.10.0 | B | 4189 | 1536 | 5725 |
| Centenario | 3.7.0 | 3.11.0 | C | 4518 | 1584 | 6102 |

Semillas 3100, 17 y 2718. Dos materiales por árbol. Se compararon estructura,
vértices, caras, suavizado, grupos y follaje frente a cada base en Python.
Las 12 capturas de Godot usan encuadres ajustados a cada ejemplar. Las
alturas aparentes entre columnas no están a escala. B deja leer la veta
en el tronco del joven y bajo la copa del maduro. En C se distinguen placas
más oscuras y el cambio de dirección en las uniones es más visible. Queda
pendiente la aceptación del aspecto de los árboles completos.

Godot 4.7.2 importó los colores de vértice del GLB, pero inicialmente dejó
desactivado su uso en la madera. Para reproducir el acabado al llevar los
GLB a otro proyecto, copiar [oak_bark_import.gd](../../../godot/oak_bark_import.gd),
asignarlo como script de importación a cada GLB y reimportar. El proyecto
de revisión ya lo incluye. El adaptador activa el color lineal solo en
Painted_Bark con colores de vértice. La verificación en Godot comprueba el
canal y su activación. La comparación inicial de ramas no verificaba esa opción.

Modelos y proyecto revisados en `artifacts/produccion/corteza-02/` del Toshiba.
Para repetir en una carpeta nueva con escritorio disponible, desde la raíz:

```sh
set -e
out=artifacts/produccion/otras-edades
mkdir "$out"
export PYTHONPATH=src
for item in joven:3.9.0 maduro:3.10.0 centenario:3.11.0; do
    age=${item%:*}
    version=${item#*:}
    python3 -m treegen generate-blueprint "blueprints/roble_copa_ancha/$version.json" \
        --instance "presets/blueprints/corteza/$age.json" --output "$out/$age" --no-render
done
python3 scripts/review_oak_bark.py "$out"
```
