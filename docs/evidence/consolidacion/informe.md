# Fiabilidad de los robles y revisión de pasto

29 de diciembre de 2026. [Alcance](../../../plans/consolidacion.md) y
[comparación por semilla](semillas.csv). Los candidatos conservan los atlas.
Las aprobaciones anteriores solo cubren sus recetas y ejemplares originales.

## Matriz

Referencia sobre `0db3f16` con G0 en el directorio de trabajo. Semilla de
estructura 0–29, copa 17, pintura 2718, perfiles fijos. La referencia mide
preparación Python. La comparación actual incluye preparación y GLB validado
en Blender. El segundo bloque 30–59 se reservó para control en Python,
sin exportar. Las celdas vacías en el CSV indican mediciones no realizadas.

| Perfil | Referencia 0–29 | Versión evaluada | Preparados y exportados 0–29 | Triángulos GLB | Preparados 30–59 |
|---|---|---|---:|---:|---:|
| Joven | 3.2.0 · 30/30 | 3.2.0 | 30/30 | 4348–5484 | 30/30 |
| Maduro | 3.0.0 · 23/30 | 3.6.0 | 30/30 | 5953–6798 | 30/30 |
| Centenario | 3.5.0 · 14/30 | 3.7.0 | 30/30 | 5998–6994 | 30/30 |

Los 90 GLB tuvieron dos materiales. En cada caso se cotejaron los triángulos
proyectados y la huella de resolución con la exportación, además del SHA-256
del archivo. En el control adicional se proyectaron 4455–5316, 5487–6795
y 5922–6948 triángulos respectivamente. No hubo vértices de follaje bajo
el suelo en las dos matrices.

Las recetas anteriores fallaban en 23 casos. En el centenario, 14 rechazos
correspondían a grupos bajo tierra y dos a la reserva de madera. En el
maduro, tres correspondían al presupuesto, tres a grupos periféricos y uno
al centro. Las nuevas versiones separan la reserva antes de ramificar, elevan
los brazos bajos y prueban posiciones y ángulos alternativos acotados.
La primera revisión de la distribución del maduro volvió a rechazar la
semilla 25. Se amplió la búsqueda de posición e inclinación sin relajar
altura, suelo ni presupuesto. El conjunto medido no garantiza todas las
semillas ni otras combinaciones de parámetros.

## Revisión en Godot

![Maduros 3100, 5, 11 y 22](maduro.jpg)

![Centenarios 3100, 0, 6 y 24](centenario.jpg)

Pasaron 31 comprobaciones por familia y los ocho GLB se repitieron
idénticos. La primera auditoría agrupada del centenario excedió 180 segundos.
Ahora se valida cada exportación en un proceso con límite individual de 180 s.
El mayor error de contacto medido en estos ocho controles fue inferior a
0,001 mm.

Se compararon vistas de la copa, madera y distancia de los ocho controles.
Son 23 capturas por caso con Godot 4.7.2, OpenGL y RTX 5060. En la primera
pasada el plano lejano de la cámara recortaba los centenarios. Se corrigió
el visor y se añadió detección de capturas vacías. En las tomas finales se
distinguen los ocho árboles a las tres distancias. Desde arriba aún aparecen
radios y huecos entre brazos, sobre todo en los centenarios. El maduro 5
muestra un lateral más abierto que el 11. Falta valorar estas siluetas con el
usuario. Sin nuevas mediciones de FPS.

![Matas de pasto en Godot](matas.jpg)

![Contexto bajo un roble](pasto.jpg)

La opción `--spread` varía la apertura de las láminas y distribuye 96 matas
con 32 cm de separación mínima entre centros. Se conservan las cuatro pinturas
de [G0](../pasto-pintado/g0/informe.md), 12 triángulos y un material por mata.
Cuatro GLB idénticos al repetir, 20 comprobaciones y 28 capturas. Se corrigió
la escena empaquetada y se verificó la carga con y sin interfaz sin avisos.
Todavía se distinguen los planos desde arriba y se repiten las hojas anchas.
Pendiente de valoración artística.

## Lotes y catálogo

Los planes F4 detectan cambios en fuentes, esquemas y preset de crecimiento.
La geometría del roble se comprueba en Python antes de Blender para los contratos
1.7–1.9. La [guía F4](../../uso-lenguaje-natural.md) distingue los alcances.
En 2.2.0 la primera reanudación reveló que faltaba la referencia RF3 intermedia.
Tras corregir la copia se recuperaron los seis casos auditados en otra carpeta
con validación antes y después. Se conserva la parada ante el primer error de
exportación normal. El diagnóstico explícito permite revisar todos los casos.

El cierre B5 valida las 25 recetas en una copia con las fuentes y los atlas,
sin resultados previos. Se ejecutan las pruebas unitarias por separado con
tiempo acotado por archivo. Pasaron 397 pruebas en 84 archivos. No se invocó otro modelo.

## Reproducción

Comprobar el [montaje](../../almacenamiento.md) y usar un destino nuevo.
Ejecutar desde la raíz con Blender y escritorio Godot disponibles.
La vista de pasto usa el maduro aprobado 3100 de la entrega local
`artifacts/roble-central/familia-01/trees/maduro-3100/tree.glb`. Si falta,
regenerarlo con la receta 3.0.0 y su preset de [inicio rápido](../../../README.md)
en ese destino, conservando el hash aprobado.

```sh
set -e
export PYTHONPATH=src
out=artifacts/produccion/otra-consolidacion
mkdir "$out"
for perfil in joven maduro centenario; do
    python3 scripts/check_oak_seeds.py --profile "$perfil" > "$out/$perfil.jsonl"
    python3 scripts/check_oak_seeds.py --profile "$perfil" --start 30 > "$out/control-$perfil.jsonl"
    python3 scripts/check_oak_seeds.py --profile "$perfil" --export "$out/export-$perfil" > "$out/export-$perfil.jsonl"
done
for perfil in maduro centenario; do
    version=3.6.0
    if test "$perfil" = centenario; then version=3.7.0; fi
    d="$out/$perfil"
    python3 -m treegen plan-blueprints "blueprints/roble_copa_ancha/$version.json" --request "configs/language/consolidacion-$perfil.json" --output "$d/plan"
    for lote in trees repeat; do
        python3 -m treegen generate-blueprint-plan "$d/plan" --output "$d/$lote"
    done
    python3 scripts/verify_oak_central_family.py --output "$d" --stage audit
    python3 scripts/verify_oak_central_family.py --output "$d" --stage review
done
python3 scripts/prepare_grass_sample.py --output "$out/pasto" --stage generate --spread
python3 scripts/prepare_grass_sample.py --output "$out/pasto" --stage review
python3 scripts/run_tests_bounded.py --output "$out/tests"
python3 scripts/verify_blueprint_closure.py --output "$out/cierre"
```

Galerías locales relativas a `artifacts/produccion/` en el Toshiba, en
`consolidacion-02/maduro/index.html`, `consolidacion-02/centenario/index.html`
y `consolidacion-01/pasto/index.html`. Los informes registran las rutas de
ejecución originales, incluidas carpetas temporales en RAM.
