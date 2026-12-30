# Uso del sistema de blueprints

Comandos desde la raíz del repositorio, con el entorno de [README](../README.md).
Cada salida de generación debe ser una carpeta nueva, incluso después de un
fallo. La CLI termina con código 1 ante errores y conserva manifiesto/log.

Para pedir variaciones o lotes mediante el chat de Codex, seguir el
[flujo F4](uso-lenguaje-natural.md): planes validados con perfiles, parámetros y
semillas explícitas, sin proveedores externos ni otra instancia de Codex.

## Seleccionar una receta y un ejemplar

```sh
PYTHONPATH=src python3 -m treegen blueprints
```

La respuesta lista `id`, `version`, nombre, perfil predeterminado, ruta y hash
canónico de cada receta registrada en `blueprints/<id>/<versión>.json`.
Hay cinco tipos y 47 versiones registradas. No hay selección “latest”.
El perfil predeterminado no elige el tipo: se aplica dentro de una receta
seleccionada explícitamente.

La versión de roble de copa libre aprobada es **`roble_copa_ancha@3.0.0`**,
contrato1.7: O5 con tres ejes ascendentes y follaje central alto OF11. Piloto
maduro3100: **5745 tris,216 grupos,778 láminas,dos materiales**. El perfil es fijo
a12 m de madera nominal; las láminas alcanzan13.374 m. La aprobación artística
abarca 3100–3104 con distribución 17 y pintura 2718.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.0.0.json --instance presets/blueprints/roble-central/maduro-3100.json --output artifacts/produccion/blueprints/roble-central --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/roble-central
```

Se genera desde fuentes y recursos congelados sin necesitar los estudios OF11.
El ejecutor prepara geometría derivada con Python/Pillow y Blender exporta;
`prepared-canopy.json` queda registrado por hash y se validan contactos, alfa y
protección inferior en el GLB. Otra semilla puede rechazarse por colocación o
presupuesto; no se amplían edades/controles ni se alteran recetas anteriores.
[Aprobación](evidence/oak-foliage/of11/user-acceptance.json),
[validación de la receta](evidence/oak-foliage/of11/blueprint-release.json).

El roble pintado aprobado usa `roble_copa_ancha@2.2.0`, contrato 1.4 y componente
`oak-painted-crossed@0.2.0`: tres láminas por grupo, atlas y ocho plantillas fijos,
soportes solo en secundarias y anillos de secundarias simplificados a 20 mm.
Tronco, primarias, soportes y follaje se conservan. Piloto: **6812 tris**.
La receta 2.1.0 conserva la madera anterior (piloto de 7836 tris). No reemplaza los alias históricos. La receta 2.0.0
conserva el ensayo técnico anterior de una hoja/un triángulo y atlas procedural;
no corresponde a la pintura aprobada. [Validación de 2.2.0](evidence/roble-pintado/integracion-madera-01/informe.md).

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/2.2.0.json --instance presets/blueprints/roble-madera/pilot.json --output artifacts/produccion/blueprints/roble-cruzado-a --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/roble-cruzado-a
```

Ejemplares de control en la misma carpeta: `joven-07.json`, `adulto-00.json` y
`viejo-00.json`. Cada salida incluye GLB autocontenido, `.blend` editable,
resolución/entradas, semillas, asignaciones, hashes de recursos y auditoría de
exportación. Atlas congelado en `assets/roble-pintado/v0.3.0/`; se genera desde
fuentes sin necesitar galerías o estudios anteriores. La altura nominal de esta
representación se verifica sobre madera; los bounds completos incluyen márgenes
transparentes de las tarjetas. Los perfiles mantienen estado experimental para
no atribuir garantía visual a todos sus rangos/semillas.

| Objetivo | Receta | Ejemplar existente |
| --- | --- | --- |
| Maduro espacial o híbrido, [controles](evidence/colonizacion/informe.md) | `blueprints/roble_copa_ancha/3.8.0.json` | `presets/blueprints/consolidacion/hibrido.json` o `espacial.json` |
| Maduro con reserva central, candidato | `blueprints/roble_copa_ancha/3.6.0.json` | `presets/blueprints/consolidacion/maduro.json` |
| Centenario con protección del suelo, candidato | `blueprints/roble_copa_ancha/3.7.0.json` | `presets/blueprints/consolidacion/centenario.json` |
| Roble de copa libre OF11 aprobado | `blueprints/roble_copa_ancha/3.0.0.json` | `presets/blueprints/roble-central/maduro-3100.json` |
| Sauce colgante revisado aprobado | `blueprints/sauce_colgante/1.1.0.json` | `presets/blueprints/sauce-revision/pilot.json` |
| Roble joven O5 anterior, cambios artísticos solicitados | `blueprints/roble_copa_ancha/3.1.0.json` | `presets/blueprints/roble-joven/joven-3100.json` |
| Roble joven O5 con más follaje, lote J3 aprobado | `blueprints/roble_copa_ancha/3.2.0.json` | `presets/blueprints/roble-joven-volumen/joven-3100.json` |
| Roble centenario O5 anterior, cambios solicitados | `blueprints/roble_copa_ancha/3.3.0.json` | `presets/blueprints/roble-centenario/centenario-3100.json` |
| Roble centenario con centro y fatiga, arte pendiente | `blueprints/roble_copa_ancha/3.4.0.json` | `presets/blueprints/roble-centenario-fatiga/centenario-3100.json` |
| Roble centenario C4 con pintura aprobada, fatiga con cambios solicitados | `blueprints/roble_copa_ancha/3.4.1.json` | `presets/blueprints/roble-centenario-pintura/centenario-3100.json` |
| Roble centenario con fatiga moderada, aprobado | `blueprints/roble_copa_ancha/3.5.0.json` | `presets/blueprints/roble-centenario-equilibrado/centenario-3100.json` |
| Abedul pintado adulto completo, aprobado | `blueprints/abedul_pintado/1.0.0.json` | `presets/blueprints/abedul-pintado/pilot.json` |
| Reproducir viejo-09 aprobado | `blueprints/roble_copa_ancha/1.0.0.json` | `presets/blueprints/roble-copa-ancha-viejo-09.json` |
| Roble aprobado con madera selectiva | `blueprints/roble_copa_ancha/2.2.0.json` | `presets/blueprints/roble-madera/pilot.json` |
| Roble pintado con tres láminas por grupo | `blueprints/roble_copa_ancha/2.1.0.json` | `presets/blueprints/roble-cruzado/pilot.json` |
| Joven revisado | `blueprints/roble_copa_ancha/1.2.0.json` | `presets/blueprints/b3-v2/joven-00.json` |
| Adulto revisado | `blueprints/roble_copa_ancha/1.2.0.json` | `presets/blueprints/b3-v2/adulto-00.json` |
| Segundo tipo columnar | `blueprints/arbol_copa_columnar/1.0.0.json` | `presets/blueprints/columnar/pilot.json` |
| Pino cónico experimental | `blueprints/pino_conico/1.0.0.json` | `presets/blueprints/pino/pilot.json` |
| Pino con estructura revisada | `blueprints/pino_conico/1.1.0.json` | `presets/blueprints/pino-v2/pilot.json` |
| Pino aprobado con láminas reducidas | `blueprints/pino_conico/2.3.0.json` | `presets/blueprints/pino-pintado-laminas/pilot.json` |
| Pino pintado con madera optimizada | `blueprints/pino_conico/2.2.0.json` | `presets/blueprints/pino-pintado-madera/pilot.json` |
| Pino pintado con volumen reforzado | `blueprints/pino_conico/2.1.0.json` | `presets/blueprints/pino-pintado-volumen/pilot.json` |
| Pino pintado con cruzadas | `blueprints/pino_conico/2.0.0.json` | `presets/blueprints/pino-pintado/pilot.json` |

`roble_copa_ancha` 1.1.0 y `presets/blueprints/b3/` conservan el ensayo inicial
con fallos documentados; para los controles corregidos usar 1.2.0. El nombre de
carpeta `b3-v2` de los ejemplares revisados no es una versión de receta: su JSON
solicita explícitamente 1.2.0. `configs/verification/b3-v3.json` es la matriz
final correspondiente. El cierre no renombra esas entradas históricas.

## Generar y validar

Sauce revisado **1.1.0**: adulto nominal de 10 m sobre madera, contrato 1.6,
componentes 0.2.0, **6694 tris/dos materiales**, 587 grupos. Tronco corto
bifurcado, brazos de forma desigual, masas superiores y cortinas largas.
Pintura 0.1.0 conservada; rama nueva seleccionada por delegación del usuario.
Árbol revisado aprobado por el usuario; [aceptación](evidence/sauce-pintado/revision-01/user-acceptance.json). Receta 1.0.0 conservada pero
rechazada artísticamente; no usar su aprobación técnica como aceptación visual.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/sauce_colgante/1.1.0.json --instance presets/blueprints/sauce-revision/pilot.json --output artifacts/sauce-pintado/mi-sauce-revisado --no-render
python3 scripts/verify_willow.py --matrix configs/verification/willow-v2.json --compare-previous --output artifacts/sauce-pintado/otra-revision --stage all
```

Visor: `artifacts/sauce-pintado/revision-03/godot/`; `N` cambia semilla, `1/2`
árbol/madera, arrastrar/rueda cámara. Comparación de versiones a cámara/luz iguales
y [resultado de revisión](evidence/sauce-pintado/revision-01/informe.md).
F4 está adaptada y verificada para el chat de Codex; [guía](uso-lenguaje-natural.md).

Referencia anterior **1.0.0**, rechazada artísticamente: adulto de 10 m, contrato 1.6, recursos 0.1.0 y rama aprobados;
**6478 tris y dos materiales** en cuatro semillas. Tres planos fijos por grupo,
423 grupos y estructura arqueada propia. Parámetros cerrados; aceptación artística
del árbol completo rechazada. La altura nominal se mide sobre madera; los bounds
de tarjetas incluyen transparencia. No se garantizan otras edades o rangos.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/sauce_colgante/1.0.0.json --instance presets/blueprints/sauce-pintado/pilot.json --output artifacts/sauce-pintado/mi-sauce --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/sauce-pintado/mi-sauce
python3 scripts/verify_willow.py --output artifacts/sauce-pintado/otra-matriz --stage all
```

Piloto/tres controles, repetición y regresiones de roble/pino/abedul/columnar;
120 capturas reales y visor en `artifacts/sauce-pintado/arbol-05/godot/`.
`N`: siguiente semilla, `1`: árbol, `2`: madera; arrastrar/rueda: cámara;
`B`: fondo, `L`: luz, espacio: giro automático.
[Resultados y reproducción](evidence/sauce-pintado/arbol-01/informe.md).
Esta referencia histórica no inicia fases adicionales; F4 vigente usa el chat de Codex.

Abedul pintado: perfil inicial adulto de 10 m, cuatro semillas verificadas,
**6254–6278 tris/2 materiales**, tres planos inclinados por grupo. Usa contrato
1.5, recursos pintados 0.1.0 aprobados y cota previa de 6446 tris. El árbol
completo está aprobado: [aceptación](evidence/abedul-pintado/arbol-01/user-acceptance.json). Parámetros cerrados;
pueden cambiarse las semillas explícitas sin prometer aceptación de otros casos.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/abedul_pintado/1.0.0.json --instance presets/blueprints/abedul-pintado/pilot.json --output artifacts/abedul-pintado/mi-abedul --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/abedul-pintado/mi-abedul
python3 scripts/verify_birch.py --output artifacts/abedul-pintado/otra-matriz --stage all
```

La matriz genera piloto/tres controles, repetición y regresiones exactas de
roble/pino/columnar; después crea 80 capturas y un visor Godot. Requiere escritorio
real para esa revisión. Proyecto seleccionado: `artifacts/abedul-pintado/arbol-02/godot/`.
Arrastrar/rueda para cámara, `N` para cambiar semilla, `1` árbol, `2` madera,
`B` fondo y `L` luz. [Resultado, archivos y reproducción](evidence/abedul-pintado/arbol-01/informe.md).

Referencia aprobada:

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/1.0.0.json --instance presets/blueprints/roble-copa-ancha-viejo-09.json --output artifacts/produccion/blueprints/roble-a --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/roble-a
```

Joven revisado y segundo tipo:

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/1.2.0.json --instance presets/blueprints/b3-v2/joven-00.json --output artifacts/produccion/blueprints/joven-a --no-render
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/arbol_copa_columnar/1.0.0.json --instance presets/blueprints/columnar/pilot.json --output artifacts/produccion/blueprints/columna-a --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/columna-a
```

Omitir `--no-render` añade vistas Blender. `--timeout` puede reducir el tiempo;
para blueprints nunca supera el límite de la receta (actualmente 120 s), aunque
se solicite un valor mayor. No hay reintentos ni sobrescritura automática.
La validación se ejecuta también al generar y comprueba el GLB y su concordancia
con el manifiesto. No equivale a una aceptación artística.

Resultados: `tree.glb`, `tree.blend`, entrada y resolución congeladas en
`input.json`/`manifest.json`, cámaras, datos base de inspección y log. El GLB usa
metros, Y arriba en Godot; Blender usa Z arriba. La conversión exportada es
`(x,y,z) → (x,z,−y)`. Las guías invisibles no forman parte del GLB.

## Perfil, semillas y cambios permitidos

Un ejemplar es un JSON independiente. Ejemplo columnar, con campos reales:

```json
{
  "schema_version": "1.0",
  "blueprint_id": "arbol_copa_columnar",
  "blueprint_version": "1.0.0",
  "profile": "columna",
  "seeds": {"base": 4100, "canopy": 73},
  "overrides": {"canopy": {"leaf_length_m": 0.35}}
}
```

Guardar una copia en una ruta nueva y pasarla con `--instance`; no es necesario
modificar el catálogo. La precedencia es receta → perfil → cambios del ejemplar.
Solo se aceptan campos de `editable_ranges`, sus intervalos y las restricciones
conjuntas de componentes/presupuesto. Una combinación permitida por intervalos
puede fallar al intentar construir su geometría.

`seeds.base` deriva streams de estructura y moldes Q3; `seeds.canopy` dirige
la distribución y variación del follaje RF3. Ambas quedan registradas, junto
con las semillas efectivas. Cambiar exclusivamente la semilla de copa conserva
la madera base. Cambiar tamaño de hoja con planificación fija conserva soportes,
raíces y ejes en los controles verificados. No confundir `base.foliage_scale_m`
(tamaño de moldes) con `canopy.leaf_length_m` (hoja visible).

Viejo-09 y los perfiles joven/adulto/viejo B3 revisados están aprobados por el
usuario desde el 2026-10-23. [Decisión posterior a B5](evidence/blueprints/b3-revision/user-acceptance.json).
Se conserva la receta 1.2.0 exacta y su metadato histórico `experimental`; la
aprobación queda documentada aparte y abarca los casos revisados. `columna`
continúa experimental. Cambios o nuevas semillas no heredan aprobación
artística. [Contrato completo](contrato-blueprints.md).

## Repetir y comparar

Con las mismas recetas/ejemplares del catálogo, generar en otra carpeta:

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/1.0.0.json --instance presets/blueprints/roble-copa-ancha-viejo-09.json --output artifacts/produccion/blueprints/roble-b --no-render
PYTHONPATH=src python3 -m treegen compare artifacts/produccion/blueprints/roble-a artifacts/produccion/blueprints/roble-b --output artifacts/produccion/blueprints/comparacion-roble
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/arbol_copa_columnar/1.0.0.json --instance presets/blueprints/columnar/pilot.json --output artifacts/produccion/blueprints/columna-b --no-render
PYTHONPATH=src python3 -m treegen compare artifacts/produccion/blueprints/columna-a artifacts/produccion/blueprints/columna-b --output artifacts/produccion/blueprints/comparacion-columna
```

`compare` produce `comparison.json` y `index.html`: distingue igualdad de
especificación, entorno, fuentes, cámaras y geometría. **No falla por encontrar
una diferencia**: hay que revisar `same_spec`, `same_environment`, `same_sources`,
`same_cameras` y `same_geometry`. Con `--no-render`, el HTML indica vistas no
generadas; siguen disponibles los diagnósticos geométricos.

Para repetir las entradas exactas guardadas aunque cambie el catálogo, extraer
receta y petición del manifiesto a una carpeta separada:

```sh
python3 - <<'PYREPEAT'
import json
from pathlib import Path
manifest = json.loads(Path('artifacts/produccion/blueprints/roble-a/manifest.json').read_text())
resolved = manifest['resolved_blueprint']
destination = Path('artifacts/produccion/blueprints/entradas-congeladas')
destination.mkdir(parents=True, exist_ok=False)
for filename, key in [('recipe.json', 'blueprint_definition'), ('instance.json', 'instance_request')]:
    (destination / filename).write_text(json.dumps(resolved[key], indent=2) + '\n')
PYREPEAT
PYTHONPATH=src python3 -m treegen generate-blueprint artifacts/produccion/blueprints/entradas-congeladas/recipe.json --instance artifacts/produccion/blueprints/entradas-congeladas/instance.json --output artifacts/produccion/blueprints/roble-congelado --no-render
PYTHONPATH=src python3 -m treegen compare artifacts/produccion/blueprints/roble-a artifacts/produccion/blueprints/roble-congelado --output artifacts/produccion/blueprints/comparacion-congelada
```

Esto congela **datos de entrada**, no instala código ni herramientas antiguos.
Para reproducibilidad completa también deben coincidir fuentes y entorno
registrados. No se ejecuta código contenido en recetas ni se carga un plugin
arbitrario desde el JSON.

## Predeterminados e historial

La ruta de uso actual es `generate-blueprint` con receta y ejemplar explícitos.
El inicio rápido conserva 1.0.0 y viejo-09 como referencia aprobada; no hay
promoción automática a 1.2.0 ni al segundo tipo.

Los comandos `generate`, `batch` y la API histórica reciben **TreeSpec**,
un contrato diferente, y mantienen disponibles sus versiones:

| Ruta | Significado tras B5 |
| --- | --- |
| `presets/joven.json`, `adulto.json`, `viejo.json` | Alias TreeSpec de Q3 0.4.0 aprobada, idénticos a `v0.4.0/` |
| `presets/v0.4.0/` y `presets/q3-cases.json` | Familia poligonal Q3 explícita |
| `presets/v0.4.1/` y `presets/q3b-cases.json` | Q3b rechazada, acceso histórico explícito |
| `presets/v0.1.0/` … `v0.3.0/` | Fases anteriores, sin reinterpretación |
| `presets/f2-cases.json` | Lote F2 histórico 0.1.0; valor por defecto conservado de `batch` |

Ejemplo individual del contrato antiguo, ahora sin selección accidental de Q3b:

```sh
PYTHONPATH=src python3 -m treegen generate presets/adulto.json --output artifacts/q3/adulto-alias --no-render
PYTHONPATH=src python3 -m treegen generate presets/v0.4.0/adulto.json --output artifacts/q3/adulto-explicito --no-render
PYTHONPATH=src python3 -m treegen compare artifacts/q3/adulto-alias artifacts/q3/adulto-explicito --output artifacts/q3/comparacion-alias
```

Para reconstruir deliberadamente Q3b, pasar `presets/v0.4.1/adulto.json`.
Esto no la convierte en una opción recomendada. Los tres archivos Q3b que
ocupaban las rutas sin versión se archivaron byte por byte antes del cambio.
No se modificaron algoritmos, parámetros, semillas ni recetas de blueprint.

La API local sigue aceptando `POST /jobs` con `{spec, render}` de TreeSpec;
no incorpora entrada blueprint. `GET /jobs/<id>` consulta estado y
`GET /jobs/<id>/manifest.json` devuelve metadatos. Un servidor por carpeta,
solo loopback, sin reanudación/reintentos. [Comandos de API e historia](operacion-historica.md).
No se anuncia un endpoint que no existe.

`batch` conserva su compatibilidad F2 y requiere treinta TreeSpec; no es una
interfaz de lote RF3/blueprints. Consultar [operación histórica](operacion-historica.md)
para sus verificadores. Ninguna orden de B5 lanza ese lote.

## Evaluar o añadir una receta

B3 y B4 incluyen verificadores con capturas Godot reales:

```sh
python3 scripts/verify_blueprint_controls.py --matrix configs/verification/b3-v3.json --output artifacts/produccion/blueprints/otra-matriz-b3 --visual
python3 scripts/verify_second_blueprint.py --output artifacts/produccion/blueprints/otra-matriz-b4 --visual
```

Esas matrices comparan con referencias/evidencia histórica; la generación
individual no las necesita. El verificador de cierre comprueba dos tipos y
la selección de Q3 desde una copia sin `docs/`/`artifacts/` previos:

```sh
python3 scripts/verify_blueprint_closure.py --output artifacts/produccion/blueprints/otro-cierre
```

Añadir un perfil de desarrollo mediante `profiles` y sus `overrides`, declarando
los parámetros editables en `editable_ranges` y fijando controles por semilla.
Si cambian los resultados de una receta publicada, crear otra versión; conservar
la referencia anterior. Para otra representación del follaje, registrar una
estrategia versionada en código y su compatibilidad en los contratos; verificar
presupuesto previo al mallado, contactos, exportación y regresión del roble.
Cambiar solo el identificador en JSON no implementa una representación.

Añadir un tipo mediante `blueprints/<id>/<versión>.json` y ejemplares separados,
reutilizando solo componentes registrados. Definir objetivo y controles antes
de generar; no inventar un identificador de componente para activar código
arbitrario. Si la arquitectura requiere otra estrategia, implementarla y
versionarla explícitamente, con límites y regresión de los tipos anteriores.
[Ejemplo de reutilización B4](evidence/blueprints/b4/informe.md).

## Pino experimental

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/pino_conico/1.0.0.json --instance presets/blueprints/pino/pilot.json --output artifacts/produccion/blueprints/pino-a --no-render
PYTHONPATH=src python3 -m treegen validate artifacts/produccion/blueprints/pino-a
python3 scripts/verify_pine.py --output artifacts/produccion/blueprints/pino-matriz --visual
```

La receta y sus ejemplares usan contrato **1.1**, perfil `conico`, componentes
propios de estructura por pisos, distribución distal y acículas radiales.
No acepta parámetros de roble, ni se pueden mezclar sus componentes.
Sus controles están en `presets/blueprints/pino/`; la matriz fija cuatro semillas
con parámetros comunes y comprueba repetición, controles de follaje, contactos
en GLB reimportados, regresión del roble/columnar y vistas reales Godot.

`base` incluye altura/radio, inicio de copa, pisos, ramas por piso, anchura,
ascenso, irregularidad y longitud relativa de ramillas. `canopy` controla
cantidad par de acículas por soporte y sus dimensiones. Semilla de copa y
tamaño de acícula conservan madera; cambiar estructura o longitud de ramilla
puede cambiarla. La repetición desde manifiesto usa el mismo procedimiento
de extracción de `blueprint_definition` e `instance_request` descrito arriba.
El `base_spec` de pino es un dato interno del blueprint, **no un TreeSpec**
para `generate`, `batch` o API histórica.

[Resultado y límites](evidence/blueprints/pino/informe.md): 12 m, 11924 triángulos,
dos materiales, cuatro semillas verificadas y aceptación artística pendiente.
No se garantizan todas las combinaciones de rangos ni otras edades.

La revisión estructural **1.1.0** conserva el follaje y los parámetros, con
estructura `pine-whorls@0.2.0`: salidas desfasadas, inclinaciones variadas y
ramillas menos simétricas. [Comparación y resultados](evidence/blueprints/pino-revision/informe.md).

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/pino_conico/1.1.0.json --instance presets/blueprints/pino-v2/pilot.json --output artifacts/produccion/blueprints/pino-revisado --no-render
python3 scripts/verify_pine.py --matrix configs/verification/pine-v2.json --output artifacts/produccion/blueprints/comparacion-pino --visual
```

En la galería comparativa, `pilot` y `control-01/02/03` son la revisión 1.1.0;
`before-` indica 1.0.0 y `-wood` muestra madera sin follaje. Los números de
control identifican semillas. Ambas recetas siguen experimentales.

## Lote RF5 de treinta robles

Matriz explícita `configs/verification/rf5-v1.json`: los treinta casos Q3, diez
por edad, receta 1.2.0 y copa 17 común. Usa el ejecutor de blueprints, no `batch`.

```sh
python3 scripts/verify_rf5.py --output artifacts/produccion/otro-rf5 --visual
python3 scripts/rf5_evidence.py --study artifacts/produccion/otro-rf5 --output artifacts/produccion/otra-evidencia-rf5
```

[RF5 ejecutada y verificada](evidence/rediseno-follaje/rf5/informe.md): treinta
GLB correctos, sin ajustes por semilla, regresión contra Q3 y galería Godot.
El informe incluye reconstrucción de referencias si falta `artifacts/` y
distingue las vistas de escala física común de las relativas a la altura.
El usuario aprobó el lote completo el 2026-10-23: [aceptación RF5](evidence/rediseno-follaje/rf5/user-acceptance.json).
Se conserva como alternativa explícita; los predeterminados TreeSpec permanecen.

## Cierre y pendientes separados

B5 cierra la infraestructura mínima y su documentación, no la aceptación de
todos los assets. Se conserva el límite de 12500 triángulos/3 materiales para
blueprints y el valor histórico 10000 para TreeSpec. Las conexiones tienen
cota de 2048 intentos y el muestreo 8192 candidatos. Sin viento, LOD, bosque,
mediciones FPS ni generalización garantizada a todo el rango de parámetros.

B5 no ejecutó el lote RF5. Después del cierre, el usuario aprobó B3 revisada y
autorizó su ejecución el 2026-10-23. El lote ya está ejecutado/verificado y
aprobado artísticamente; la aceptación posterior se registra aparte. [Cierre histórico B5](evidence/blueprints/b5/informe.md).

## Pino pintado PP4

La alternativa `pino_conico` **2.0.0** usa el contrato 1.2, el atlas/corteza
versionados y la estructura 0.2.0. Piloto y tres controles conocidos de 12 m,
sin overrides ni ajustes por semilla; aceptación artística pendiente.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/pino_conico/2.0.0.json --instance presets/blueprints/pino-pintado/pilot.json --output artifacts/pino-pintado/mi-piloto --no-render
python3 scripts/verify_painted_pine.py --output artifacts/pino-pintado/mi-pp4 --visual
```

La primera orden produce `tree.glb` autocontenido, `.blend` con pintura
empaquetada, manifiesto, recursos resueltos y `placements.json`. La segunda
genera cuatro pinos, cuatro referencias 1.1.0, repetición y cambio de semilla
de pintura; comprueba también regresiones roble B0 y columnar B4. No necesita
resultados anteriores en `artifacts/`. `BLENDER_BIN` y `GODOT_BIN` permiten
seleccionar ejecutables; se mantienen límites 120/180 s. Las capturas requieren
escritorio real. Sin `--visual` solo hay comprobación técnica.

La galería muestra `before-` (1.1.0), `new-` (2.0.0) y `wood-` (madera retenida).
Nueve cámaras comunes por asset, incluyendo escalas 24/48/120 m.
En su proyecto Godot se incluyen escenas `new-pilot.tscn` y
`new-control-01/02/03.tscn`, con `painted_pine_asset.gd` para aplicar filtrado
anisotrópico y sombras dobles fuera del visor. Se pueden copiar las escenas,
sus GLB y el script juntos. Para un GLB generado con la primera orden, copiar
el script desde `godot/` y adjuntarlo a la raíz importada. Configurar MSAA 4×
en el viewport de destino para reproducir las capturas. El GLB por sí mismo
conserva PNG, UV, rugosidad, doble cara y MASK .5.

La semilla `paint=2718` selecciona variantes sin mover geometría; `canopy`
conserva la identidad histórica del caso y no añade aleatoriedad a los anclajes.
Repetir desde manifiesto exige conservar los PNG con sus hashes registrados;
no se regenera la pintura. Extracción de receta/petición igual al procedimiento
común. [Informe, comparación y límites](evidence/pino-pintado/pp4/informe.md).


Revisión de volumen solicitada: **2.1.0**, mismos recursos y madera, 435 grupos
cruzados/7520 triángulos. Refuerzo creciente arriba, segunda cruzada por
secundaria y tres grupos en el eje, sin cambios por caso. Para generar usar
`blueprints/pino_conico/2.1.0.json` y
`presets/blueprints/pino-pintado-volumen/pilot.json`. Comparación contra 2.0.0:

```sh
python3 scripts/verify_painted_pine.py --matrix configs/verification/pine-painted-volume-v1.json --output artifacts/pino-pintado/mi-volumen --visual
python3 scripts/pine_volume_evidence.py --study artifacts/pino-pintado/mi-volumen --evidence artifacts/pino-pintado/mi-evidencia-volumen
```

En esta matriz `before-` es 2.0.0 y `new-` es 2.1.0. La matriz PP4 inicial
sigue predeterminada para conservar su reproducción. [Resultados y límites](evidence/pino-pintado/pp4-volumen/informe.md).


La revisión **2.2.0** optimiza la madera con anillos adaptativos a 5 mm y tapas
interiores verificadas; conserva los recorridos. Aplica después un ajuste leve
de copa (longitud .98/anchura .94), común a los cuatro casos, conservando los
435 grupos y anclajes. Generar con `blueprints/pino_conico/2.2.0.json` y
`presets/blueprints/pino-pintado-madera/pilot.json`.

```sh
python3 scripts/verify_painted_pine.py --matrix configs/verification/pine-painted-wood-v1.json --output artifacts/pino-pintado/mi-madera --visual
python3 scripts/pine_wood_evidence.py --study artifacts/pino-pintado/mi-madera --evidence artifacts/pino-pintado/mi-evidencia-madera
```

En esta matriz `before-` = 2.1.0, `new-` = 2.2.0, `wood-` = madera nueva y
`before-wood-` = madera anterior. [Resultados, tolerancias y límites](evidence/pino-pintado/pp4-madera/informe.md).

La revisión **2.3.0** reduce cada cruzada de 12 a 6 tris, con la misma madera
y pintura 2.2.0, y estrecha cada grupo por sqrt(.9): −10 % de envolvente por grupo,
longitud/anclajes fijos. Piloto y tres controles: 4518–4554 tris, regla común.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/pino_conico/2.3.0.json --instance presets/blueprints/pino-pintado-laminas/pilot.json --output artifacts/pino-pintado/mi-pino-laminas --no-render
```

Verificación: `configs/verification/pine-painted-cards-v1.json` mediante
`scripts/verify_painted_pine.py --visual`; aislamiento de topología mediante
`scripts/verify_pine_cards_topology.py --study RUTA`. Galería seleccionada:
`artifacts/pino-pintado/pp4-cards-02/index.html`. `before-` = 2.2.0;
`new-` = 2.3.0; `topology-` = soporte anterior con igual anchura nueva.
[Resultados, reproducción y límites](evidence/pino-pintado/pp4-laminas/informe.md).

### Comparación de rendimiento 1.1.0/2.3.0 en Godot

El benchmark compara el pino geométrico anterior al pintado con el pino pintado
aprobado. Configuración explícita: `configs/verification/pine-performance-v1.json`;
no cambia materiales, mallas ni recetas de producción.

```sh
python3 scripts/benchmark_painted_pine.py --output artifacts/pino-pintado/mi-benchmark
python3 scripts/pine_performance_evidence.py --study artifacts/pino-pintado/mi-benchmark --evidence artifacts/pino-pintado/mi-evidencia-rendimiento
```

Requiere sesión gráfica/GPU; no se acepta llvmpipe ni un render headless como
medición. Por defecto reutiliza los GLB históricos con hashes verificados en
`artifacts/blueprints/pine-v1.1-review-01/` y `artifacts/pino-pintado/pp4-cards-02/`.
Si faltan, los regenera con recetas/semillas congeladas y Blender. Rutas alternativas
mediante `--baseline-source` y `--source`. Calentamiento y captura se excluyen;
VSync/límite FPS/LOD automático desactivados, render interno 1080p y ventana 720p.
`--smoke` comprueba el arnés con cuatro árboles y tiempos breves, sin constituir
benchmark. `--analyze-only` recalcula los resúmenes de una ejecución ya terminada.

[Resultado medido, condiciones y límites](evidence/pino-pintado/rendimiento-v11/informe.md):
128 árboles 353→589 FPS; 512, 126→228 FPS en RTX 5060/1080p/MSAA4/sombras.

## Validación de cinco maduros del roble3.0.0

Petición F4 congelable: `configs/language/roble-central-familia-v1.json`.
Estructura3100–3104, distribución17 y pintura2718, perfil maduro fijo sin cambios
por ejemplar. [Resultados y comandos de reproducción](evidence/roble-central/familia-01/informe.md).
Galería local: `artifacts/roble-central/familia-01/index.html`.
Los cinco casos cumplen presupuesto y repetición; el lote3100–3104 está
[aprobado artísticamente](evidence/roble-central/familia-01/user-acceptance.json). La perspectiva usada es provisional, elegida por el
usuario; no amplía la receta a otras edades ni certifica todo el rango de semillas.

## Rendimiento del roble3.0.0

[Benchmark medido y condiciones](evidence/roble-central/rendimiento-01/informe.md):
1/128/512 árboles, cuatro repeticiones,1080p/MSAA4/sombras en RTX5060;
0.660/1.671/4.139 ms por cuadro (1514/598/242 FPS). Carga sintética con cámara
ortográfica que encuadra cada rejilla; no equivale a FPS de un juego.

```sh
python3 scripts/benchmark_painted_oak.py --output artifacts/roble-central/mi-benchmark
python3 scripts/oak_performance_evidence.py --study artifacts/roble-central/mi-benchmark --evidence artifacts/roble-central/mi-evidencia
```

Usa los cinco GLB aprobados de `artifacts/roble-central/familia-01/trees/` o
`--source <carpeta>` con los mismos GLB y manifiestos. Requiere escritorio/GPU.
`--smoke` verifica el arnés antes de medir; no constituye benchmark.
`--analyze-only` recalcula estadísticas y verifica los hashes sin nuevas muestras.

## Joven de la familia nueva —3.1.0 experimental

`roble_copa_ancha@3.1.0` añade **solo el perfil joven fijo de5 m**, contrato1.8.
Los maduros aprobados siguen en3.0.0. Madera y rama J1 aprobadas; el lote completo
3100–3103 está verificado técnicamente; el usuario solicitó más follaje y volumen:
[resultado, límites y galería](evidence/roble-joven/j2/informe.md). Copas muy
abiertas y algunos ápices desnudos; no confundir validación técnica con arte.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.1.0.json --instance presets/blueprints/roble-joven/joven-3100.json --output artifacts/mi-joven --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.1.0.json --request configs/language/roble-joven-j2-v1.json --output artifacts/mi-joven-plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/mi-joven-plan --output artifacts/mi-joven-lote
```

Perfil sin overrides:144 grupos, distribución17/pintura2718 en los cuatro casos
verificados,3816/4097/3536/4122 tris y dos materiales. Semillas admitidas por
contrato no garantizan generación ni arte para todas sus combinaciones: se
rechazan si no tienen capacidad o colocaciones válidas. La muestra p:0 aprobada
se conserva exacta en el piloto. Reparto acotado por capacidad de candidatos;
no cambia madera ni añade grupos para salvar un caso. No se hicieron nuevos
benchmarks. Galería `artifacts/roble-joven/j2-completo-01/index.html`.

## Joven con mayor cobertura y volumen —3.2.0, lote J3 aprobado

Revisión solicitada de3.1.0:264 grupos,792 láminas, dos materiales y
4536/4817/4256/4842 tris en3100–3103. Misma madera, altura5 m y pintura;
componentes jóvenes0.2.0 asignan grupos distales a cada eje y amplían las masas.
Contrato1.8 mantiene ambas alternativas exactas; sin overrides.3.1.0 histórica
conservada y maduro3.0.0 aprobado intacto. Lote3.2.0 aprobado por el usuario:
[aceptación y hashes](evidence/roble-joven/j3/user-acceptance.json). La receta
conserva su metadato histórico experimental; otras semillas no heredan aprobación.
[Comparación, límites y reproducción](evidence/roble-joven/j3/informe.md).

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.2.0.json --instance presets/blueprints/roble-joven-volumen/joven-3100.json --output artifacts/mi-joven-volumen --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.2.0.json --request configs/language/roble-joven-j3-v1.json --output artifacts/mi-joven-volumen-plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/mi-joven-volumen-plan --output artifacts/mi-joven-volumen-lote
```

35 checks,365 pruebas y120 capturas Godot; sin benchmark nuevo. Las semillas
no ensayadas pueden rechazarse por capacidad/presupuesto y no tienen aceptación
visual implícita. Galería `artifacts/roble-joven/j3-volumen-01/index.html`.


## Centenario completo —3.3.0 experimental

Perfil fijo15 m, contrato1.9 y264 grupos/792 láminas, dos materiales. Conserva
los bare C1 aprobados y la rama3100/p:0 C2 aprobada, sin scaffold como asset.
Copas completas pendientes de aprobación artística; versiones anteriores intactas.
Petición F4 en `configs/language/roble-centenario-c3-v1.json`, interpretación de
Codex en el chat sin llamada independiente a modelo. Sin nuevos benchmarks.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.3.0.json --instance presets/blueprints/roble-centenario/centenario-3100.json --output artifacts/mi-centenario --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.3.0.json --request configs/language/roble-centenario-c3-v1.json --output artifacts/mi-centenario-plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/mi-centenario-plan --output artifacts/mi-centenario-lote
```

La receta no necesita resultados anteriores para generar. Los verificadores
usan evidencia C1/C2 para comparar aprobaciones; semillas no ensayadas pueden
rechazarse por capacidad y no heredan aceptación artística.

Cuatro casos verificados:5865/6451/5606/5740 tris;373 pruebas/79 archivos,31
checks y92 capturas finales revisadas. Copas abiertas con huecos; arte pendiente.
[Informe y reproducción C3](evidence/roble-centenario/c3/informe.md).


## Centenario con copa central y fatiga —3.4.0 experimental

C4 adapta el relleno central del adulto: tres ejes nuevos con soportes reales,
237 tris, sin modificar la madera bare original.264 grupos globales:54 al
centro alto y210 repartidos por sectores. Uno/dos brazos fatigados quedan con
menos grupos pequeños y puntas más desnudas; dos focos activos reciben más
masa. Pinturas intactas,15 m, dos materiales, límite6999. Madera base admitida
hasta5178 tris; rechazar si no cabe, sin recortarla ni relajar presupuesto.
Regla artística determinista por semilla, sin afirmación biológica o de FPS.
3.3.0 permanece disponible como referencia con cambios artísticos solicitados.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.4.0.json --instance presets/blueprints/roble-centenario-fatiga/centenario-3100.json --output artifacts/mi-centenario-fatiga --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.4.0.json --request configs/language/roble-centenario-c4-v1.json --output artifacts/mi-centenario-fatiga-plan
PYTHONPATH=src python3 -m treegen generate-blueprint-plan artifacts/mi-centenario-fatiga-plan --output artifacts/mi-centenario-fatiga-lote
```

Cuatro casos C4 verificados:6102/6688/5843/5977 tris/dos materiales,40 checks,
378 pruebas/80 archivos y120 capturas revisadas. Pinturas aprobadas conservadas;
arte C4 pendiente. [Informe y comparación](evidence/roble-centenario/c4/informe.md).

## Centenario C4 con pintura envejecida — 3.4.1

Misma geometría, grupos, UV y contactos que 3.4.0; atlas propio de color
oliva/salvia y desgaste sutil, a partir de la pintura aprobada. Máscara histórica
conservada exactamente. Cuatro controles:6102/6688/5843/5977 tris, dos materiales.
Pintura integrada aprobada por el usuario; fatiga con cambios solicitados en C6.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.4.1.json --instance presets/blueprints/roble-centenario-pintura/centenario-3100.json --output artifacts/mi-centenario-pintura --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.4.1.json --request configs/language/roble-centenario-pintura-v1.json --output artifacts/mi-centenario-pintura-plan
```

[Validación y reproducción](evidence/roble-centenario/c5/informe.md).

## Centenario con fatiga moderada — 3.5.0

Derivado de3.4.1 con su pintura integrada aprobada. Mantiene madera y54 grupos
centrales exactos; reparte los210 restantes con contraste sectorial menor y
recupera terminaciones en brazos fatigados.264 grupos/dos materiales y mismos
6102/6688/5843/5977 tris. Copa y pintura aprobadas por el usuario;
[aceptación y hashes](evidence/roble-centenario/c6/user-acceptance.json).

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/3.5.0.json --instance presets/blueprints/roble-centenario-equilibrado/centenario-3100.json --output artifacts/mi-centenario-equilibrado --no-render
PYTHONPATH=src python3 -m treegen plan-blueprints blueprints/roble_copa_ancha/3.5.0.json --request configs/language/roble-centenario-equilibrado-v1.json --output artifacts/mi-centenario-equilibrado-plan
```

[Comparación y reproducción C6](evidence/roble-centenario/c6/informe.md).


## Robles adaptativos del contrato 1.10

[Resultados y reproducción del experimento](evidence/roble-adaptativo/informe.md).
Cada receta fija una edad y un perfil. El usuario selecciona la versión y las
semillas de estructura, copa y pintura. Se conserva el perfil híbrido en la
referencia del maduro.

| Edad | Referencia A | B optimizado | C detalle | D ramillas curvas | E ramillas optimizadas |
| --- | --- | --- | --- | --- | --- |
| Joven | 3.21.0 | 4.0.0 | 4.1.0 | 4.6.0 | 4.9.0 |
| Maduro | 3.22.0 | 4.2.0 | 4.3.0 | 4.7.0 | 4.10.0 |
| Centenario | 3.23.0 | 4.4.0 | 4.5.0 | 4.8.0 | 4.11.0 |

Los ejemplares en `presets/blueprints/adaptativo/` combinan edad y perfil.
Ejemplo para generar el maduro de detalle en una carpeta nueva del Toshiba.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/4.3.0.json \
  --instance presets/blueprints/adaptativo/maduro-detalle.json \
  --output artifacts/produccion/mi-maduro-detalle --no-render
```

En Godot asignar `godot/oak_bark_import.gd` como script de importación del
GLB y reimportar para conservar el pigmento de madera y copa. La excepción
de 10 000–12 000 triángulos se limita a C y D. B y E mantienen 6999 como
máximo. Las variantes adaptativas emplean dos materiales. Las versiones anteriores siguen disponibles.


Para usar el [follaje de ramillas curvas](evidence/follaje-detalle/f8/informe.md)
elegir la receta D correspondiente y el ejemplar con sufijo `-ramillas`.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/4.7.0.json \
  --instance presets/blueprints/adaptativo/maduro-ramillas.json \
  --output artifacts/produccion/mi-maduro-ramillas --no-render
```

Para [ramillas optimizadas](evidence/follaje-detalle/optimizadas/informe.md)
elegir la receta E y el ejemplar con sufijo `-ramillas-optimizadas`. Conserva
la madera del control B de la misma edad y semillas.

```sh
PYTHONPATH=src python3 -m treegen generate-blueprint blueprints/roble_copa_ancha/4.10.0.json \
  --instance presets/blueprints/adaptativo/maduro-ramillas-optimizadas.json \
  --output artifacts/produccion/mi-maduro-optimizado --no-render
```
